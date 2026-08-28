from uuid import UUID
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.usage import Usage


class UsageRepository:

    def create(
        self,
        db: Session,
        usage: Usage,
    ) -> Usage:

        db.add(usage)
        db.flush()

        return usage

    def get_by_idempotency_key(
        self,
        db: Session,
        idempotency_key: str,
    ) -> Usage | None:

        statement = select(Usage).where(
            Usage.idempotency_key == idempotency_key
        )

        return db.scalar(statement)

    def get_by_id(
        self,
        db: Session,
        usage_id: UUID,
    ) -> Usage | None:

        statement = select(Usage).where(
            Usage.id == usage_id
        )

        return db.scalar(statement)


    def list_usage(
        self,
        db: Session,
        customer_id: UUID | None = None,
        subscription_id: UUID | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[Usage]:

        statement = select(Usage)

        if customer_id is not None:
            statement = statement.where(
                Usage.customer_id == customer_id
            )

        if subscription_id is not None:
            statement = statement.where(
                Usage.subscription_id == subscription_id
            )

        if start_date is not None:
            statement = statement.where(
                Usage.occurred_at >= start_date
            )

        if end_date is not None:
            statement = statement.where(
                Usage.occurred_at < end_date
            )

        statement = statement.order_by(
            Usage.occurred_at.desc()
        )

        return list(db.scalars(statement).all())