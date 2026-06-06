"""
Payment model — tenant-scoped via clinic_id.
"""

import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TenantMixin, TimestampMixin


class PaymentMethod(str, enum.Enum):
    CASH = "cash"
    CARD = "card"
    TRANSFER = "transfer"
    INSURANCE = "insurance"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    REFUNDED = "refunded"


class Payment(Base, TimestampMixin, TenantMixin):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    treatment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("treatments.id", ondelete="SET NULL"), nullable=True
    )
    amount: Mapped[float] = mapped_column(
        Numeric(precision=12, scale=2), nullable=False
    )
    payment_method: Mapped[PaymentMethod] = mapped_column(
        Enum(PaymentMethod, values_callable=lambda e: [x.value for x in e]),
        nullable=False
    )
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus, values_callable=lambda e: [x.value for x in e]),
        default=PaymentStatus.PENDING, nullable=False
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    payment_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    # --- Relationships ---
    patient: Mapped["Patient"] = relationship(  # noqa: F821
        "Patient", back_populates="payments"
    )
    treatment: Mapped["Treatment | None"] = relationship(  # noqa: F821
        "Treatment", back_populates="payments"
    )

    def __repr__(self) -> str:
        return f"<Payment {self.amount} {self.status.value}>"
