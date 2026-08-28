from datetime import datetime
from uuid import UUID
from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.usage import UsageCreate, UsageResponse
from app.services.usage import usage_service


router = APIRouter(
    prefix="/usage",
    tags=["Usage"],
)


@router.post(
    "",
    response_model=UsageResponse,
)
def create_usage(
    usage_data: UsageCreate,
    response: Response,
    db: Session = Depends(get_db),
):
    usage, created = usage_service.create_usage(
        db,
        usage_data,
    )

    if created:
        response.status_code = status.HTTP_201_CREATED
    else:
        response.status_code = status.HTTP_200_OK

    return usage


@router.get(
    "",
    response_model=list[UsageResponse],
)
def list_usage(
    customer_id: UUID | None = Query(default=None),
    subscription_id: UUID | None = Query(default=None),
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return usage_service.list_usage(
        db=db,
        customer_id=customer_id,
        subscription_id=subscription_id,
        start_date=start_date,
        end_date=end_date,
    )