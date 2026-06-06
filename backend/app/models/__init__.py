"""
Models package — import all models here so Alembic and the app can discover them.
"""

from app.models.base import Base, TenantMixin, TimestampMixin  # noqa: F401
from app.models.clinic import Clinic, ClinicDentist  # noqa: F401
from app.models.patient import ClinicalRecord, Patient  # noqa: F401
from app.models.payment import Payment, PaymentMethod, PaymentStatus  # noqa: F401
from app.models.subscription import Subscription  # noqa: F401
from app.models.treatment import Treatment, TreatmentStatus, TreatmentTooth  # noqa: F401
from app.models.user import User, UserRole  # noqa: F401
