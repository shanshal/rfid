from fastapi import APIRouter

from app.schemas.tracking import InstrumentRead
from app.services.tracking_service import list_instruments

router = APIRouter()


@router.get("", response_model=list[InstrumentRead])
def get_instruments() -> list[InstrumentRead]:
    return list_instruments()
