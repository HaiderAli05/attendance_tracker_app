import hmac
import re
from ipaddress import ip_address, ip_network
from typing import Annotated

from fastapi import Header, Request

from src.app.core.config import get_settings
from src.app.core.errors import ForbiddenError, UnauthorizedError

_UNSAFE = re.compile(r"[\x00-\x1f\x7f<>]")


def clean_text(value: str, max_length: int) -> str:
    """For text coming from devices: drop control characters and angle brackets."""
    return _UNSAFE.sub("", value).strip()[:max_length]


def require_admin(x_api_key: Annotated[str, Header()] = "") -> None:
    """Temporary guard. Replace with JWT + RBAC when the identity module arrives."""
    if not hmac.compare_digest(x_api_key.encode(), str(get_settings().admin_api_key).encode()):
        raise UnauthorizedError()


def require_device_network(request: Request) -> None:
    host = request.client.host if request.client else ""
    try:
        address = ip_address(host)
    except ValueError:
        raise ForbiddenError() from None
    networks = get_settings().device_allowed_networks.split(",")
    if not any(address in ip_network(n.strip()) for n in networks):
        raise ForbiddenError()