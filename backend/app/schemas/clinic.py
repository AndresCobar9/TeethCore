"""
Pydantic schemas for Clinic CRUD operations.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class ClinicBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    address: str | None = Field(None, max_length=500)
    phone: str | None = Field(None, max_length=50)
    tax_id: str | None = Field(None, max_length=100)


class ClinicCreate(ClinicBase):
    pass


class ClinicUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    address: str | None = Field(None, max_length=500)
    phone: str | None = Field(None, max_length=50)
    tax_id: str | None = Field(None, max_length=100)
    is_active: bool | None = None


class ClinicRead(ClinicBase):
    id: int
    owner_id: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ClinicDentistAssign(BaseModel):
    """Assign a dentist to a clinic."""
    user_id: int
