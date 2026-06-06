"""
Pydantic schemas for Payment CRUD operations.
"""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.payment import PaymentMethod, PaymentStatus


class PaymentBase(BaseModel):
    amount: float = Field(..., gt=0)
    payment_method: PaymentMethod
    notes: str | None = None
    payment_date: datetime


class PaymentCreate(PaymentBase):
    patient_id: int
    treatment_id: int | None = None


class PaymentUpdate(BaseModel):
    amount: float | None = Field(None, gt=0)
    payment_method: PaymentMethod | None = None
    status: PaymentStatus | None = None
    notes: str | None = None


class PaymentRead(PaymentBase):
    id: int
    patient_id: int
    clinic_id: int
    treatment_id: int | None
    status: PaymentStatus
    created_at: datetime

    model_config = {"from_attributes": True}
