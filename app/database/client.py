from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.config import Settings, get_settings


class SupabaseRestClient:
    """Async PostgREST client targeting Supabase PostgreSQL with RLS-aware headers."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    @property
    def is_configured(self) -> bool:
        return bool(self._settings.SUPABASE_URL and self._settings.SUPABASE_ANON_KEY)

    def _rest_url(self, table: str) -> str:
        return f"{self._settings.SUPABASE_URL.rstrip('/')}/rest/v1/{table}"

    def _headers(self, user_jwt: str | None = None, service_role: bool = False, prefer: str = "return=representation") -> dict[str, str]:
        if not self.is_configured:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database connection is not configured.",
            )
        api_key = self._settings.SUPABASE_SERVICE_ROLE_KEY if service_role else self._settings.SUPABASE_ANON_KEY
        bearer = self._settings.SUPABASE_SERVICE_ROLE_KEY if service_role else (user_jwt or self._settings.SUPABASE_ANON_KEY)
        return {
            "apikey": api_key,
            "Authorization": f"Bearer {bearer}",
            "Content-Type": "application/json",
            "Prefer": prefer,
        }

    async def select(
        self,
        table: str,
        params: dict[str, str] | None = None,
        user_jwt: str | None = None,
        service_role: bool = False,
    ) -> list[dict[str, Any]]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                self._rest_url(table),
                params=params or {},
                headers=self._headers(user_jwt=user_jwt, service_role=service_role),
            )
        if resp.status_code >= 400:
            raise HTTPException(status_code=502, detail=f"Database query failed on {table}.")
        return resp.json() if resp.content else []

    async def insert(
        self,
        table: str,
        payload: dict[str, Any],
        user_jwt: str | None = None,
        service_role: bool = False,
    ) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self._rest_url(table),
                json=payload,
                headers=self._headers(user_jwt=user_jwt, service_role=service_role),
            )
        if resp.status_code >= 400:
            raise HTTPException(status_code=502, detail=f"Database insert failed on {table}.")
        rows = resp.json() if resp.content else []
        return rows[0] if isinstance(rows, list) and rows else payload

    async def update(
        self,
        table: str,
        match_params: dict[str, str],
        payload: dict[str, Any],
        user_jwt: str | None = None,
        service_role: bool = False,
    ) -> list[dict[str, Any]]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.patch(
                self._rest_url(table),
                params=match_params,
                json=payload,
                headers=self._headers(user_jwt=user_jwt, service_role=service_role),
            )
        if resp.status_code >= 400:
            raise HTTPException(status_code=502, detail=f"Database update failed on {table}.")
        return resp.json() if resp.content else []

    async def upsert(
        self,
        table: str,
        payload: dict[str, Any],
        on_conflict: str,
        service_role: bool = True,
    ) -> dict[str, Any]:
        headers = self._headers(service_role=service_role, prefer="resolution=merge-duplicates,return=representation")
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self._rest_url(table),
                params={"on_conflict": on_conflict},
                json=payload,
                headers=headers,
            )
        if resp.status_code >= 400:
            raise HTTPException(status_code=502, detail=f"Database upsert failed on {table}.")
        rows = resp.json() if resp.content else []
        return rows[0] if isinstance(rows, list) and rows else payload


db_client = SupabaseRestClient()
