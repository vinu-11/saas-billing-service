from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.repositories.customer import CustomerRepository
from app.schemas.customer import CustomerCreate


class CustomerService:

    def __init__(self):
        self.repository = CustomerRepository()

    def create_customer(
        self,
        db: Session,
        customer_data: CustomerCreate,
    ) -> Customer:

        existing_customer = self.repository.get_by_email(
            db,
            customer_data.email,
        )

        if existing_customer:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "EMAIL_ALREADY_EXISTS",
                    "message": "A customer with this email already exists.",
                },
            )

        customer = Customer(
            name=customer_data.name,
            email=customer_data.email,
            company=customer_data.company,
        )

        try:
            return self.repository.create(
                db,
                customer,
            )

        except IntegrityError:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "EMAIL_ALREADY_EXISTS",
                    "message": "A customer with this email already exists.",
                },
            )

    def get_customer(
        self,
        db: Session,
        customer_id: UUID,
    ) -> Customer:

        customer = self.repository.get_by_id(
            db,
            customer_id,
        )

        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "code": "CUSTOMER_NOT_FOUND",
                    "message": "Customer not found.",
                },
            )

        return customer

    def get_customers(
        self,
        db: Session,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Customer]:

        return self.repository.get_all(
            db,
            offset=offset,
            limit=limit,
        )


customer_service = CustomerService()