from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.subscription import Subscription,SubscriptionStatus
from app.models.usage import Usage
from app.repositories.usage import UsageRepository
from app.schemas.usage import UsageCreate


class UsageService:

    def __init__(self):
        self.repository = UsageRepository()

    def create_usage(
        self,
        db: Session,
        usage_data: UsageCreate,
    ) -> Usage:

        # -----------------------------------------
        # 1. Check idempotency key first
        # -----------------------------------------

        existing_usage = (
            self.repository.get_by_idempotency_key(
                db,
                usage_data.idempotency_key,
            )
        )

        if existing_usage is not None:
            return existing_usage, False

        # -----------------------------------------
        # 2. Get subscription
        # -----------------------------------------

        subscription = db.get(
            Subscription,
            usage_data.subscription_id,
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
        # 3. Subscription must be ACTIVE
        # -----------------------------------------

        if subscription.status != SubscriptionStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "SUBSCRIPTION_NOT_ACTIVE",
                    "message": (
                        "Usage can only be recorded "
                        "for an active subscription."
                    ),
                },
            )

        # -----------------------------------------
        # 4. Validate occurred_at
        # -----------------------------------------

        occurred_at = usage_data.occurred_at

        if occurred_at.tzinfo is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={
                    "code": "INVALID_OCCURRED_AT",
                    "message": (
                        "occurred_at must include timezone information."
                    ),
                },
            )

        # -----------------------------------------
        # 5. Subscription start date
        # -----------------------------------------

        start_datetime = datetime.combine(
            subscription.start_date,
            datetime.min.time(),
            tzinfo=occurred_at.tzinfo,
        )

        if occurred_at < start_datetime:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "USAGE_BEFORE_SUBSCRIPTION_START",
                    "message": (
                        "Usage cannot occur before "
                        "the subscription start date."
                    ),
                },
            )

        # -----------------------------------------
        # 6. Subscription end date
        # -----------------------------------------

        if subscription.end_date is not None:

            end_datetime = datetime.combine(
                subscription.end_date,
                datetime.min.time(),
                tzinfo=occurred_at.tzinfo,
            )

            if occurred_at >= end_datetime:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={
                        "code": "USAGE_AFTER_SUBSCRIPTION_END",
                        "message": (
                            "Usage cannot occur after "
                            "the subscription end date."
                        ),
                    },
                )

        # -----------------------------------------
        # 7. Create usage
        # -----------------------------------------

        usage = Usage(
            subscription_id=subscription.id,
            customer_id=subscription.customer_id,
            quantity=usage_data.quantity,
            occurred_at=occurred_at,
            idempotency_key=usage_data.idempotency_key,
        )

        try:

            self.repository.create(
                db,
                usage,
            )

            db.commit()
            db.refresh(usage)

            return usage, True

        except IntegrityError:

            db.rollback()

            # Another request may have inserted
            # the same idempotency key concurrently.

            existing_usage = (
                self.repository.get_by_idempotency_key(
                    db,
                    usage_data.idempotency_key,
                )
            )

            if existing_usage is not None:
                return existing_usage

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "USAGE_CREATION_FAILED",
                    "message": "Unable to create usage record.",
                },
            )

    def list_usage(
        self,
        db: Session,
        customer_id: UUID | None = None,
        subscription_id: UUID | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[Usage]:

        return self.repository.list_usage(
            db=db,
            customer_id=customer_id,
            subscription_id=subscription_id,
            start_date=start_date,
            end_date=end_date,
        )


usage_service = UsageService()