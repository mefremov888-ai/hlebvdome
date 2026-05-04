from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Увинские кренделя"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "change-me-in-production"
    DATABASE_URL: str = "postgresql+asyncpg://bakery:bakery@postgres:5432/bakery_platform"
    REDIS_URL: str = "redis://redis:6379/0"
    # comma-separated string in .env; exposed as list via .ALLOWED_ORIGINS property
    ALLOWED_ORIGINS_RAW: str = Field(
        default="http://localhost:3000,http://localhost:80",
        validation_alias="ALLOWED_ORIGINS",
    )
    ANTHROPIC_API_KEY: Optional[str] = None
    CLAUDE_MODEL: str = "claude-sonnet-4-20250514"
    YANDEX_DIRECT_TOKEN: Optional[str] = None
    KEYS_SO_API_KEY: Optional[str] = None
    SEO_DEFAULT_REGION: str = "Москва"
    PAYMENT_ENABLED: bool = False
    YOOKASSA_SHOP_ID: Optional[str] = None
    YOOKASSA_SECRET_KEY: Optional[str] = None
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    TELEGRAM_BOT_TOKEN: Optional[str] = None
    TELEGRAM_CHAT_ID: Optional[str] = None
    ONEC_BASE_URL: Optional[str] = None
    ONEC_API_KEY: Optional[str] = None
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = 10
    BACKUP_RETENTION_DAYS: int = 90
    MAX_PAGE_VERSIONS: int = 100

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def ALLOWED_ORIGINS(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS_RAW.split(",") if o.strip()]


_settings: Optional[Settings] = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
