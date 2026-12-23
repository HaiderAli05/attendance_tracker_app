"""Public API of the devices module. Other modules import only this file."""
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import UTC, datetime

from src.app.core.config import get_settings
from src.app.core.errors import ConflictError, ForbiddenError
from src.app.modules.devices.models import Device, DeviceCommand
from src.app.modules.devices.schemas import DeviceCreate
from src.app.modules.devices import repository

FIRST_SYNC = (
    "DATA QUERY USERINFO",
    "DATA QUERY ATTLOG StartTime=2020-01-01 00:00:00\tEndTime=2030-12-31 23:59:59",
)


async def register(db: AsyncSession, data: DeviceCreate) -> Device:
    device = Device(serial_number=data.serial_number, name=data.name,
                    timezone=data.timezone or get_settings().default_timezone)
    db.add(device)
    try:
        await db.flush()
    except IntegrityError:
        raise ConflictError("A device with this serial number already exists") from None
    db.add_all(DeviceCommand(device_id=device.id, command=c) for c in FIRST_SYNC)
    return device

async def list_devices(db: AsyncSession) -> list[Device]:
    return await repository.list_all(db)

async def authenticate(db: AsyncSession, serial: str) -> Device:
    device = await repository.by_serial(db, serial)
    if device is None or not device.is_active:
        raise ForbiddenError("Unknown device")
    device.last_seen_at = datetime.now(UTC)
    return device