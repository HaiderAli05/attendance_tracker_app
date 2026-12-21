from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Attendance Tracker App"
    PROJECT_DESCRIPTION: str = "This is a simple attendance tracker application built with FastAPI."
    API_V1_PREFIX: str = "/api/v1"

settings = Settings()
