from functools import lru_cache

from pydantic import EmailStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    anthropic_api_key: str | None = None
    openai_api_key: str | None = None
    gemini_api_key: str | None = None
    resend_api_key: str | None = None
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    sender_email: EmailStr = "dalalstreetdaily@example.com"
    recipient_email: EmailStr | None = None
    timezone: str = "Asia/Kolkata"
    model_extraction: str = "claude-sonnet-4.6"
    model_classification: str = "claude-haiku-4.5"
    cost_cap_usd: float = 1.50
    send_provider: str = "resend"
    user_agent: str = "DalalStreetDaily/0.1 (+research digest; respects robots)"

    @field_validator(
        "anthropic_api_key",
        "openai_api_key",
        "gemini_api_key",
        "resend_api_key",
        "smtp_host",
        "smtp_username",
        "smtp_password",
        "recipient_email",
        mode="before",
    )
    @classmethod
    def blank_string_is_none(cls, value: object) -> object:
        if value == "":
            return None
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
