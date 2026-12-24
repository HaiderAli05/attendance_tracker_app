from sqlalchemy.ext.asyncio import AsyncSession

from src.app.modules.attendance.models import RejectedLine
from src.app.modules.attendance.schemas import PunchData
from src.app.modules.attendance import repository
from src.app.modules.attendance.schemas import PunchOut, PunchPage
from src.app.modules.employees import service as employees


async def list_punches(db: AsyncSession, limit: int, offset: int,
                       device_id: int | None = None) -> PunchPage:
    punches = await repository.list_punches(db, limit, offset, device_id)
    names = await employees.display_names(db, {(p.device_id, p.pin) for p in punches})
    items = []
    for punch in punches:
        item = PunchOut.model_validate(punch)
        item.name = names.get((punch.device_id, punch.pin)) or None
        items.append(item)
    total = await repository.count_punches(db, device_id)
    return PunchPage(items=items, total=total, limit=limit, offset=offset)

async def record(db: AsyncSession, device_id: int, punches: list[PunchData],
                 rejected: list[str], direction: str | None = None) -> None:
    rows = [{"device_id": device_id, "direction": direction, **p.model_dump()}
            for p in punches]
    for start in range(0, len(rows), 1000):
        await repository.insert_punches(db, rows[start:start + 1000])
    db.add_all(RejectedLine(device_id=device_id, line=line[:500]) for line in rejected)


async def list_rejected(db: AsyncSession):
    return await repository.rejected_lines(db)