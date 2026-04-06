from fastapi import APIRouter

from app.schemas.tracking import AlertRead
from app.services.tracking_service import list_alerts

router = APIRouter()


@router.get("", response_model=list[AlertRead])
def get_alerts() -> list[AlertRead]:
    return list_alerts()
