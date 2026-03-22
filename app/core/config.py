# Config module stub
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "PanchangAPI"
    app_version: str = "1.0.0"
    debug: bool = True
    database_url: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/panchang_db")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    use_redis: bool = os.getenv("USE_REDIS", "False").lower() in ("true", "1", "t")
    ephe_path: str = os.getenv("EPHE_PATH", "./ephe")

    class Config:
        env_file = ".env"

settings = Settings()
