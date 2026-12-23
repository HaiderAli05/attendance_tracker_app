from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from src.app.modules.attendance import service as attendance
from src.app.modules.devices import service as devices
from src.app.modules.iclock import parser


async def handshake(db: AsyncSession, serial: str) -> str:
    device = await devices.authenticate(db, serial)
    offset = datetime.now(ZoneInfo(device.timezone)).utcoffset()
    options = {
        "ATTLOGStamp": device.att_stamp, "OPERLOGStamp": device.op_stamp,
        "ErrorDelay": 60, "Delay": 30, "TransTimes": "00:00;14:00", "TransInterval": 1,
        "TransFlag": "TransData AttLog OpLog", "Realtime": 1, "Encrypt": 0,
        "TimeZone": int(offset.total_seconds() // 3600),
    }
    lines = "".join(f"{key}={value}\n" for key, value in options.items())
    return f"GET OPTION FROM: {device.serial_number}\n{lines}"


async def receive(db: AsyncSession, serial: str, table: str, stamp: str, body: str) -> int:
    device = await devices.authenticate(db, serial)
    if table == "ATTLOG":
        punches, rejected = parser.parse_attlog(body, device.timezone)
        await attendance.record(db, device.id, punches, rejected)
        if stamp:
            device.att_stamp = stamp
    return sum(1 for line in body.splitlines() if line.strip())


async def poll(db: AsyncSession, serial: str) -> str:
    await devices.authenticate(db, serial)
    return "OK"  # temporary: command delivery comes later