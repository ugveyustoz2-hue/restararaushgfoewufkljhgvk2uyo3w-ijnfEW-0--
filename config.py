import json
from pydantic_settings import BaseSettings
from pydantic import field_validator

class Settings(BaseSettings):
    BOT_TOKEN: str = "YOUR_TELEGRAM_BOT_TOKEN_HERE"
    ADMIN_IDS: list[int] = [123456789]
    DB_PATH: str = "database/contacts.db"
    LOG_LEVEL: str = "INFO"
    MAX_CONTACTS_PER_USER: int = 1000
    THROTTLE_RATE: float = 0.5          # request limit in seconds
    EXPORT_PATH: str = "exports/"

    @field_validator("ADMIN_IDS", mode="before")
    @classmethod
    def parse_admin_ids(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except Exception:
                # Fallback to splitting by comma if it's not a JSON list
                v = v.strip().lstrip("[").rstrip("]")
                if not v:
                    return []
                return [int(x.strip()) for x in v.split(",") if x.strip()]
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
