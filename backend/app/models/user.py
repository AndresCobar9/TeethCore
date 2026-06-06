"""
User model — covers Master, Dentist, and Assistant roles.
"""

import enum

from sqlalchemy import Boolean, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class UserRole(str, enum.Enum):
    MASTER = "master"
    DENTIST = "dentist"
    ASSISTANT = "assistant"


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    first_name: Mapped[str] = mapped_column(String(150), nullable=False)
    last_name: Mapped[str] = mapped_column(String(150), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, values_callable=lambda e: [x.value for x in e]),
        nullable=False, default=UserRole.DENTIST
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Only master users have a subscription
    subscription_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("subscriptions.id"), nullable=True
    )

    # --- Relationships ---
    subscription: Mapped["Subscription | None"] = relationship(  # noqa: F821
        "Subscription", back_populates="owner", lazy="selectin"
    )
    owned_clinics: Mapped[list["Clinic"]] = relationship(  # noqa: F821
        "Clinic", back_populates="owner", lazy="selectin"
    )
    clinic_assignments: Mapped[list["ClinicDentist"]] = relationship(  # noqa: F821
        "ClinicDentist", back_populates="user", lazy="selectin"
    )

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __repr__(self) -> str:
        return f"<User {self.email} role={self.role.value}>"
