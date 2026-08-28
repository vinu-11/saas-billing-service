from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.invoice import Invoice
from app.models.usage import Usage


class InvoiceRepository:

    def get_by_id(
        self,
        db: Session,
        invoice_id: UUID,
    ) -> Invoice | None:

        statement = select(Invoice).where(
            Invoice.id == invoice_id
        )

        return db.scalar(statement)

    def get_by_period(
        self,
        db: Session,
        subscription_id: UUID,
        period_start: datetime,
        period_end: datetime,
    ) -> Invoice | None:

        statement = select(Invoice).where(
            Invoice.subscription_id == subscription_id,
            Invoice.period_start == period_start,
            Invoice.period_end == period_end,
        )

        return db.scalar(statement)

    def calculate_usage(
        self,
        db: Session,
        subscription_id: UUID,
        period_start: datetime,
        period_end: datetime,
    ) -> int:

        statement = select(
            func.coalesce(
                func.sum(Usage.quantity),
                0,
            )
        ).where(
            Usage.subscription_id == subscription_id,
            Usage.occurred_at >= period_start,
            Usage.occurred_at < period_end,
        )

        result = db.scalar(statement)

        return int(result or 0)

    def create(
        self,
        db: Session,
        invoice: Invoice,
    ) -> Invoice:

        db.add(invoice)
        db.flush()

        return invoice

    def list(
        self,
        db: Session,
        customer_id: UUID | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Invoice]:

        statement = select(Invoice)

        if customer_id is not None:
            statement = statement.where(
                Invoice.customer_id == customer_id
            )

        statement = (
            statement
            .order_by(Invoice.generated_at.desc())
            .offset(offset)
            .limit(limit)
        )

        return list(
            db.scalars(statement).all()
        )