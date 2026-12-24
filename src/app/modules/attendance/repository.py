from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert

from src.app.modules.attendance.models import Punch, RejectedLine


async def insert_punches(db: AsyncSession, rows: list[dict]) -> None:
    await db.execute(insert(Punch).values(rows).on_conflict_do_nothing())
    
async def list_punches(db: AsyncSession, limit: int, offset: int,
                       device_id: int | None = None) -> list[Punch]:
    query = select(Punch).order_by(Punch.punched_at.desc(), Punch.id.desc())
    if device_id is not None:
        query = query.where(Punch.device_id == device_id)
    return list(await db.scalars(query.limit(limit).offset(offset)))


async def count_punches(db: AsyncSession, device_id: int | None = None) -> int:
    query = select(func.count()).select_from(Punch)
    if device_id is not None:
        query = query.where(Punch.device_id == device_id)
    return await db.scalar(query)

async def rejected_lines(db: AsyncSession) -> list[RejectedLine]:
    query = select(RejectedLine).order_by(RejectedLine.id.desc()).limit(100)
    return list(await db.scalars(query))

