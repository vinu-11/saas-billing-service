from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.plan import (
    PlanCreate,
    PlanResponse,
    PlanUpdate,
)
from app.services.plan import plan_service


router = APIRouter(
    prefix="/plans",
    tags=["Plans"],
)


@router.post(
    "",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
)
def create_plan(
    plan_data: PlanCreate,
    db: Session = Depends(get_db),
):
    plan = plan_service.create_plan(
        db,
        plan_data,
    )

    return {
        "success": True,
        "data": PlanResponse.model_validate(plan),
    }


@router.get(
    "",
    response_model=dict,
)
def get_plans(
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
    plans = plan_service.get_plans(
        db,
        offset=offset,
        limit=limit,
    )

    return {
        "success": True,
        "data": [
            PlanResponse.model_validate(plan)
            for plan in plans
        ],
    }


@router.get(
    "/{plan_id}",
    response_model=dict,
)
def get_plan(
    plan_id: UUID,
    db: Session = Depends(get_db),
):
    plan = plan_service.get_plan(
        db,
        plan_id,
    )

    return {
        "success": True,
        "data": PlanResponse.model_validate(plan),
    }


@router.patch(
    "/{plan_id}",
    response_model=dict,
)
def update_plan(
    plan_id: UUID,
    plan_data: PlanUpdate,
    db: Session = Depends(get_db),
):
    plan = plan_service.update_plan(
        db,
        plan_id,
        plan_data,
    )

    return {
        "success": True,
        "data": PlanResponse.model_validate(plan),
    }