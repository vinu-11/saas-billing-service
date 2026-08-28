from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.plan import Plan
from app.repositories.plan import PlanRepository
from app.schemas.plan import PlanCreate, PlanUpdate


class PlanService:

    def __init__(self):
        self.repository = PlanRepository()

    def create_plan(
        self,
        db: Session,
        plan_data: PlanCreate,
    ) -> Plan:

        existing_plan = self.repository.get_by_name(
            db,
            plan_data.name,
        )

        if existing_plan:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "PLAN_NAME_ALREADY_EXISTS",
                    "message": "A plan with this name already exists.",
                },
            )

        plan = Plan(
            name=plan_data.name,
            monthly_price=plan_data.monthly_price,
            included_usage=plan_data.included_usage,
            extra_usage_price=plan_data.extra_usage_price,
        )

        try:
            return self.repository.create(
                db,
                plan,
            )

        except IntegrityError:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "PLAN_NAME_ALREADY_EXISTS",
                    "message": "A plan with this name already exists.",
                },
            )

    def get_plan(
        self,
        db: Session,
        plan_id: UUID,
    ) -> Plan:

        plan = self.repository.get_by_id(
            db,
            plan_id,
        )

        if not plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "code": "PLAN_NOT_FOUND",
                    "message": "Plan not found.",
                },
            )

        return plan

    def get_plans(
        self,
        db: Session,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Plan]:

        return self.repository.get_all(
            db,
            offset=offset,
            limit=limit,
        )

    def update_plan(
        self,
        db: Session,
        plan_id: UUID,
        plan_data: PlanUpdate,
    ) -> Plan:

        plan = self.get_plan(
            db,
            plan_id,
        )

        update_data = plan_data.model_dump(
            exclude_unset=True
        )

        if "name" in update_data:

            existing_plan = self.repository.get_by_name(
                db,
                update_data["name"],
            )

            if (
                existing_plan
                and existing_plan.id != plan.id
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={
                        "code": "PLAN_NAME_ALREADY_EXISTS",
                        "message": "A plan with this name already exists.",
                    },
                )

        for field, value in update_data.items():
            setattr(plan, field, value)

        try:
            return self.repository.update(
                db,
                plan,
            )

        except IntegrityError:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "PLAN_NAME_ALREADY_EXISTS",
                    "message": "A plan with this name already exists.",
                },
            )


plan_service = PlanService()