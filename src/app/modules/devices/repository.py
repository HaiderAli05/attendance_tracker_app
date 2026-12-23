from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.modules.devices.models import Device


async def list_all(db: AsyncSession) -> list[Device]:
    return list(await db.scalars(select(Device).order_by(Device.id)))

async def by_serial(db: AsyncSession, serial: str) -> Device | None:
    return await db.scalar(select(Device).where(Device.serial_number == serial))