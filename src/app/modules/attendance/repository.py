from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert

from src.app.modules.attendance.models import Punch


async def insert_punches(db: AsyncSession, rows: list[dict]) -> None:
    await db.execute(insert(Punch).values(rows).on_conflict_do_nothing())
    
async def list_punches(db: AsyncSession, limit: int, offset: int) -> list[Punch]:
    query = select(Punch).order_by(Punch.punched_at.desc(), Punch.id.desc())
    return list(await db.scalars(query.limit(limit).offset(offset)))