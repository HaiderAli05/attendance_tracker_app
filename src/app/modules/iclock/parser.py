import re
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from src.app.core.security import clean_text
from src.app.modules.attendance.service import PunchData

_PIN = re.compile(r"[A-Za-z0-9]{1,24}")


def parse_attlog(body: str, timezone: str) -> tuple[list[PunchData], list[str]]:
    zone = ZoneInfo(timezone)
    punches, rejected = [], []
    for line in filter(str.strip, body.splitlines()):
        try:
            pin, when, status, verify = line.split("\t")[:4]
            if not _PIN.fullmatch(pin):
                raise ValueError("bad pin")
            status_code, verify_code = int(status), int(verify)
            if not (0 <= status_code <= 255 and 0 <= verify_code <= 255):
                raise ValueError("code out of range")
            local = datetime.strptime(when, "%Y-%m-%d %H:%M:%S").replace(tzinfo=zone)
            punches.append(PunchData(pin=pin, punched_at=local.astimezone(UTC),
                                     status=status_code, verify_mode=verify_code))
        except ValueError:
            rejected.append(clean_text(line.replace("\t", " | "), 500))
    return punches, rejected