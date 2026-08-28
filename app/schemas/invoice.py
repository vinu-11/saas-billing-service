from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class InvoiceGenerateRequest(BaseModel):
    subscription_id: UUID
    period_start: datetime
    period_end: datetime


class InvoiceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID

    customer_id: UUID
    subscription_id: UUID
    plan_id: UUID

    period_start: datetime
    period_end: datetime

    base_amount: Decimal
    included_usage: int
    actual_usage: int

    extra_usage: int
    extra_usage_price: Decimal
    extra_amount: Decimal

    total_amount: Decimal

    status: str
    generated_at: datetime