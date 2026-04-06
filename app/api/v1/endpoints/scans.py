from fastapi import APIRouter

from app.schemas.tracking import ScanRead
from app.services.tracking_service import list_scans

router = APIRouter()


@router.get("", response_model=list[ScanRead])
def get_scans() -> list[ScanRead]:
    return list_scans()
