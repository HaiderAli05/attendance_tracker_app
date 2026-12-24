from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, IPvAnyAddress, model_validator



class DeviceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    direction: Literal["in", "out", "auto"] = "auto"
    ip_address: IPvAnyAddress | None = None
    serial_number: str = Field(pattern=r"^[A-Za-z0-9]{1,32}$")
    name: str = Field(min_length=1, max_length=100, pattern=r"^[^<>]+$")
    timezone: str | None = None

    @field_validator("timezone")
    @classmethod
    def known_zone(cls, value):
        if value is not None:
            try:
                ZoneInfo(value)
            except Exception:
                raise ValueError("unknown timezone") from None
        return value


class DeviceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    direction: str
    ip_address: str | None
    id: int
    serial_number: str
    name: str
    timezone: str
    is_active: bool
    last_seen_at: datetime | None


class CommandOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    command: str
    status: str
    return_code: int | None


class DeviceUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=100, pattern=r"^[^<>]+$")
    direction: Literal["in", "out", "auto"] | None = None
    ip_address: IPvAnyAddress | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def no_nulls(self):
        for field in self.model_fields_set - {"ip_address"}:  # only the IP can be cleared
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self