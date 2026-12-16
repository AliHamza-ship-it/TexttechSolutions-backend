import asyncio
import logging
from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.config import Settings, get_settings


logger = logging.getLogger("texttech.db")


def _fail(op: str, table: str, resp: httpx.Response) -> HTTPException:
    """Log the REAL Supabase/PostgREST error (code + message) and return a safe 502 for the browser."""
    try:
        body = resp.json()
    except ValueError:
        body = {"message": resp.text[:300]}
    code = body.get("code", "") if isinstance(body, dict) else ""
    msg = body.get("message", "") if isinstance(body, dict) else str(body)[:300]
    hint = body.get("hint", "") if isinstance(body, dict) else ""
    logger.error("Supabase %s on %s failed: HTTP %s code=%s message=%s hint=%s", op, table, resp.status_code, code, msg, hint)
    return HTTPException(status_code=502, detail=f"Database {op} failed on {table}.")


class SupabaseRestClient:
    """Async PostgREST client targeting Supabase PostgreSQL with RLS-aware headers."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._client: httpx.AsyncClient | None = None
        self._client_loop: asyncio.AbstractEventLoop | None = None

    def _http(self) -> httpx.AsyncClient:
        """One shared client with keep-alive connections.

        Before, every query opened a brand-new HTTPS connection to Supabase (DNS + TCP + TLS handshake each time), which is
        the biggest part of why the admin dashboard needed many seconds: it runs a dozen queries. A reused connection
        skips all of that.
        """
        loop = asyncio.get_running_loop()
        if self._client is None or self._client.is_closed or self._client_loop is not loop:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(15.0, connect=10.0),
                limits=httpx.Limits(max_connections=40, max_keepalive_connections=20, keepalive_expiry=30.0),
            )
            self._client_loop = loop
        return self._client

    async def aclose(self) -> None:
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()
        self._client = None

    async def _send(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        """Send one request on the shared client. A read (GET) is retried once if a idle kept-alive connection was already closed."""
        client = self._http()
        try:
            return await client.request(method, url, **kwargs)
        except (httpx.RemoteProtocolError, httpx.ReadError, httpx.ConnectError, httpx.WriteError):
            if method != "GET":
                raise
            return await self._http().request(method, url, **kwargs)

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
        if service_role and not api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="SUPABASE_SERVICE_ROLE_KEY is not set in .env.",
            )
        bearer = self._settings.SUPABASE_SERVICE_ROLE_KEY if service_role else (user_jwt or self._settings.SUPABASE_ANON_KEY)
        headers = {
            "apikey": api_key,
            "Content-Type": "application/json",
            "Prefer": prefer,
        }
        # Legacy keys are JWTs (eyJ...) and go in Authorization too. New "sb_secret_/sb_publishable_" keys are
        # NOT JWTs: sending them as a Bearer token is rejected, so only the apikey header is used for them.
        if bearer and not bearer.startswith("sb_"):
            headers["Authorization"] = f"Bearer {bearer}"
        return headers

    async def select(
        self,
        table: str,
        params: dict[str, str] | None = None,
        user_jwt: str | None = None,
        service_role: bool = False,
    ) -> list[dict[str, Any]]:
        resp = await self._send(
            "GET",
            self._rest_url(table),
            params=params or {},
            headers=self._headers(user_jwt=user_jwt, service_role=service_role),
        )
        if resp.status_code >= 400:
            raise _fail("query", table, resp)
        return resp.json() if resp.content else []

    async def count(
        self,
        table: str,
        params: dict[str, str] | None = None,
        user_jwt: str | None = None,
        service_role: bool = False,
    ) -> int:
        """Row count WITHOUT downloading the rows (PostgREST `Prefer: count=exact` + a one-row range)."""
        headers = self._headers(user_jwt=user_jwt, service_role=service_role, prefer="count=exact")
        headers["Range-Unit"] = "items"
        headers["Range"] = "0-0"
        resp = await self._send("GET", self._rest_url(table), params={"select": "id", **(params or {})}, headers=headers)
        if resp.status_code >= 400:
            raise _fail("count", table, resp)
        total = resp.headers.get("content-range", "").rpartition("/")[2]
        if total.isdigit():
            return int(total)
        raise HTTPException(status_code=502, detail=f"Database count failed on {table}.")

    async def insert(
        self,
        table: str,
        payload: dict[str, Any],
        user_jwt: str | None = None,
        service_role: bool = False,
    ) -> dict[str, Any]:
        resp = await self._send(
            "POST",
            self._rest_url(table),
            json=payload,
            headers=self._headers(user_jwt=user_jwt, service_role=service_role),
        )
        if resp.status_code >= 400:
            raise _fail("insert", table, resp)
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
        resp = await self._send(
            "PATCH",
            self._rest_url(table),
            params=match_params,
            json=payload,
            headers=self._headers(user_jwt=user_jwt, service_role=service_role),
        )
        if resp.status_code >= 400:
            raise _fail("update", table, resp)
        return resp.json() if resp.content else []

    async def upsert(
        self,
        table: str,
        payload: dict[str, Any],
        on_conflict: str,
        service_role: bool = True,
    ) -> dict[str, Any]:
        headers = self._headers(service_role=service_role, prefer="resolution=merge-duplicates,return=representation")
        resp = await self._send(
            "POST",
            self._rest_url(table),
            params={"on_conflict": on_conflict},
            json=payload,
            headers=headers,
        )
        if resp.status_code >= 400:
            raise _fail("upsert", table, resp)
        rows = resp.json() if resp.content else []
        return rows[0] if isinstance(rows, list) and rows else payload


db_client = SupabaseRestClient()
