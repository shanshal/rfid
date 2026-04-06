from app.db.tracking_store import tracking_store
from app.schemas.tracking import AlertRead, InstrumentRead, ScanRead


def list_scans() -> list[ScanRead]:
    return tracking_store.list_scans()


def list_instruments() -> list[InstrumentRead]:
    return tracking_store.list_instruments()


def list_alerts() -> list[AlertRead]:
    return tracking_store.list_alerts()


def ingest_scan(
    *,
    device_id: str,
    rfid_uid: str,
    instrument_name: str | None = None,
    room: str | None = None,
) -> ScanRead:
    return tracking_store.record_scan(
        device_id=device_id,
        rfid_uid=rfid_uid,
        instrument_name=instrument_name,
        room=room,
    )


def ingest_status(*, device_id: str, status: str) -> None:
    tracking_store.record_status(device_id=device_id, status=status)


def create_alert(*, level: str, title: str, message: str) -> AlertRead:
    return tracking_store.add_alert(level=level, title=title, message=message)
