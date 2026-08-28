from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


from app.models.invoice import Invoice, InvoiceStatus
from app.models.subscription import Subscription, SubscriptionStatus
from app.repositories.invoice import InvoiceRepository
from app.schemas.invoice import InvoiceGenerateRequest


class InvoiceService:

    def __init__(self):
        self.repository = InvoiceRepository()

    # -----------------------------------------
    # GENERATE INVOICE
    # -----------------------------------------

    def generate_invoice(
        self,
        db: Session,
        data: InvoiceGenerateRequest,
    ) -> tuple[Invoice, bool]:

        # -----------------------------------------
        # Validate period
        # -----------------------------------------

        if data.period_end <= data.period_start:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={
                    "code": "INVALID_BILLING_PERIOD",
                    "message": (
                        "period_end must be after period_start."
                    ),
                },
            )

        now = datetime.now(timezone.utc)

        if data.period_start > now:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": "FUTURE_BILLING_PERIOD",
                    "message": (
                        "Billing period cannot start in the future."
                    ),
                },
            )

        # -----------------------------------------
        # Load subscription
        # -----------------------------------------

        subscription = db.get(
            Subscription,
            data.subscription_id,
        )

        if subscription is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "code": "SUBSCRIPTION_NOT_FOUND",
                    "message": "Subscription not found.",
                },
            )

        # -----------------------------------------
        # Period cannot be before subscription
        # -----------------------------------------

        subscription_start = datetime(
            subscription.start_date.year,
            subscription.start_date.month,
            subscription.start_date.day,
            tzinfo=timezone.utc,
        )

        if data.period_end <= subscription_start:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": "INVALID_BILLING_PERIOD",
                    "message": (
                        "Billing period cannot be before "
                        "the subscription start date."
                    ),
                },
            )

        # -----------------------------------------
        # Cancelled subscription:
        # only past periods can be invoiced
        # -----------------------------------------

        if subscription.status == SubscriptionStatus.CANCELLED:

            if subscription.end_date is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={
                        "code": "INVALID_SUBSCRIPTION",
                        "message": (
                            "Cancelled subscription has no end date."
                        ),
                    },
                )

            cancellation_datetime = datetime(
                subscription.end_date.year,
                subscription.end_date.month,
                subscription.end_date.day,
                tzinfo=timezone.utc,
            )

            if data.period_end > cancellation_datetime:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={
                        "code": "INVALID_BILLING_PERIOD",
                        "message": (
                            "Cancelled subscriptions can only "
                            "generate invoices for past periods."
                        ),
                    },
                )

        # -----------------------------------------
        # Check duplicate invoice
        # -----------------------------------------

        existing_invoice = self.repository.get_by_period(
            db,
            data.subscription_id,
            data.period_start,
            data.period_end,
        )

        if existing_invoice is not None:
            return existing_invoice, False

        # -----------------------------------------
        # Load plan
        # -----------------------------------------

        plan = subscription.plan

        if plan is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "code": "PLAN_NOT_FOUND",
                    "message": "Plan not found.",
                },
            )

        # -----------------------------------------
        # Calculate usage
        # -----------------------------------------

        actual_usage = self.repository.calculate_usage(
            db,
            subscription.id,
            data.period_start,
            data.period_end,
        )

        # -----------------------------------------
        # Billing calculation
        # -----------------------------------------

        included_usage = plan.included_usage

        extra_usage = max(
            0,
            actual_usage - included_usage,
        )

        extra_amount = (
            Decimal(extra_usage)
            * plan.extra_usage_price
        )

        total_amount = (
            plan.monthly_price
            + extra_amount
        )

        # -----------------------------------------
        # Create invoice snapshot
        # -----------------------------------------

        invoice = Invoice(
            subscription_id=subscription.id,
            customer_id=subscription.customer_id,
            plan_id=subscription.plan_id,

            period_start=data.period_start,
            period_end=data.period_end,

            base_amount=plan.monthly_price,
            included_usage=included_usage,
            actual_usage=actual_usage,

            extra_usage=extra_usage,
            extra_usage_price=plan.extra_usage_price,
            extra_amount=extra_amount,

            total_amount=total_amount,

            status=InvoiceStatus.GENERATED,
        )

        # -----------------------------------------
        # Persist atomically
        # -----------------------------------------

        try:

            self.repository.create(
                db,
                invoice,
            )

            db.commit()
            db.refresh(invoice)

            return invoice, True

        except IntegrityError:

            db.rollback()

            # Another request may have generated
            # the same invoice.
            existing_invoice = (
                self.repository.get_by_period(
                    db,
                    data.subscription_id,
                    data.period_start,
                    data.period_end,
                )
            )

            if existing_invoice is not None:
                return existing_invoice, False

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "INVOICE_CREATION_FAILED",
                    "message": "Unable to create invoice.",
                },
            )

    # -----------------------------------------
    # GET ONE
    # -----------------------------------------

    def get_invoice(
        self,
        db: Session,
        invoice_id: UUID,
    ) -> Invoice:

        invoice = self.repository.get_by_id(
            db,
            invoice_id,
        )

        if invoice is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "code": "INVOICE_NOT_FOUND",
                    "message": "Invoice not found.",
                },
            )

        return invoice

    # -----------------------------------------
    # LIST
    # -----------------------------------------

    def list_invoices(
        self,
        db: Session,
        customer_id: UUID | None,
        page: int,
        page_size: int,
    ) -> list[Invoice]:

        offset = (page - 1) * page_size

        return self.repository.list(
            db,
            customer_id=customer_id,
            offset=offset,
            limit=page_size,
        )


invoice_service = InvoiceService()