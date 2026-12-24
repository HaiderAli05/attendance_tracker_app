"""Public API of the devices module. Other modules import only this file."""
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import UTC, datetime, timedelta

from src.app.core.config import get_settings
from src.app.core.errors import ConflictError, ForbiddenError, NotFoundError
from src.app.modules.devices.models import Device, DeviceCommand
from src.app.modules.devices.schemas import DeviceCreate, DeviceUpdate
from src.app.modules.devices import repository

FIRST_SYNC = (
    "DATA QUERY USERINFO",
    "DATA QUERY ATTLOG StartTime=2020-01-01 00:00:00\tEndTime=2030-12-31 23:59:59",
)


async def register(db: AsyncSession, data: DeviceCreate) -> Device:
    address = str(data.ip_address) if data.ip_address else None
    device = Device(direction=data.direction, ip_address=address,
                    serial_number=data.serial_number, name=data.name,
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

async def get(db: AsyncSession, device_id: int) -> Device:
    device = await repository.by_id(db, device_id)
    if device is None:
        raise NotFoundError("Device not found")
    return device

async def list_commands(db: AsyncSession, device_id: int):
    await get(db, device_id)
    return await repository.list_commands(db, device_id)


async def take_commands(db: AsyncSession, device: Device) -> list[DeviceCommand]:
    now = datetime.now(UTC)
    commands = await repository.claimable(db, device.id, now - timedelta(minutes=5))
    for item in commands:
        item.status, item.sent_at, item.attempts = "sent", now, item.attempts + 1
    return commands


async def complete_command(db: AsyncSession, device: Device, command_id: int, code: int) -> None:
    item = await repository.command(db, device.id, command_id)
    if item:
        item.status, item.return_code = ("success" if code >= 0 else "failed"), code


async def update(db: AsyncSession, device_id: int, data: DeviceUpdate) -> Device:
    device = await get(db, device_id)
    for field, value in data.model_dump(mode="json", exclude_unset=True).items():
        setattr(device, field, value)
    return device


async def check_address(db: AsyncSession, serial: str, address: str) -> None:
    device = await repository.by_serial(db, serial)
    if device and device.ip_address and device.ip_address != address:
        raise ForbiddenError("Unexpected device address")