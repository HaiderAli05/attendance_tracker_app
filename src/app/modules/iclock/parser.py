import re
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from src.app.core.security import clean_text
from src.app.modules.attendance.service import PunchData
from src.app.modules.employees.service import DeviceUserData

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



def parse_users(body: str, table: str) -> list[DeviceUserData]:
    """Passwords and biometric templates are never read."""
    users = []
    for line in body.splitlines():
        if line.startswith("USER "):
            line = line[5:]
        elif table != "USERINFO":
            continue
        fields = dict(part.split("=", 1) for part in line.split("\t") if "=" in part)
        pin = fields.get("PIN", "")
        if not _PIN.fullmatch(pin):
            continue
        privilege = fields.get("Pri", "0")
        users.append(DeviceUserData(
            pin=pin, name=clean_text(fields.get("Name", ""), 150),
            privilege=int(privilege) if privilege.isdecimal() and len(privilege) < 4 else 0,
            card=clean_text(fields.get("Card", ""), 32) or None))
    return users


def parse_command_results(body: str) -> list[tuple[int, int]]:
    found = re.findall(r"^ID=(\d{1,18})&Return=(-?\d{1,9})", body, re.MULTILINE)
    return [(int(i), int(code)) for i, code in found]