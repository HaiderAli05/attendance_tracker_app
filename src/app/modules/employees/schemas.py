from pydantic import BaseModel, ConfigDict, Field


class EmployeeCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    code: str = Field(pattern=r"^[A-Za-z0-9_-]{1,32}$")
    full_name: str = Field(min_length=1, max_length=150, pattern=r"^[^<>]+$")


class EmployeeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    full_name: str
    is_active: bool

class DeviceUserOut(BaseModel):
    device_id: int
    pin: str
    device_name: str


class EmployeeDetail(EmployeeOut):
    device_users: list[DeviceUserOut] = []

class EmployeePage(BaseModel):
    items: list[EmployeeDetail]
    total: int
    limit: int
    offset: int

class DeviceUserLink(BaseModel):
    model_config = ConfigDict(extra="forbid")
    device_id: int = Field(ge=1, le=2**63 - 1)
    pin: str = Field(pattern=r"^[A-Za-z0-9]{1,24}$")


class DeviceUserData(BaseModel):
    pin: str
    name: str = ""
    privilege: int = 0
    card: str | None = None


class EmployeeUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    full_name: str = Field(min_length=1, max_length=150, pattern=r"^[^<>]+$")