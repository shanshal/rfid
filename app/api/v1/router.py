from fastapi import APIRouter

from app.api.v1.endpoints import alerts, health, instruments, scans, users

router = APIRouter()
router.include_router(health.router, tags=["Health"])
router.include_router(users.router, prefix="/users", tags=["Users"])
router.include_router(scans.router, prefix="/scans", tags=["Scans"])
router.include_router(instruments.router, prefix="/instruments", tags=["Instruments"])
router.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])
