import hmac
from fastapi import HTTPException, Request, status

from app.core.config import get_settings


def verify_csrf_if_cookie_auth(request: Request) -> None:
    """Validate double-submit CSRF token and Origin when cookie authentication is used."""
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return

    settings = get_settings()
    has_auth_cookie = bool(
        request.cookies.get(settings.ACCESS_COOKIE_NAME)
        or request.cookies.get(settings.REFRESH_COOKIE_NAME)
    )
    if not has_auth_cookie:
        return

    # If caller sends an explicit Authorization Bearer token from BFF, still verify Origin if present
    origin = (request.headers.get("origin") or "").rstrip("/")
    if origin and origin not in settings.allowed_origins:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Origin not permitted for authenticated request.",
        )

    cookie_csrf = request.cookies.get(settings.CSRF_COOKIE_NAME) or ""
    header_csrf = request.headers.get("x-csrf-token") or ""
    if cookie_csrf:
        if not header_csrf or not hmac.compare_digest(cookie_csrf, header_csrf):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid or missing CSRF token.",
            )
