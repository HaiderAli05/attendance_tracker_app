from fastapi import APIRouter, Depends, Path

from src.app.core.database import DbSession
from src.app.core.security import require_admin
from src.app.modules.devices import service
from src.app.modules.devices.schemas import DeviceCreate, DeviceOut, CommandOut, DeviceUpdate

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


@router.get("/{device_id}/commands", response_model=list[CommandOut])
async def commands(db: DbSession, device_id: int = Path(ge=1, le=2**63 - 1)):
    return await service.list_commands(db, device_id)


@router.patch("/{device_id}", response_model=DeviceOut)
async def update(data: DeviceUpdate, db: DbSession,
                 device_id: int = Path(ge=1, le=2**63 - 1)):
    device = await service.update(db, device_id, data)
    await db.commit()
    return device