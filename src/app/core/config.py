from functools import lru_cache
from ipaddress import ip_network

from pydantic import Field, field_validator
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

    # Required: the app will not start without these
    database_url: str
    admin_api_key: str = Field(min_length=32)

    # Device and security settings
    device_allowed_networks: str = "127.0.0.0/8,192.168.0.0/16"
    default_timezone: str = "Asia/Riyadh"
    max_body_bytes: int = 2_000_000
    api_rate_per_minute: int = 120
    device_rate_per_minute: int = 600
    enable_docs: bool = False
    log_level: str = "INFO"

    # Used only by your OLD router. Delete after step 14.
    ALLOWED_SERIALS: str | set[str] = set()

    @field_validator("ALLOWED_SERIALS", mode="before")
    @classmethod
    def parse_serials(cls, value: str | set[str]) -> set[str]:
        if isinstance(value, str):
            return {sn.strip() for sn in value.split(",") if sn.strip()}
        return value

    @field_validator("device_allowed_networks")
    @classmethod
    def valid_networks(cls, value: str) -> str:
        for cidr in value.split(","):
            ip_network(cidr.strip())
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()  # keeps your existing imports working