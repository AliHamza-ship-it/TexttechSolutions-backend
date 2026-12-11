from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.config import Settings, get_settings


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
        elif use_service_role:
            headers["Authorization"] = f"Bearer {api_key}"
        return headers

    def _auth_url(self, path: str) -> str:
        return f"{self._settings.SUPABASE_URL.rstrip('/')}/auth/v1/{path.lstrip('/')}"

    async def sign_up(self, full_name: str, email: str, password: str) -> dict[str, Any]:
        redirect_to = f"{self._settings.FRONTEND_URL.rstrip('/')}/verify-email"
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self._auth_url("signup"),
                headers=self._headers(),
                json={
                    "email": email,
                    "password": password,
                    "data": {"full_name": full_name},
                    "options": {"email_redirect_to": redirect_to},
                },
            )
        data = resp.json() if resp.content else {}
        if resp.status_code >= 400:
            raise HTTPException(
                status_code=resp.status_code,
                detail=data.get("msg") or data.get("error_description") or "Registration failed.",
            )
        return data

    async def sign_in_with_password(self, email: str, password: str) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self._auth_url("token?grant_type=password"),
                headers=self._headers(),
                json={"email": email, "password": password},
            )
        data = resp.json() if resp.content else {}
        if resp.status_code >= 400:
            msg = data.get("error_description") or data.get("msg") or "Invalid email or password."
            code = status.HTTP_403_FORBIDDEN if "confirm" in msg.lower() else status.HTTP_401_UNAUTHORIZED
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
        data = resp.json() if resp.content else {}
        if resp.status_code >= 400:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token expired or invalid.",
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
        redirect_to = f"{self._settings.FRONTEND_URL.rstrip('/')}/reset-password"
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self._auth_url("recover"),
                headers=self._headers(),
                json={"email": email, "redirect_to": redirect_to},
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
        data = resp.json() if resp.content else {}
        if resp.status_code >= 400:
            raise HTTPException(
                status_code=resp.status_code,
                detail=data.get("msg") or data.get("error_description") or "Password reset failed.",
            )
        return data

    async def verify_otp_token_hash(self, token_hash: str, otp_type: str = "signup") -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self._auth_url("verify"),
                headers=self._headers(),
                json={"token_hash": token_hash, "type": otp_type},
            )
        data = resp.json() if resp.content else {}
        if resp.status_code >= 400:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=data.get("msg") or data.get("error_description") or "Email verification link is invalid or expired.",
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
