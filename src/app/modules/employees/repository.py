from sqlalchemy import func, select, tuple_, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.modules.employees.models import DeviceUser, Employee


async def list_employees(db: AsyncSession, limit: int, offset: int):
    query = select(Employee).order_by(Employee.id).limit(limit).offset(offset)
    return list(await db.scalars(query))


async def link(db: AsyncSession, device_id: int, pin: str, employee_id: int) -> None:
    statement = insert(DeviceUser).values(device_id=device_id, pin=pin, employee_id=employee_id)
    await db.execute(statement.on_conflict_do_update(
        index_elements=["device_id", "pin"], set_={"employee_id": employee_id}))


async def upsert_device_users(db: AsyncSession, rows: list[dict]) -> None:
    statement = insert(DeviceUser).values(rows)
    await db.execute(statement.on_conflict_do_update(
        index_elements=["device_id", "pin"],
        set_={c: statement.excluded[c] for c in ("name", "privilege", "card", "synced_at")}))


async def names(db: AsyncSession, keys: list[tuple[int, str]]):
    query = (
        select(DeviceUser.device_id, DeviceUser.pin,
               func.coalesce(Employee.full_name, DeviceUser.name))
        .outerjoin(Employee, Employee.id == DeviceUser.employee_id)
        .where(tuple_(DeviceUser.device_id, DeviceUser.pin).in_(keys))
    )
    return (await db.execute(query)).all()

async def device_user(db: AsyncSession, device_id: int, pin: str) -> DeviceUser | None:
    return await db.scalar(select(DeviceUser).where(
        DeviceUser.device_id == device_id, DeviceUser.pin == pin))


async def unlink(db: AsyncSession, device_id: int, pin: str, employee_id: int) -> int:
    result = await db.execute(update(DeviceUser).where(
        DeviceUser.device_id == device_id, DeviceUser.pin == pin,
        DeviceUser.employee_id == employee_id).values(employee_id=None))
    return result.rowcount


async def device_users_of(db: AsyncSession, employee_ids: list[int]) -> list[DeviceUser]:
    query = select(DeviceUser).where(DeviceUser.employee_id.in_(employee_ids))
    return list(await db.scalars(query.order_by(DeviceUser.device_id, DeviceUser.pin)))


async def count_employees(db: AsyncSession) -> int:
    return await db.scalar(select(func.count()).select_from(Employee))