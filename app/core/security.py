import time
from dataclasses import dataclass
from typing import Any

import jwt
from fastapi import HTTPException, status
from jwt import PyJWKClient

from app.core.config import Settings, get_settings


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
        if self._jwk_client is None or self._jwk_url != jwks_url or (now - self._client_created_at) > 3600:
            self._jwk_client = PyJWKClient(jwks_url, cache_keys=True)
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
        if alg not in ("RS256", "ES256", "EdDSA"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unsupported JWT signing algorithm.",
            )

        try:
            signing_key = self._get_jwk_client().get_signing_key_from_jwt(token)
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

            claims = jwt.decode(token, signing_key.key, **decode_kwargs)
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


jwt_verifier = SupabaseJWTVerifier()
