"""
Clinic and ClinicDentist (assignment) models.
"""

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Clinic(Base, TimestampMixin):
    __tablename__ = "clinics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    owner_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    tax_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # --- Relationships ---
    owner: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="owned_clinics", lazy="selectin"
    )
    dentist_assignments: Mapped[list["ClinicDentist"]] = relationship(
        "ClinicDentist", back_populates="clinic", lazy="selectin"
    )
    patients: Mapped[list["Patient"]] = relationship(  # noqa: F821
        "Patient", back_populates="clinic", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Clinic {self.name}>"


class ClinicDentist(Base):
    """Many-to-many assignment between clinics and dentist users."""

    __tablename__ = "clinic_dentists"
    __table_args__ = (
        UniqueConstraint("clinic_id", "user_id", name="uq_clinic_dentist"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    clinic_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("clinics.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # --- Relationships ---
    clinic: Mapped["Clinic"] = relationship(
        "Clinic", back_populates="dentist_assignments"
    )
    user: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="clinic_assignments"
    )

    def __repr__(self) -> str:
        return f"<ClinicDentist clinic={self.clinic_id} user={self.user_id}>"
