import secrets
from fastapi import Response

from app.core.config import Settings, get_settings


def _cookie_kwargs(settings: Settings) -> dict:
    samesite = settings.COOKIE_SAMESITE.lower()
    if samesite not in ("lax", "strict", "none"):
        samesite = "lax"
    secure = settings.is_production or samesite == "none"
    kwargs: dict = {
        "path": "/",
        "secure": secure,
        "samesite": samesite,
    }
    if settings.COOKIE_DOMAIN:
        kwargs["domain"] = settings.COOKIE_DOMAIN
    return kwargs


def set_auth_cookies(
    response: Response,
    access_token: str,
    refresh_token: str,
    settings: Settings | None = None,
) -> str:
    """Attach HttpOnly access/refresh JWT cookies and a readable CSRF token cookie."""
    cfg = settings or get_settings()
    base = _cookie_kwargs(cfg)

    response.set_cookie(
        key=cfg.ACCESS_COOKIE_NAME,
        value=access_token,
        httponly=True,
        max_age=cfg.ACCESS_COOKIE_MAX_AGE,
        **base,
    )
    response.set_cookie(
        key=cfg.REFRESH_COOKIE_NAME,
        value=refresh_token,
        httponly=True,
        max_age=cfg.REFRESH_COOKIE_MAX_AGE,
        **base,
    )
    csrf_token = secrets.token_urlsafe(32)
    response.set_cookie(
        key=cfg.CSRF_COOKIE_NAME,
        value=csrf_token,
        httponly=False,
        max_age=cfg.REFRESH_COOKIE_MAX_AGE,
        **base,
    )
    return csrf_token


def clear_auth_cookies(response: Response, settings: Settings | None = None) -> None:
    """Expire and remove all authentication and CSRF cookies on logout."""
    cfg = settings or get_settings()
    base = _cookie_kwargs(cfg)
    for cookie_name in (cfg.ACCESS_COOKIE_NAME, cfg.REFRESH_COOKIE_NAME, cfg.CSRF_COOKIE_NAME):
        response.delete_cookie(key=cookie_name, **base)
