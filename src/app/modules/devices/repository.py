from sqlalchemy import select, and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from src.app.modules.devices.models import Device, DeviceCommand


async def list_all(db: AsyncSession) -> list[Device]:
    return list(await db.scalars(select(Device).order_by(Device.id)))

async def by_serial(db: AsyncSession, serial: str) -> Device | None:
    return await db.scalar(select(Device).where(Device.serial_number == serial))

async def by_id(db: AsyncSession, device_id: int) -> Device | None:
    return await db.get(Device, device_id)


async def list_commands(db: AsyncSession, device_id: int):
    query = select(DeviceCommand).where(DeviceCommand.device_id == device_id)
    return list(await db.scalars(query.order_by(DeviceCommand.id.desc()).limit(100)))


async def claimable(db: AsyncSession, device_id: int, stale_before: datetime):
    query = (
        select(DeviceCommand)
        .where(DeviceCommand.device_id == device_id,
               or_(DeviceCommand.status == "pending",
                   and_(DeviceCommand.status == "sent",
                        DeviceCommand.sent_at < stale_before,
                        DeviceCommand.attempts < 3)))
        .order_by(DeviceCommand.id)
        .limit(10)
        .with_for_update(skip_locked=True)
    )
    return list(await db.scalars(query))


async def command(db: AsyncSession, device_id: int, command_id: int):
    return await db.scalar(select(DeviceCommand).where(
        DeviceCommand.id == command_id, DeviceCommand.device_id == device_id))