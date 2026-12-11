from dataclasses import dataclass

from fastapi import Depends, HTTPException, Request, status

from app.core.config import get_settings
from app.core.csrf import verify_csrf_if_cookie_auth
from app.core.security import AuthenticatedUser, jwt_verifier
from app.database.repositories import repository


@dataclass(frozen=True)
class RequestAuthContext:
    user: AuthenticatedUser
    token: str
    role: str


def extract_access_token(request: Request) -> str | None:
    auth_header = request.headers.get("authorization") or ""
    if auth_header.lower().startswith("bearer "):
        token = auth_header[7:].strip()
        if token:
            return token
    settings = get_settings()
    cookie_token = request.cookies.get(settings.ACCESS_COOKIE_NAME)
    if cookie_token:
        return cookie_token.strip()
    return None


async def get_current_user(request: Request) -> RequestAuthContext:
    verify_csrf_if_cookie_auth(request)
    token = extract_access_token(request)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    verified = jwt_verifier.verify_access_token(token, require_verified_email=True)
    profile, db_role = await repository.get_profile_and_role(verified.user_id, user_jwt=token)
    effective_role = "admin" if db_role == "admin" else verified.role
    if effective_role not in ("admin", "user"):
        effective_role = "user"
    if not verified.email_verified and profile and profile.get("email_verified"):
        verified = AuthenticatedUser(
            user_id=verified.user_id,
            email=verified.email or profile.get("email", ""),
            email_verified=True,
            role=effective_role,
            claims=verified.claims,
        )
    return RequestAuthContext(user=verified, token=token, role=effective_role)


async def get_optional_user(request: Request) -> RequestAuthContext | None:
    token = extract_access_token(request)
    if not token:
        return None
    try:
        verified = jwt_verifier.verify_access_token(token, require_verified_email=False)
        _, db_role = await repository.get_profile_and_role(verified.user_id, user_jwt=token)
        return RequestAuthContext(user=verified, token=token, role=db_role)
    except HTTPException:
        return None


async def get_current_admin(ctx: RequestAuthContext = Depends(get_current_user)) -> RequestAuthContext:
    if ctx.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator role required.",
        )
    return ctx
