"""
Treatment management endpoints — tenant-scoped via X-Clinic-Id header.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_current_clinic, get_db
from app.models.clinic import Clinic
from app.models.treatment import Treatment, TreatmentStatus, TreatmentTooth
from app.models.user import User
from app.schemas.treatment import TreatmentCreate, TreatmentRead, TreatmentUpdate

router = APIRouter(prefix="/treatments", tags=["Treatments"])


@router.post("/", response_model=TreatmentRead, status_code=status.HTTP_201_CREATED, summary="Create treatment")
async def create_treatment(
    body: TreatmentCreate,
    clinic: Clinic = Depends(get_current_clinic),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> Treatment:
    treatment = Treatment(
        clinic_id=clinic.id, patient_id=body.patient_id,
        dentist_id=current_user.id, name=body.name, description=body.description,
        status=body.status, cost=body.cost,
    )
    db.add(treatment)
    await db.flush()
    for tooth_data in body.teeth:
        tooth = TreatmentTooth(
            treatment_id=treatment.id,
            tooth_number=tooth_data.tooth_number,
            surface=tooth_data.surface, notes=tooth_data.notes,
        )
        db.add(tooth)
    await db.flush()
    await db.refresh(treatment)
    return treatment


@router.get("/", response_model=list[TreatmentRead], summary="List treatments in clinic")
async def list_treatments(
    patient_id: int | None = None,
    clinic: Clinic = Depends(get_current_clinic),
    db: AsyncSession = Depends(get_db),
) -> list[Treatment]:
    query = select(Treatment).where(Treatment.clinic_id == clinic.id)
    if patient_id:
        query = query.where(Treatment.patient_id == patient_id)
    result = await db.execute(query)
    return list(result.scalars().all())


@router.get("/{treatment_id}", response_model=TreatmentRead, summary="Get treatment details")
async def get_treatment(
    treatment_id: int,
    clinic: Clinic = Depends(get_current_clinic),
    db: AsyncSession = Depends(get_db),
) -> Treatment:
    result = await db.execute(
        select(Treatment).where(Treatment.id == treatment_id, Treatment.clinic_id == clinic.id)
    )
    treatment = result.scalar_one_or_none()
    if treatment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Treatment not found")
    return treatment


@router.patch("/{treatment_id}", response_model=TreatmentRead, summary="Update treatment")
async def update_treatment(
    treatment_id: int,
    body: TreatmentUpdate,
    clinic: Clinic = Depends(get_current_clinic),
    db: AsyncSession = Depends(get_db),
) -> Treatment:
    result = await db.execute(
        select(Treatment).where(Treatment.id == treatment_id, Treatment.clinic_id == clinic.id)
    )
    treatment = result.scalar_one_or_none()
    if treatment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Treatment not found")
    update_data = body.model_dump(exclude_unset=True)
    if "status" in update_data:
        if update_data["status"] == TreatmentStatus.IN_PROGRESS and not treatment.started_at:
            treatment.started_at = datetime.now(timezone.utc)
        elif update_data["status"] == TreatmentStatus.COMPLETED:
            treatment.completed_at = datetime.now(timezone.utc)
    for field, value in update_data.items():
        setattr(treatment, field, value)
    await db.flush()
    return treatment
