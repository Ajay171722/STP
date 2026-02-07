from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./smart_planner.db"
    secret_key: str = "change-in-production"
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    from_email: str = ""
    reminder_check_minutes: int = 15
    frontend_origin: str = "http://localhost:3000"
    # Google (optional) – leave empty to hide Google integration
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:3000/google/callback"

    class Config:
        env_file = ".env"


@lru_cache
def get_settings():
    return Settings()
