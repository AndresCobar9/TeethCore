"""
API v1 — aggregates all feature routers under the /api/v1 prefix.
"""

from fastapi import APIRouter

from app.api.v1 import auth, clinics, patients, payments, treatments, users

router = APIRouter(prefix="/api/v1")

router.include_router(auth.router)
router.include_router(users.router)
router.include_router(clinics.router)
router.include_router(patients.router)
router.include_router(treatments.router)
router.include_router(payments.router)
