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
    # Only for projects that still sign tokens with the LEGACY shared secret (HS256).
    # Supabase -> Project Settings -> JWT Keys -> "Legacy JWT Secret". Leave empty for new (ES256/RS256) projects.
    # If empty and a token is HS256, the backend asks Supabase directly whether the token is valid instead.
    SUPABASE_JWT_SECRET: str = Field(default="")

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
    AI_MODEL: str = Field(default="openai/gpt-oss-120b")

    DATABASE_URL: str = Field(default="")

    # ClickUp automation (leads, support and onboarding tasks)
    CLICKUP_API_TOKEN: str = Field(default="")
    CLICKUP_TEAM_ID: str = Field(default="")  # "Workspace ID" (needed only for the webhook)
    CLICKUP_LIST_ID: str = Field(default="")  # default list that receives every new task
    CLICKUP_LIST_ID_CONTACT: str = Field(default="")
    CLICKUP_LIST_ID_PROJECT: str = Field(default="")
    CLICKUP_LIST_ID_WAITLIST: str = Field(default="")
    CLICKUP_LIST_ID_FEEDBACK: str = Field(default="")
    CLICKUP_LIST_ID_SIGNUP: str = Field(default="")
    CLICKUP_LIST_ID_NEWSLETTER: str = Field(default="")
    CLICKUP_ASSIGNEE_IDS: str = Field(default="")  # comma separated ClickUp user ids
    CLICKUP_WEBHOOK_SECRET: str = Field(default="")  # returned by ClickUp when the webhook is created
    CLICKUP_DUE_IN_HOURS: int = Field(default=24)

    # --- ClickUp -> AI -> GitHub pull request pipeline (website change requests) ---
    # List where you create "change the website" tickets. Only tasks in THIS list can trigger the AI.
    CLICKUP_CHANGE_LIST_ID: str = Field(default="")
    # The status you set by hand to approve a ticket for the AI (compared case-insensitively).
    CLICKUP_CHANGE_TRIGGER_STATUS: str = Field(default="approved for ai")
    # Fine-grained GitHub token with "Contents: read/write" on the FRONTEND repo only.
    GITHUB_DISPATCH_TOKEN: str = Field(default="")
    GITHUB_FRONTEND_REPO: str = Field(default="")  # "owner/repo"
    GITHUB_DISPATCH_EVENT: str = Field(default="clickup-change-request")
    # Shared secret the GitHub workflow uses to call back /integrations/clickup/ci-callback
    CI_CALLBACK_SECRET: str = Field(default="")

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"

    @property
    def change_pipeline_enabled(self) -> bool:
        return bool(
            self.CLICKUP_API_TOKEN
            and self.CLICKUP_CHANGE_LIST_ID
            and self.GITHUB_DISPATCH_TOKEN
            and self.GITHUB_FRONTEND_REPO
        )

    @property
    def clickup_enabled(self) -> bool:
        return bool(self.CLICKUP_API_TOKEN and (self.CLICKUP_LIST_ID or self.CLICKUP_LIST_ID_CONTACT))

    def clickup_list_for(self, kind: str) -> str:
        specific = getattr(self, f"CLICKUP_LIST_ID_{kind.upper()}", "") or ""
        return specific or self.CLICKUP_LIST_ID

    @property
    def clickup_assignees(self) -> list[int]:
        out: list[int] = []
        for part in self.CLICKUP_ASSIGNEE_IDS.split(","):
            part = part.strip()
            if part.isdigit():
                out.append(int(part))
        return out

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
