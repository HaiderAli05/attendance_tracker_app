from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import UTC, datetime

from src.app.core.errors import ConflictError, NotFoundError
from src.app.modules.devices import service as devices
from src.app.modules.employees import repository
from src.app.modules.employees.models import Employee
from src.app.modules.employees.schemas import DeviceUserData, DeviceUserLink, EmployeeCreate, EmployeeUpdate, DeviceUserOut, EmployeeDetail, EmployeePage


async def create(db: AsyncSession, data: EmployeeCreate) -> Employee:
    employee = Employee(**data.model_dump())
    db.add(employee)
    try:
        await db.flush()
    except IntegrityError:
        raise ConflictError("Employee code already exists") from None
    return employee


async def _with_device_users(db: AsyncSession, employees: list[Employee]) -> list[EmployeeDetail]:
    details = {e.id: EmployeeDetail.model_validate(e) for e in employees}
    if details:
        for user in await repository.device_users_of(db, list(details)):
            details[user.employee_id].device_users.append(DeviceUserOut(
                device_id=user.device_id, pin=user.pin, device_name=user.name))
    return list(details.values())


async def list_employees(db: AsyncSession, limit: int, offset: int) -> EmployeePage:
    employees = await repository.list_employees(db, limit, offset)
    return EmployeePage(items=await _with_device_users(db, employees),
                        total=await repository.count_employees(db),
                        limit=limit, offset=offset)

async def get_detail(db: AsyncSession, employee_id: int) -> EmployeeDetail:
    employee = await db.get(Employee, employee_id)
    if employee is None:
        raise NotFoundError("Employee not found")
    return (await _with_device_users(db, [employee]))[0]

async def link_device_user(db: AsyncSession, employee_id: int, data: DeviceUserLink) -> None:
    if await db.get(Employee, employee_id) is None:
        raise NotFoundError("Employee not found")
    await devices.get(db, data.device_id)
    existing = await repository.device_user(db, data.device_id, data.pin)
    if existing is None or existing.synced_at is None:
        raise NotFoundError("This PIN is not enrolled on the device")
    if existing and existing.employee_id not in (None, employee_id):
        raise ConflictError("This PIN is already linked to another employee")
    await repository.link(db, data.device_id, data.pin, employee_id)


async def sync_device_users(db: AsyncSession, device_id: int,
                            users: list[DeviceUserData]) -> None:
    now = datetime.now(UTC)
    rows = list({u.pin: {"device_id": device_id, "synced_at": now, **u.model_dump()}
                 for u in users}.values())
    for start in range(0, len(rows), 1000):
        await repository.upsert_device_users(db, rows[start:start + 1000])


async def display_names(db: AsyncSession, keys: set[tuple[int, str]]) -> dict:
    if not keys:
        return {}
    return {(d, p): n for d, p, n in await repository.names(db, list(keys))}


async def unlink_device_user(db: AsyncSession, employee_id: int,
                             device_id: int, pin: str) -> None:
    if not await repository.unlink(db, device_id, pin, employee_id):
        raise NotFoundError("Link not found")


async def rename(db: AsyncSession, employee_id: int, data: EmployeeUpdate) -> Employee:
    employee = await db.get(Employee, employee_id)
    if employee is None:
        raise NotFoundError("Employee not found")
    employee.full_name = data.full_name
    return employee