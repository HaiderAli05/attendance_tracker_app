from fastapi import APIRouter, Depends, Query

from src.app.core.database import DbSession
from src.app.core.security import require_admin
from src.app.modules.attendance import service
from src.app.modules.attendance.schemas import PunchPage, RejectedLineOut

router = APIRouter(prefix="/attendance", tags=["Attendance"],
                   dependencies=[Depends(require_admin)])


@router.get("", response_model=PunchPage)
async def list_punches(db: DbSession, limit: int = Query(50, ge=1, le=200),
                       offset: int = Query(0, ge=0),
                       device_id: int | None = Query(None, ge=1, le=2**63 - 1)):
    return await service.list_punches(db, limit, offset, device_id)

@router.get("/rejected", response_model=list[RejectedLineOut])
async def rejected(db: DbSession):
    return await service.list_rejected(db)