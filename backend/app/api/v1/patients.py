"""
Patient management endpoints — tenant-scoped via X-Clinic-Id header.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_current_clinic, get_db
from app.models.clinic import Clinic
from app.models.patient import Patient
from app.models.user import User
from app.schemas.patient import PatientCreate, PatientRead, PatientUpdate

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.post("/", response_model=PatientRead, status_code=status.HTTP_201_CREATED, summary="Create a new patient")
async def create_patient(
    body: PatientCreate,
    clinic: Clinic = Depends(get_current_clinic),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> Patient:
    patient = Patient(
        clinic_id=clinic.id,
        dentist_id=body.dentist_id or current_user.id,
        first_name=body.first_name, last_name=body.last_name,
        date_of_birth=body.date_of_birth, gender=body.gender,
        phone=body.phone, email=body.email, address=body.address,
        emergency_contact=body.emergency_contact,
        emergency_phone=body.emergency_phone,
        allergies=body.allergies, medical_notes=body.medical_notes,
    )
    db.add(patient)
    await db.flush()
    return patient


@router.get("/", response_model=list[PatientRead], summary="List patients in clinic")
async def list_patients(
    clinic: Clinic = Depends(get_current_clinic),
    db: AsyncSession = Depends(get_db),
) -> list[Patient]:
    result = await db.execute(select(Patient).where(Patient.clinic_id == clinic.id))
    return list(result.scalars().all())


@router.get("/{patient_id}", response_model=PatientRead, summary="Get patient details")
async def get_patient(
    patient_id: int,
    clinic: Clinic = Depends(get_current_clinic),
    db: AsyncSession = Depends(get_db),
) -> Patient:
    result = await db.execute(
        select(Patient).where(Patient.id == patient_id, Patient.clinic_id == clinic.id)
    )
    patient = result.scalar_one_or_none()
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    return patient


@router.patch("/{patient_id}", response_model=PatientRead, summary="Update patient")
async def update_patient(
    patient_id: int,
    body: PatientUpdate,
    clinic: Clinic = Depends(get_current_clinic),
    db: AsyncSession = Depends(get_db),
) -> Patient:
    result = await db.execute(
        select(Patient).where(Patient.id == patient_id, Patient.clinic_id == clinic.id)
    )
    patient = result.scalar_one_or_none()
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(patient, field, value)
    await db.flush()
    return patient
