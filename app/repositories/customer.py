from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.customer import Customer


class CustomerRepository:

    def create(
        self,
        db: Session,
        customer: Customer,
    ) -> Customer:
        db.add(customer)
        db.commit()
        db.refresh(customer)

        return customer

    def get_by_id(
        self,
        db: Session,
        customer_id: UUID,
    ) -> Customer | None:

        statement = select(Customer).where(
            Customer.id == customer_id
        )

        return db.scalar(statement)

    def get_by_email(
        self,
        db: Session,
        email: str,
    ) -> Customer | None:

        statement = select(Customer).where(
            Customer.email == email
        )

        return db.scalar(statement)

    def get_all(
        self,
        db: Session,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Customer]:

        statement = (
            select(Customer)
            .order_by(Customer.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        return list(db.scalars(statement).all())