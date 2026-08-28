from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.plan import Plan


class PlanRepository:

    def create(
        self,
        db: Session,
        plan: Plan,
    ) -> Plan:
        db.add(plan)
        db.commit()
        db.refresh(plan)

        return plan

    def get_by_id(
        self,
        db: Session,
        plan_id: UUID,
    ) -> Plan | None:

        statement = select(Plan).where(
            Plan.id == plan_id
        )

        return db.scalar(statement)

    def get_by_name(
        self,
        db: Session,
        name: str,
    ) -> Plan | None:

        statement = select(Plan).where(
            Plan.name == name
        )

        return db.scalar(statement)

    def get_all(
        self,
        db: Session,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Plan]:

        statement = (
            select(Plan)
            .order_by(Plan.name.asc())
            .offset(offset)
            .limit(limit)
        )

        return list(
            db.scalars(statement).all()
        )

    def update(
        self,
        db: Session,
        plan: Plan,
    ) -> Plan:

        db.commit()
        db.refresh(plan)

        return plan