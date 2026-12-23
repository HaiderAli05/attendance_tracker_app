from fastapi import APIRouter, Depends

from src.app.core.database import DbSession
from src.app.core.security import require_admin
from src.app.modules.devices import service
from src.app.modules.devices.schemas import DeviceCreate, DeviceOut

router = APIRouter(prefix="/devices", tags=["Devices"],
                   dependencies=[Depends(require_admin)])


@router.post("", response_model=DeviceOut, status_code=201)
async def register(data: DeviceCreate, db: DbSession):
    device = await service.register(db, data)
    await db.commit()
    return device

@router.get("", response_model=list[DeviceOut])
async def list_devices(db: DbSession):
    return await service.list_devices(db)