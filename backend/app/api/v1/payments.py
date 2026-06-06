"""
Payment management endpoints — tenant-scoped via X-Clinic-Id header.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_clinic, get_db
from app.models.clinic import Clinic
from app.models.payment import Payment
from app.schemas.payment import PaymentCreate, PaymentRead, PaymentUpdate

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/", response_model=PaymentRead, status_code=status.HTTP_201_CREATED)
async def create_payment(body: PaymentCreate, clinic: Clinic = Depends(get_current_clinic), db: AsyncSession = Depends(get_db)) -> Payment:
    payment = Payment(clinic_id=clinic.id, patient_id=body.patient_id, treatment_id=body.treatment_id, amount=body.amount, payment_method=body.payment_method, notes=body.notes, payment_date=body.payment_date)
    db.add(payment)
    await db.flush()
    return payment


@router.get("/", response_model=list[PaymentRead])
async def list_payments(patient_id: int | None = None, clinic: Clinic = Depends(get_current_clinic), db: AsyncSession = Depends(get_db)) -> list[Payment]:
    query = select(Payment).where(Payment.clinic_id == clinic.id)
    if patient_id:
        query = query.where(Payment.patient_id == patient_id)
    return list((await db.execute(query)).scalars().all())


@router.get("/{payment_id}", response_model=PaymentRead)
async def get_payment(payment_id: int, clinic: Clinic = Depends(get_current_clinic), db: AsyncSession = Depends(get_db)) -> Payment:
    result = await db.execute(select(Payment).where(Payment.id == payment_id, Payment.clinic_id == clinic.id))
    payment = result.scalar_one_or_none()
    if payment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
    return payment


@router.patch("/{payment_id}", response_model=PaymentRead)
async def update_payment(payment_id: int, body: PaymentUpdate, clinic: Clinic = Depends(get_current_clinic), db: AsyncSession = Depends(get_db)) -> Payment:
    result = await db.execute(select(Payment).where(Payment.id == payment_id, Payment.clinic_id == clinic.id))
    payment = result.scalar_one_or_none()
    if payment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(payment, field, value)
    await db.flush()
    return payment
