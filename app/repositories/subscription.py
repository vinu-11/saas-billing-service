from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.subscription import Subscription,SubscriptionStatus


class SubscriptionRepository:

    def create(
        self,
        db: Session,
        subscription: Subscription,
    ) -> Subscription:

        db.add(subscription)
        db.flush()

        return subscription

    def get_by_id(
        self,
        db: Session,
        subscription_id: UUID,
    ) -> Subscription | None:

        statement = select(Subscription).where(
            Subscription.id == subscription_id
        )

        return db.scalar(statement)

    def get_active_by_customer(
        self,
        db: Session,
        customer_id: UUID,
    ) -> Subscription | None:

        statement = select(Subscription).where(
            Subscription.customer_id == customer_id,
            Subscription.status == SubscriptionStatus.ACTIVE,
        )

        return db.scalar(statement)

    def update(
        self,
        db: Session,
        subscription: Subscription,
    ) -> Subscription:

        db.flush()

        return subscription

    def list(
        self,
        db: Session,
    ) -> list[Subscription]:
        statement = (
            select(Subscription)
            .order_by(Subscription.created_at.desc())
        )

        return list(db.scalars(statement).all())