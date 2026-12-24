from datetime import datetime

from pydantic import BaseModel, ConfigDict, computed_field

STATUS_LABELS = {0: "check_in", 1: "check_out", 2: "break_out",
                 3: "break_in", 4: "overtime_in", 5: "overtime_out"}


class PunchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str | None = None
    id: int
    device_id: int
    pin: str
    punched_at: datetime
    direction: str | None = None
    status: int
    verify_mode: int
    @computed_field
    @property
    def status_label(self) -> str:
        if self.direction:
            return f"check_{self.direction}"
        return STATUS_LABELS.get(self.status, "unknown")


class PunchPage(BaseModel):
    items: list[PunchOut]
    limit: int
    offset: int
    total: int

class PunchData(BaseModel):
    pin: str
    punched_at: datetime
    status: int
    verify_mode: int


class RejectedLineOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_id: int
    line: str
    created_at: datetime