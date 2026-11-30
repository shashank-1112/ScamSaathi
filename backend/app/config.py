from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

_PLACEHOLDERS = {"", "change-me", "change-me-too"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    env: str = "dev"
    database_url: str = "sqlite:///./scamsaathi.db"
    secret_key: str = "change-me"
    app_base_url: str = "http://localhost:5173"

    wa_enabled: bool = False
    wa_token: str = ""
    wa_phone_number_id: str = ""
    wa_app_secret: str = ""
    wa_verify_token: str = ""
    wa_bot_number: str = "919000000000"
    wa_alert_template: str = "family_scam_alert"
    wa_template_lang: str = "en"
    wa_graph_version: str = "v21.0"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash-lite"

    free_daily_ai_checks: int = 5
    retention_days: int = 30
    internal_token: str = "change-me-too"

    session_days: int = 14
    login_link_minutes: int = 15
    invite_days: int = 7

    @property
    def is_dev(self) -> bool:
        return self.env == "dev"

    def validate_for_prod(self) -> None:
        """Refuse to run in production with example secrets or a half-configured WhatsApp."""
        if self.is_dev:
            return
        problems = []
        if self.secret_key in _PLACEHOLDERS or len(self.secret_key) < 32:
            problems.append("SECRET_KEY must be a random string of 32+ characters")
        if self.internal_token in _PLACEHOLDERS:
            problems.append("INTERNAL_TOKEN must be set")
        if self.database_url.startswith("sqlite"):
            problems.append("DATABASE_URL must point to Postgres in production")
        if self.wa_enabled:
            for name in ("wa_token", "wa_phone_number_id", "wa_app_secret", "wa_verify_token"):
                if not getattr(self, name):
                    problems.append(f"{name.upper()} is required when WA_ENABLED=true")
        if problems:
            raise RuntimeError("Invalid production config: " + "; ".join(problems))


@lru_cache
def get_settings() -> Settings:
    return Settings()
