from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.config import Settings, get_settings


# Supabase Auth "error_code" -> message a visitor understands.
_FRIENDLY = {
    "invalid_credentials": "Incorrect email or password.",
    "email_not_confirmed": "Please verify your email address first. Open the link we emailed you (check spam too).",
    "user_already_exists": "An account with this email already exists. Sign in, or use 'Forgot password'.",
    "email_exists": "An account with this email already exists. Sign in, or use 'Forgot password'.",
    "weak_password": "That password is too weak. Use at least 8 characters with letters and numbers.",
    "over_email_send_rate_limit": "Too many emails were sent just now. Please wait a minute and try again.",
    "over_request_rate_limit": "Too many attempts. Please wait a minute and try again.",
    "signup_disabled": "New sign-ups are currently disabled.",
    "email_address_invalid": "This email address is not accepted. Please use a real, reachable address.",
    "otp_expired": "This link has expired or was already used. Request a new one.",
}


def _error_message(data: dict[str, Any], fallback: str) -> str:
    code = str(data.get("error_code") or "")
    if code in _FRIENDLY:
        return _FRIENDLY[code]
    return str(data.get("msg") or data.get("message") or data.get("error_description") or fallback)


def _json(resp: httpx.Response) -> dict[str, Any]:
    try:
        data = resp.json() if resp.content else {}
    except ValueError:
        data = {"msg": resp.text[:200]}
    return data if isinstance(data, dict) else {}


class SupabaseAuthClient:
    """Thin async REST client for Supabase Auth endpoints (GoTrue)."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    def _headers(self, use_service_role: bool = False, bearer: str | None = None) -> dict[str, str]:
        api_key = self._settings.SUPABASE_SERVICE_ROLE_KEY if use_service_role else self._settings.SUPABASE_ANON_KEY
        if not self._settings.SUPABASE_URL or not api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Supabase authentication service is not configured.",
            )
        headers = {
            "apikey": api_key,
            "Content-Type": "application/json",
        }
        if bearer:
            headers["Authorization"] = f"Bearer {bearer}"
        elif use_service_role and not api_key.startswith("sb_"):
            headers["Authorization"] = f"Bearer {api_key}"
        return headers

    def _auth_url(self, path: str) -> str:
        return f"{self._settings.SUPABASE_URL.rstrip('/')}/auth/v1/{path.lstrip('/')}"

    async def sign_up(self, full_name: str, email: str, password: str) -> dict[str, Any]:
        redirect_to = f"{self._settings.FRONTEND_URL.split(',')[0].strip().rstrip('/')}/verify-email/"
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self._auth_url("signup"),
                params={"redirect_to": redirect_to},
                headers=self._headers(),
                json={"email": email, "password": password, "data": {"full_name": full_name}},
            )
        data = _json(resp)
        if resp.status_code >= 400:
            raise HTTPException(status_code=resp.status_code, detail=_error_message(data, "Registration failed."))
        user = data.get("user") or data
        # With "Confirm email" ON, Supabase answers an already-registered address with a fake user that has
        # no identities (and sends no email). Tell the visitor instead of letting them wait for nothing.
        if isinstance(user.get("identities"), list) and not user["identities"]:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=_FRIENDLY["user_already_exists"])
        return data

    async def sign_in_with_password(self, email: str, password: str) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self._auth_url("token?grant_type=password"),
                headers=self._headers(),
                json={"email": email, "password": password},
            )
        data = _json(resp)
        if resp.status_code >= 400:
            msg = _error_message(data, "Incorrect email or password.")
            if msg == "Invalid login credentials":
                msg = _FRIENDLY["invalid_credentials"]
            if resp.status_code == 429:
                code = status.HTTP_429_TOO_MANY_REQUESTS
            elif "confirm" in msg.lower() or "verify" in msg.lower():
                code = status.HTTP_403_FORBIDDEN
            else:
                code = status.HTTP_401_UNAUTHORIZED
            raise HTTPException(status_code=code, detail=msg)
        user = data.get("user") or {}
        if not user.get("email_confirmed_at") and not user.get("confirmed_at"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Please verify your email address before signing in.",
            )
        return data

    async def refresh_session(self, refresh_token: str) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self._auth_url("token?grant_type=refresh_token"),
                headers=self._headers(),
                json={"refresh_token": refresh_token},
            )
        data = _json(resp)
        if resp.status_code >= 400:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Your session has ended. Please sign in again.",
            )
        return data

    async def sign_out(self, access_token: str) -> None:
        if not access_token:
            return
        async with httpx.AsyncClient(timeout=10.0) as client:
            await client.post(
                self._auth_url("logout"),
                headers=self._headers(bearer=access_token),
            )

    async def send_password_reset(self, email: str) -> None:
        redirect_to = f"{self._settings.FRONTEND_URL.split(',')[0].strip().rstrip('/')}/reset-password/"
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self._auth_url("recover"),
                params={"redirect_to": redirect_to},
                headers=self._headers(),
                json={"email": email},
            )
        if resp.status_code >= 500:
            raise HTTPException(status_code=502, detail="Unable to send password reset email.")

    async def update_password(self, access_token: str, new_password: str) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.put(
                self._auth_url("user"),
                headers=self._headers(bearer=access_token),
                json={"password": new_password},
            )
        data = _json(resp)
        if resp.status_code >= 400:
            raise HTTPException(
                status_code=400 if resp.status_code in (401, 403) else resp.status_code,
                detail=_error_message(data, "Password reset failed. Request a new reset link."),
            )
        return data

    async def verify_otp_token_hash(self, token_hash: str, otp_type: str = "signup") -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self._auth_url("verify"),
                headers=self._headers(),
                json={"token_hash": token_hash, "type": otp_type},
            )
        data = _json(resp)
        if resp.status_code >= 400:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=_error_message(data, "Email verification link is invalid or expired."),
            )
        return data

    async def get_user_by_token(self, access_token: str) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                self._auth_url("user"),
                headers=self._headers(bearer=access_token),
            )
        if resp.status_code >= 400:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session.")
        return resp.json()


supabase_auth_client = SupabaseAuthClient()
