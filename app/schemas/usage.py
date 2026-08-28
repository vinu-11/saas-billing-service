from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class UsageCreate(BaseModel):
    subscription_id: UUID

    quantity: int = Field(
        ...,
        gt=0,
        description="Number of API calls consumed",
    )

    occurred_at: datetime

    idempotency_key: str = Field(
        ...,
        min_length=1,
        max_length=255,
    )


class UsageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    subscription_id: UUID
    customer_id: UUID
    quantity: int
    occurred_at: datetime
    idempotency_key: str
    created_at: datetime