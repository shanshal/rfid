from datetime import datetime

from pydantic import BaseModel


class ScanRead(BaseModel):
    id: int
    rfid_tag: str
    instrument: str | None
    room: str
    timestamp: datetime


class InstrumentRead(BaseModel):
    id: int
    rfid: str
    name: str
    status: str
    location: str


class AlertRead(BaseModel):
    id: int
    type: str
    title: str
    message: str
    time: datetime
