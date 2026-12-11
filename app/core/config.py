from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings loaded strictly from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_ENV: str = Field(default="development")
    APP_SECRET_KEY: str = Field(default="change-me-in-production")
    FRONTEND_URL: str = Field(default="http://localhost:3000")
    BACKEND_URL: str = Field(default="http://localhost:8000")

    COOKIE_DOMAIN: str = Field(default="")
    COOKIE_SAMESITE: str = Field(default="lax")
    ACCESS_COOKIE_NAME: str = Field(default="tt_access_token")
    REFRESH_COOKIE_NAME: str = Field(default="tt_refresh_token")
    CSRF_COOKIE_NAME: str = Field(default="tt_csrf_token")
    ACCESS_COOKIE_MAX_AGE: int = Field(default=3600)
    REFRESH_COOKIE_MAX_AGE: int = Field(default=60 * 60 * 24 * 14)

    SUPABASE_URL: str = Field(default="")
    SUPABASE_ANON_KEY: str = Field(default="")
    SUPABASE_SERVICE_ROLE_KEY: str = Field(default="")
    SUPABASE_JWT_ISSUER: str = Field(default="")
    SUPABASE_JWKS_URL: str = Field(default="")
    SUPABASE_JWT_AUDIENCE: str = Field(default="authenticated")

    SMTP_HOST: str = Field(default="")
    SMTP_PORT: int = Field(default=587)
    SMTP_USERNAME: str = Field(default="")
    SMTP_PASSWORD: str = Field(default="")
    SMTP_FROM_EMAIL: str = Field(default="no-reply@texttechsolutions.com")
    SMTP_FROM_NAME: str = Field(default="Text Tech Ai innovations")
    SMTP_USE_TLS: bool = Field(default=True)
    SMTP_USE_SSL: bool = Field(default=False)
    ADMIN_NOTIFICATION_EMAIL: str = Field(default="admin@texttechsolutions.com")

    AI_PROVIDER: str = Field(default="kb")
    AI_API_KEY: str = Field(default="")
    AI_MODEL: str = Field(default="gemini-2.5-flash")

    DATABASE_URL: str = Field(default="")

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"

    @property
    def resolved_jwks_url(self) -> str:
        if self.SUPABASE_JWKS_URL:
            return self.SUPABASE_JWKS_URL
        if self.SUPABASE_URL:
            return f"{self.SUPABASE_URL.rstrip('/')}/auth/v1/.well-known/jwks.json"
        return ""

    @property
    def resolved_jwt_issuer(self) -> str:
        if self.SUPABASE_JWT_ISSUER:
            return self.SUPABASE_JWT_ISSUER
        if self.SUPABASE_URL:
            return f"{self.SUPABASE_URL.rstrip('/')}/auth/v1"
        return ""

    @property
    def allowed_origins(self) -> list[str]:
        origins = [o.strip().rstrip("/") for o in self.FRONTEND_URL.split(",") if o.strip()]
        return origins or ["http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
