"""
Pydantic schemas for Treatment and TreatmentTooth CRUD operations.
"""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.treatment import TreatmentStatus


# ---------------------------------------------------------------------------
# TreatmentTooth
# ---------------------------------------------------------------------------
class TreatmentToothBase(BaseModel):
    tooth_number: int = Field(..., ge=1, le=32, description="FDI notation (1–32)")
    surface: str | None = Field(None, max_length=50)
    notes: str | None = None


class TreatmentToothRead(TreatmentToothBase):
    id: int

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Treatment
# ---------------------------------------------------------------------------
class TreatmentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    status: TreatmentStatus = TreatmentStatus.PLANNED
    cost: float = Field(..., ge=0)


class TreatmentCreate(TreatmentBase):
    patient_id: int
    teeth: list[TreatmentToothBase] = Field(default_factory=list)


class TreatmentUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    status: TreatmentStatus | None = None
    cost: float | None = Field(None, ge=0)


class TreatmentRead(TreatmentBase):
    id: int
    patient_id: int
    clinic_id: int
    dentist_id: int | None
    started_at: datetime | None
    completed_at: datetime | None
    teeth: list[TreatmentToothRead] = []
    created_at: datetime

    model_config = {"from_attributes": True}
