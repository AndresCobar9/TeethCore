"""
Treatment and TreatmentTooth models — tenant-scoped via clinic_id.
"""

import enum
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TenantMixin, TimestampMixin


class TreatmentStatus(str, enum.Enum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Treatment(Base, TimestampMixin, TenantMixin):
    __tablename__ = "treatments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    dentist_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[TreatmentStatus] = mapped_column(
        Enum(TreatmentStatus, values_callable=lambda e: [x.value for x in e]),
        default=TreatmentStatus.PLANNED, nullable=False
    )
    cost: Mapped[float] = mapped_column(
        Numeric(precision=12, scale=2), nullable=False, default=0
    )
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # --- Relationships ---
    patient: Mapped["Patient"] = relationship(  # noqa: F821
        "Patient", back_populates="treatments"
    )
    dentist: Mapped["User | None"] = relationship("User", lazy="selectin")  # noqa: F821
    teeth: Mapped[list["TreatmentTooth"]] = relationship(
        "TreatmentTooth", back_populates="treatment", lazy="selectin",
        cascade="all, delete-orphan",
    )
    payments: Mapped[list["Payment"]] = relationship(  # noqa: F821
        "Payment", back_populates="treatment", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Treatment {self.name} status={self.status.value}>"


class TreatmentTooth(Base):
    """Maps a treatment to specific dental pieces (FDI notation 1–32)."""

    __tablename__ = "treatment_teeth"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    treatment_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("treatments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tooth_number: Mapped[int] = mapped_column(Integer, nullable=False)
    surface: Mapped[str | None] = mapped_column(String(50), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # --- Relationships ---
    treatment: Mapped["Treatment"] = relationship(
        "Treatment", back_populates="teeth"
    )

    def __repr__(self) -> str:
        return f"<TreatmentTooth #{self.tooth_number}>"
