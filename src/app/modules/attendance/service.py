from sqlalchemy.ext.asyncio import AsyncSession

from src.app.modules.attendance.models import RejectedLine
from src.app.modules.attendance.schemas import PunchData
from src.app.modules.attendance import repository
from src.app.modules.attendance.schemas import PunchOut, PunchPage


async def list_punches(db: AsyncSession, limit: int, offset: int) -> PunchPage:
    punches = await repository.list_punches(db, limit, offset)
    items = [PunchOut.model_validate(p) for p in punches]
    return PunchPage(items=items, limit=limit, offset=offset)

async def record(db: AsyncSession, device_id: int, punches: list[PunchData],
                 rejected: list[str]) -> None:
    rows = [{"device_id": device_id, **p.model_dump()} for p in punches]
    for start in range(0, len(rows), 1000):
        await repository.insert_punches(db, rows[start:start + 1000])
    db.add_all(RejectedLine(device_id=device_id, line=line[:500]) for line in rejected)