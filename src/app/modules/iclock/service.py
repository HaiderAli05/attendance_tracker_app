import logging

from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from src.app.modules.attendance import service as attendance
from src.app.modules.devices import service as devices
from src.app.modules.iclock import parser
from src.app.modules.employees import service as employees


logger = logging.getLogger(__name__)


async def handshake(db: AsyncSession, serial: str) -> str:
    device = await devices.authenticate(db, serial)
    offset = datetime.now(ZoneInfo(device.timezone)).utcoffset()
    options = {
        "ATTLOGStamp": device.att_stamp, "OPERLOGStamp": device.op_stamp,
        "ErrorDelay": 60, "Delay": 30, "TransTimes": "00:00;14:00", "TransInterval": 1,
        # "TransFlag": "TransData AttLog OpLog", "Realtime": 1, "Encrypt": 0,
        "TransFlag": "TransData AttLog OpLog EnrollUser ChgUser",
        "TimeZone": int(offset.total_seconds() // 3600),
    }
    lines = "".join(f"{key}={value}\n" for key, value in options.items())
    return f"GET OPTION FROM: {device.serial_number}\n{lines}"


async def receive(db: AsyncSession, serial: str, table: str, stamp: str, body: str) -> int:
    device = await devices.authenticate(db, serial)
    logger.info("push table=%r lines=%d", table, len(body.splitlines()))
    if table == "ATTLOG":
        punches, rejected = parser.parse_attlog(body, device.timezone)
        direction = None if device.direction == "auto" else device.direction
        await attendance.record(db, device.id, punches, rejected, direction)
        if stamp:
            device.att_stamp = stamp
    elif table in ("OPERLOG", "USERINFO"):
        await employees.sync_device_users(db, device.id, parser.parse_users(body, table))
        if stamp and table == "OPERLOG":
            device.op_stamp = stamp
    return sum(1 for line in body.splitlines() if line.strip())


async def poll(db: AsyncSession, serial: str) -> str:
    device = await devices.authenticate(db, serial)
    commands = await devices.take_commands(db, device)
    return "".join(f"C:{c.id}:{c.command}\n" for c in commands) or "OK"


async def results(db: AsyncSession, serial: str, body: str) -> None:
    device = await devices.authenticate(db, serial)
    for command_id, code in parser.parse_command_results(body):
        await devices.complete_command(db, device, command_id, code)


async def ping(db: AsyncSession, serial: str) -> None:
    await devices.authenticate(db, serial)

async def check_address(db: AsyncSession, serial: str, address: str) -> None:
    await devices.check_address(db, serial, address)