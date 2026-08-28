from datetime import date
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.plan import Plan
from app.models.subscription import Subscription,SubscriptionStatus 
from app.repositories.subscription import SubscriptionRepository
from app.schemas.subscription import SubscriptionCreate


class SubscriptionService:

    def __init__(self):
        self.repository = SubscriptionRepository()

    # -----------------------------------------
    # CREATE
    # -----------------------------------------

    def create_subscription(
        self,
        db: Session,
        data: SubscriptionCreate,
    ) -> Subscription:

        # Check customer
        customer = db.get(
            Customer,
            data.customer_id,
        )

        if customer is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "code": "CUSTOMER_NOT_FOUND",
                    "message": "Customer not found.",
                },
            )

        # Check plan
        plan = db.get(
            Plan,
            data.plan_id,
        )

        if plan is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "code": "PLAN_NOT_FOUND",
                    "message": "Plan not found.",
                },
            )

        # Check whether customer already has
        # an active subscription
        existing = self.repository.get_active_by_customer(
            db,
            data.customer_id,
        )

        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "ACTIVE_SUBSCRIPTION_EXISTS",
                    "message": (
                        "Customer already has an active subscription."
                    ),
                },
            )

        subscription = Subscription(
            customer_id=data.customer_id,
            plan_id=data.plan_id,
            start_date=data.start_date,
            status=SubscriptionStatus.ACTIVE,
        )

        try:
            self.repository.create(
                db,
                subscription,
            )

            db.commit()
            db.refresh(subscription)

            return subscription

        except IntegrityError:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "ACTIVE_SUBSCRIPTION_EXISTS",
                    "message": (
                        "Customer already has an active subscription."
                    ),
                },
            )

    # -----------------------------------------
    # GET ONE
    # -----------------------------------------

    def get_subscription(
        self,
        db: Session,
        subscription_id: UUID,
    ) -> Subscription:

        subscription = self.repository.get_by_id(
            db,
            subscription_id,
        )

        if subscription is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "code": "SUBSCRIPTION_NOT_FOUND",
                    "message": "Subscription not found.",
                },
            )

        return subscription

    # -----------------------------------------
    # LIST
    # -----------------------------------------

    def list_subscriptions(
        self,
        db: Session,
    ) -> list[Subscription]:

        return self.repository.list(db)

    # -----------------------------------------
    # PAUSE
    # -----------------------------------------

    def pause_subscription(
        self,
        db: Session,
        subscription_id: UUID,
    ) -> Subscription:

        subscription = self.get_subscription(
            db,
            subscription_id,
        )

        # ACTIVE → PAUSED is allowed
        if subscription.status != SubscriptionStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "INVALID_SUBSCRIPTION_STATE",
                    "message": (
                        "Only an active subscription "
                        "can be paused."
                    ),
                },
            )

        subscription.status = SubscriptionStatus.PAUSED

        self.repository.update(
            db,
            subscription,
        )

        db.commit()
        db.refresh(subscription)

        return subscription

    # -----------------------------------------
    # RESUME
    # -----------------------------------------

    def resume_subscription(
        self,
        db: Session,
        subscription_id: UUID,
    ) -> Subscription:

        subscription = self.get_subscription(
            db,
            subscription_id,
        )

        # PAUSED → ACTIVE is allowed
        if subscription.status != SubscriptionStatus.PAUSED:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "INVALID_SUBSCRIPTION_STATE",
                    "message": (
                        "Only a paused subscription "
                        "can be resumed."
                    ),
                },
            )

        subscription.status = SubscriptionStatus.ACTIVE

        self.repository.update(
            db,
            subscription,
        )

        db.commit()
        db.refresh(subscription)

        return subscription

    # -----------------------------------------
    # CANCEL
    # -----------------------------------------

    def cancel_subscription(
        self,
        db: Session,
        subscription_id: UUID,
    ) -> Subscription:

        subscription = self.get_subscription(
            db,
            subscription_id,
        )

        # ACTIVE → CANCELLED
        # PAUSED → CANCELLED
        if subscription.status not in (
            SubscriptionStatus.ACTIVE,
            SubscriptionStatus.PAUSED,
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "INVALID_SUBSCRIPTION_STATE",
                    "message": (
                        "Only an active or paused subscription "
                        "can be cancelled."
                    ),
                },
            )

        subscription.status = SubscriptionStatus.CANCELLED
        subscription.end_date = date.today()

        self.repository.update(
            db,
            subscription,
        )

        db.commit()
        db.refresh(subscription)

        return subscription


subscription_service = SubscriptionService()