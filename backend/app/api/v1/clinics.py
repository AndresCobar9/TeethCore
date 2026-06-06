"""
Clinic management endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_db
from app.models.clinic import Clinic, ClinicDentist
from app.models.subscription import Subscription
from app.models.user import User, UserRole
from app.schemas.clinic import ClinicCreate, ClinicDentistAssign, ClinicRead, ClinicUpdate

router = APIRouter(prefix="/clinics", tags=["Clinics"])


@router.post("/", response_model=ClinicRead, status_code=status.HTTP_201_CREATED, summary="Create a new clinic (Master only)")
async def create_clinic(
    body: ClinicCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> Clinic:
    if current_user.role != UserRole.MASTER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only master users can create clinics")

    if current_user.subscription_id:
        result = await db.execute(select(Subscription).where(Subscription.id == current_user.subscription_id))
        subscription = result.scalar_one_or_none()
        if subscription:
            result = await db.execute(select(Clinic).where(Clinic.owner_id == current_user.id, Clinic.is_active == True))  # noqa: E712
            current_count = len(result.scalars().all())
            if current_count >= subscription.max_clinics:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Subscription limit reached: max {subscription.max_clinics} clinic(s).",
                )

    clinic = Clinic(owner_id=current_user.id, name=body.name, address=body.address, phone=body.phone, tax_id=body.tax_id, is_active=True)
    db.add(clinic)
    await db.flush()
    return clinic


@router.get("/", response_model=list[ClinicRead], summary="List accessible clinics")
async def list_clinics(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> list[Clinic]:
    if current_user.role == UserRole.MASTER:
        result = await db.execute(select(Clinic).where(Clinic.owner_id == current_user.id))
    else:
        result = await db.execute(
            select(Clinic).join(ClinicDentist, ClinicDentist.clinic_id == Clinic.id)
            .where(ClinicDentist.user_id == current_user.id, ClinicDentist.is_active == True)  # noqa: E712
        )
    return list(result.scalars().all())


@router.get("/{clinic_id}", response_model=ClinicRead, summary="Get clinic details")
async def get_clinic(
    clinic_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> Clinic:
    result = await db.execute(select(Clinic).where(Clinic.id == clinic_id))
    clinic = result.scalar_one_or_none()
    if clinic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinic not found")
    if current_user.role == UserRole.MASTER and clinic.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return clinic


@router.patch("/{clinic_id}", response_model=ClinicRead, summary="Update clinic")
async def update_clinic(
    clinic_id: int,
    body: ClinicUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> Clinic:
    if current_user.role != UserRole.MASTER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Master only")
    result = await db.execute(select(Clinic).where(Clinic.id == clinic_id))
    clinic = result.scalar_one_or_none()
    if clinic is None or clinic.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinic not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(clinic, field, value)
    await db.flush()
    return clinic


@router.post("/{clinic_id}/dentists", status_code=status.HTTP_201_CREATED, summary="Assign a dentist to a clinic (Master only)")
async def assign_dentist(
    clinic_id: int,
    body: ClinicDentistAssign,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if current_user.role != UserRole.MASTER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Master only")
    result = await db.execute(select(Clinic).where(Clinic.id == clinic_id))
    clinic = result.scalar_one_or_none()
    if clinic is None or clinic.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinic not found")
    result = await db.execute(select(User).where(User.id == body.user_id))
    dentist = result.scalar_one_or_none()
    if dentist is None or dentist.role not in (UserRole.DENTIST, UserRole.ASSISTANT):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User not found or is not a dentist/assistant")
    result = await db.execute(select(ClinicDentist).where(ClinicDentist.clinic_id == clinic_id, ClinicDentist.user_id == body.user_id))
    if result.scalar_one_or_none() is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Dentist is already assigned to this clinic")
    assignment = ClinicDentist(clinic_id=clinic_id, user_id=body.user_id, is_active=True)
    db.add(assignment)
    await db.flush()
    return {"detail": "Dentist assigned successfully"}
