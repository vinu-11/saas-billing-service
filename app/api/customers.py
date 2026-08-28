from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.customer import (
    CustomerCreate,
    CustomerResponse,
)
from app.services.customer import customer_service


router = APIRouter(
    prefix="/customers",
    tags=["Customers"],
)


@router.post(
    "",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
)
def create_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db),
):
    customer = customer_service.create_customer(
        db,
        customer_data,
    )

    return {
        "success": True,
        "data": CustomerResponse.model_validate(customer),
    }


@router.get(
    "",
    response_model=dict,
)
def get_customers(
    offset: int = Query(
        default=0,
        ge=0,
    ),
    limit: int = Query(
        default=20,
        ge=1,
        le=100,
    ),
    db: Session = Depends(get_db),
):
    customers = customer_service.get_customers(
        db,
        offset=offset,
        limit=limit,
    )

    return {
        "success": True,
        "data": [
            CustomerResponse.model_validate(customer)
            for customer in customers
        ],
    }


@router.get(
    "/{customer_id}",
    response_model=dict,
)
def get_customer(
    customer_id: UUID,
    db: Session = Depends(get_db),
):
    customer = customer_service.get_customer(
        db,
        customer_id,
    )

    return {
        "success": True,
        "data": CustomerResponse.model_validate(customer),
    }