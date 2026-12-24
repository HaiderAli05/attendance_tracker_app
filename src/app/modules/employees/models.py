from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from src.app.core.database import Base


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True)
    full_name: Mapped[str] = mapped_column(String(150))
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class DeviceUser(Base):
    """A PIN on one device, optionally linked to an employee."""
    __tablename__ = "device_users"
    __table_args__ = (UniqueConstraint("device_id", "pin"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"))
    pin: Mapped[str] = mapped_column(String(24))
    name: Mapped[str] = mapped_column(String(150), default="")
    privilege: Mapped[int] = mapped_column(default=0)
    card: Mapped[str | None] = mapped_column(String(32))
    employee_id: Mapped[int | None] = mapped_column(ForeignKey("employees.id"), index=True)
    synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))