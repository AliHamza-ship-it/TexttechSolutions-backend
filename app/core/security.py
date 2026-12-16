import asyncio
import logging
import time
from dataclasses import dataclass
from typing import Any

import jwt
from fastapi import HTTPException, status
from jwt import PyJWKClient

from app.core.config import Settings, get_settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class AuthenticatedUser:
    """Verified identity derived strictly from a validated Supabase JWT."""

    user_id: str
    email: str
    email_verified: bool
    role: str
    claims: dict[str, Any]


class SupabaseJWTVerifier:
    """Verifies Supabase JWT access tokens against Supabase JWKS public keys."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._jwk_client: PyJWKClient | None = None
        self._jwk_url: str = ""
        self._client_created_at: float = 0.0

    def _get_jwk_client(self) -> PyJWKClient:
        jwks_url = self._settings.resolved_jwks_url
        if not jwks_url:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Authentication verification endpoint is not configured.",
            )
        now = time.time()
        if self._jwk_client is None or self._jwk_url != jwks_url or (now - self._client_created_at) > 6 * 3600:
            # the key set is kept for 6 hours (PyJWT's default is 5 minutes, which made a request re-download it every
            # few minutes); an unknown key id still triggers a refresh, so key rotation keeps working
            self._jwk_client = PyJWKClient(jwks_url, cache_keys=True, lifespan=6 * 3600, timeout=10)
            self._jwk_url = jwks_url
            self._client_created_at = now
        return self._jwk_client

    def verify_access_token(self, token: str, require_verified_email: bool = True) -> AuthenticatedUser:
        if not token or not token.strip():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication token is missing.",
            )

        try:
            header = jwt.get_unverified_header(token)
        except jwt.InvalidTokenError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token header.",
            ) from exc

        alg = header.get("alg", "")
        legacy_secret = self._settings.SUPABASE_JWT_SECRET
        if alg == "HS256" and legacy_secret:
            # Legacy Supabase projects sign with a shared secret. Only accepted when YOU configured that secret,
            # so a token can never pick its own key (no algorithm-confusion with the public JWKS keys).
            pass
        elif alg not in ("RS256", "ES256", "EdDSA"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unsupported JWT signing algorithm.",
            )

        try:
            if alg == "HS256":
                verify_key: Any = legacy_secret
            else:
                verify_key = self._get_jwk_client().get_signing_key_from_jwt(token).key
            decode_kwargs: dict[str, Any] = {
                "algorithms": [alg],
                "audience": self._settings.SUPABASE_JWT_AUDIENCE,
                "options": {
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_aud": True,
                    "require": ["sub", "exp", "iss"],
                },
            }
            issuer = self._settings.resolved_jwt_issuer
            if issuer:
                decode_kwargs["issuer"] = issuer

            claims = jwt.decode(token, verify_key, **decode_kwargs)
        except jwt.ExpiredSignatureError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session has expired. Please sign in again.",
            ) from exc
        except jwt.InvalidIssuerError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token issuer mismatch.",
            ) from exc
        except jwt.InvalidAudienceError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token audience mismatch.",
            ) from exc
        except jwt.PyJWKClientError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unable to verify token signing key.",
            ) from exc
        except jwt.InvalidTokenError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token.",
            ) from exc

        sub = str(claims.get("sub") or "").strip()
        if not sub:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token subject is missing.",
            )

        app_meta = claims.get("app_metadata") or {}
        user_meta = claims.get("user_metadata") or {}
        email = str(claims.get("email") or user_meta.get("email") or "").strip()
        email_verified = bool(
            user_meta.get("email_verified")
            or app_meta.get("email_verified")
            or claims.get("email_confirmed_at")
            or claims.get("amr")
        )
        # Supabase includes email_verified inside user_metadata for confirmed email logins,
        # or confirmed_at/email_confirmed_at in user records checked via Supabase.
        if require_verified_email and claims.get("is_anonymous", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Verified user account required.",
            )

        role = str(app_meta.get("role") or claims.get("role") or "authenticated")
        return AuthenticatedUser(
            user_id=sub,
            email=email,
            email_verified=email_verified,
            role=role,
            claims=claims,
        )

    def prewarm(self) -> None:
        """Download the signing keys once at start-up so the first admin login does not pay for it."""
        try:
            if self._settings.resolved_jwks_url:
                self._get_jwk_client().get_signing_keys()
        except Exception as exc:  # never block start-up on this
            logger.warning("JWKS prewarm skipped: %s", exc)

    async def verify(self, token: str, require_verified_email: bool = True) -> AuthenticatedUser:
        """Verify locally; if the key type can't be checked locally, ask Supabase Auth itself.

        Local check covers new projects (ES256/RS256 via JWKS) and legacy HS256 when SUPABASE_JWT_SECRET is set.
        For a legacy HS256 project without the secret configured (or when the JWKS can't be fetched), Supabase's
        GET /auth/v1/user is the authority: it only answers for a valid, unexpired, unrevoked token.
        """
        try:
            # PyJWKClient downloads the key set with a blocking call: run it in a worker thread so one slow download
            # can never freeze every other request
            return await asyncio.to_thread(self.verify_access_token, token, require_verified_email=require_verified_email)
        except HTTPException as exc:
            detail = str(exc.detail).lower()
            if "algorithm" not in detail and "signing key" not in detail:
                raise
        from app.services.supabase_service import supabase_auth_client  # local import: avoid a cycle

        user = await supabase_auth_client.get_user_by_token(token)
        sub = str(user.get("id") or "")
        if not sub:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session.")
        app_meta = user.get("app_metadata") or {}
        if require_verified_email and user.get("is_anonymous"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Verified user account required.")
        return AuthenticatedUser(
            user_id=sub,
            email=str(user.get("email") or ""),
            email_verified=bool(user.get("email_confirmed_at") or user.get("confirmed_at")),
            role=str(app_meta.get("role") or user.get("role") or "authenticated"),
            claims={"sub": sub, "email": user.get("email"), "app_metadata": app_meta, "verified_by": "supabase"},
        )


jwt_verifier = SupabaseJWTVerifier()
