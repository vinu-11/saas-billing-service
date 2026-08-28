from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.subscription import (
    SubscriptionCreate,
    SubscriptionResponse,
)
from app.services.subscription import subscription_service


router = APIRouter(
    prefix="/subscriptions",
    tags=["Subscriptions"],
)


# -----------------------------------------
# CREATE
# -----------------------------------------

@router.post(
    "",
    response_model=SubscriptionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_subscription(
    data: SubscriptionCreate,
    db: Session = Depends(get_db),
):
    return subscription_service.create_subscription(
        db,
        data,
    )


# -----------------------------------------
# GET ONE
# -----------------------------------------

@router.get(
    "/{subscription_id}",
    response_model=SubscriptionResponse,
)
def get_subscription(
    subscription_id: UUID,
    db: Session = Depends(get_db),
):
    return subscription_service.get_subscription(
        db,
        subscription_id,
    )


# -----------------------------------------
# LIST
# -----------------------------------------

@router.get(
    "",
    response_model=list[SubscriptionResponse],
)
def list_subscriptions(
    db: Session = Depends(get_db),
):
    return subscription_service.list_subscriptions(
        db,
    )


# -----------------------------------------
# PAUSE
# -----------------------------------------

@router.patch(
    "/{subscription_id}/pause",
    response_model=SubscriptionResponse,
)
def pause_subscription(
    subscription_id: UUID,
    db: Session = Depends(get_db),
):
    return subscription_service.pause_subscription(
        db,
        subscription_id,
    )


# -----------------------------------------
# RESUME
# -----------------------------------------

@router.patch(
    "/{subscription_id}/resume",
    response_model=SubscriptionResponse,
)
def resume_subscription(
    subscription_id: UUID,
    db: Session = Depends(get_db),
):
    return subscription_service.resume_subscription(
        db,
        subscription_id,
    )


# -----------------------------------------
# CANCEL
# -----------------------------------------

@router.patch(
    "/{subscription_id}/cancel",
    response_model=SubscriptionResponse,
)
def cancel_subscription(
    subscription_id: UUID,
    db: Session = Depends(get_db),
):
    return subscription_service.cancel_subscription(
        db,
        subscription_id,
    )