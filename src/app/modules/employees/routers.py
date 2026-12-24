from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response

from src.app.core.database import DbSession
from src.app.core.security import require_admin
from src.app.modules.employees import service
from src.app.modules.employees.schemas import (
    DeviceUserLink,
    EmployeeCreate,
    EmployeeDetail,
    EmployeeOut,
    EmployeePage,
    EmployeeUpdate,
)

EmployeeId = Annotated[int, Path(ge=1, le=2**63 - 1)]
DeviceId = Annotated[int, Path(ge=1, le=2**63 - 1)]
Pin = Annotated[str, Path(pattern=r"^[A-Za-z0-9]{1,24}$")]

router = APIRouter(prefix="/employees", tags=["Employees"],
                   dependencies=[Depends(require_admin)])


@router.post("", response_model=EmployeeOut, status_code=201)
async def create(data: EmployeeCreate, db: DbSession):
    employee = await service.create(db, data)
    await db.commit()
    return employee


@router.get("", response_model=EmployeePage)
async def list_employees(db: DbSession, limit: int = Query(50, ge=1, le=200),
                         offset: int = Query(0, ge=0)):
    return await service.list_employees(db, limit, offset)


@router.get("/{employee_id}", response_model=EmployeeDetail)
async def get_employee(employee_id: EmployeeId, db: DbSession):
    return await service.get_detail(db, employee_id)


@router.patch("/{employee_id}", response_model=EmployeeOut)
async def rename(employee_id: EmployeeId, data: EmployeeUpdate, db: DbSession):
    employee = await service.rename(db, employee_id, data)
    await db.commit()
    return employee


@router.put("/{employee_id}/device-users", status_code=204)
async def link(employee_id: EmployeeId, data: DeviceUserLink, db: DbSession):
    await service.link_device_user(db, employee_id, data)
    await db.commit()
    return Response(status_code=204)


@router.delete("/{employee_id}/device-users/{device_id}/{pin}", status_code=204)
async def unlink(employee_id: EmployeeId, device_id: DeviceId, pin: Pin, db: DbSession):
    await service.unlink_device_user(db, employee_id, device_id, pin)
    await db.commit()
    return Response(status_code=204)