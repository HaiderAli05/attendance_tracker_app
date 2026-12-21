from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    PROJECT_NAME: str = "Attendance Tracker App"
    PROJECT_DESCRIPTION: str = (
        "This is a simple attendance tracker application built with FastAPI."
    )
    API_V1_PREFIX: str = "/api/v1"
    # DEVICE_IP: str = "000.000.0.000"
    # DEVICE_PORT: int = 0
    # DEVICE_PASSWORD: int = 0
    # DEVICE_TIMEOUT: int = 10
    # API_KEY: str = ""
    ALLOWED_SERIALS: str | set[str] = set()

    @field_validator("ALLOWED_SERIALS", mode="before")
    @classmethod
    def parse_serials(cls, value: str | set[str]) -> set[str]:
        if isinstance(value, str):
            return {sn.strip() for sn in value.split(",") if sn.strip()}
        return value


settings = Settings()
