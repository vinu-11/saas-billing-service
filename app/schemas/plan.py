from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PlanCreate(BaseModel):
    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
    )

    monthly_price: Decimal = Field(
        ...,
        ge=0,
    )

    included_usage: int = Field(
        ...,
        ge=0,
    )

    extra_usage_price: Decimal = Field(
        ...,
        ge=0,
    )


class PlanUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    monthly_price: Decimal | None = Field(
        default=None,
        ge=0,
    )

    included_usage: int | None = Field(
        default=None,
        ge=0,
    )

    extra_usage_price: Decimal | None = Field(
        default=None,
        ge=0,
    )

    is_active: bool | None = None


class PlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    monthly_price: Decimal
    included_usage: int
    extra_usage_price: Decimal
    is_active: bool