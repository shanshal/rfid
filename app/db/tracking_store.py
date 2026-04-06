from collections import deque
from datetime import UTC, datetime
from threading import Lock

from app.schemas.tracking import AlertRead, InstrumentRead, ScanRead


def _normalize_uid(uid: str) -> str:
    return uid.replace(" ", "").upper()


class TrackingStore:
    def __init__(self, max_scans: int = 500, max_alerts: int = 200) -> None:
        self._scan_id = 1
        self._alert_id = 1
        self._scans: deque[ScanRead] = deque(maxlen=max_scans)
        self._alerts: deque[AlertRead] = deque(maxlen=max_alerts)
        self._instruments: dict[str, InstrumentRead] = {}
        self._device_last_seen: dict[str, datetime] = {}
        self._lock = Lock()

    def record_scan(
        self,
        *,
        device_id: str,
        rfid_uid: str,
        instrument_name: str | None = None,
        room: str | None = None,
    ) -> ScanRead:
        now = datetime.now(UTC)
        normalized_uid = _normalize_uid(rfid_uid)
        resolved_room = room or f"Reader {device_id}"

        with self._lock:
            scan = ScanRead(
                id=self._scan_id,
                rfid_tag=normalized_uid,
                instrument=instrument_name,
                room=resolved_room,
                timestamp=now,
            )
            self._scan_id += 1
            self._scans.append(scan)

            previous = self._instruments.get(normalized_uid)
            name = instrument_name or (previous.name if previous else "Unknown")

            self._instruments[normalized_uid] = InstrumentRead(
                id=previous.id if previous else len(self._instruments) + 1,
                rfid=normalized_uid,
                name=name,
                status="In Use",
                location=resolved_room,
            )
            self._device_last_seen[device_id] = now
            return scan

    def record_status(self, *, device_id: str, status: str) -> None:
        now = datetime.now(UTC)
        with self._lock:
            self._device_last_seen[device_id] = now
            if status.lower() != "alive":
                self._append_alert_unlocked(
                    level="warning",
                    title="Reader Status Update",
                    message=f"Reader {device_id} reported status '{status}'.",
                    when=now,
                )

    def add_alert(self, *, level: str, title: str, message: str) -> AlertRead:
        now = datetime.now(UTC)
        with self._lock:
            return self._append_alert_unlocked(level=level, title=title, message=message, when=now)

    def list_scans(self) -> list[ScanRead]:
        with self._lock:
            return list(reversed(self._scans))

    def list_instruments(self) -> list[InstrumentRead]:
        with self._lock:
            return sorted(self._instruments.values(), key=lambda item: item.id)

    def list_alerts(self) -> list[AlertRead]:
        with self._lock:
            return list(reversed(self._alerts))

    def _append_alert_unlocked(self, *, level: str, title: str, message: str, when: datetime) -> AlertRead:
        alert = AlertRead(
            id=self._alert_id,
            type=level,
            title=title,
            message=message,
            time=when,
        )
        self._alert_id += 1
        self._alerts.append(alert)
        return alert


tracking_store = TrackingStore()
