"""
Pydantic schemas for Patient and ClinicalRecord CRUD operations.
"""

from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field


# ---------------------------------------------------------------------------
# Patient
# ---------------------------------------------------------------------------
class PatientBase(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=150)
    last_name: str = Field(..., min_length=1, max_length=150)
    date_of_birth: date | None = None
    gender: str | None = Field(None, max_length=20)
    phone: str | None = Field(None, max_length=50)
    email: EmailStr | None = None
    address: str | None = Field(None, max_length=500)
    emergency_contact: str | None = Field(None, max_length=200)
    emergency_phone: str | None = Field(None, max_length=50)
    allergies: str | None = None
    medical_notes: str | None = None


class PatientCreate(PatientBase):
    dentist_id: int | None = None


class PatientUpdate(BaseModel):
    first_name: str | None = Field(None, min_length=1, max_length=150)
    last_name: str | None = Field(None, min_length=1, max_length=150)
    date_of_birth: date | None = None
    gender: str | None = Field(None, max_length=20)
    phone: str | None = Field(None, max_length=50)
    email: EmailStr | None = None
    address: str | None = Field(None, max_length=500)
    emergency_contact: str | None = Field(None, max_length=200)
    emergency_phone: str | None = Field(None, max_length=50)
    allergies: str | None = None
    medical_notes: str | None = None
    dentist_id: int | None = None


class PatientRead(PatientBase):
    id: int
    clinic_id: int
    dentist_id: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# ClinicalRecord
# ---------------------------------------------------------------------------
class ClinicalRecordBase(BaseModel):
    diagnosis: str | None = None
    observations: str | None = None
    record_date: datetime


class ClinicalRecordCreate(ClinicalRecordBase):
    pass


class ClinicalRecordRead(ClinicalRecordBase):
    id: int
    patient_id: int
    clinic_id: int
    dentist_id: int | None
    created_at: datetime

    model_config = {"from_attributes": True}
