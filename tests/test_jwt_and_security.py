import jwt
import pytest
from fastapi import HTTPException

from app.core.security import SupabaseJWTVerifier


def test_rejects_missing_or_blank_token():
    verifier = SupabaseJWTVerifier()
    with pytest.raises(HTTPException) as exc:
        verifier.verify_access_token("")
    assert exc.value.status_code == 401


def test_rejects_hs256_algorithm():
    verifier = SupabaseJWTVerifier()
    forged = jwt.encode({"sub": "user-1", "aud": "authenticated"}, "secret", algorithm="HS256")
    with pytest.raises(HTTPException) as exc:
        verifier.verify_access_token(forged)
    assert exc.value.status_code == 401
    assert "algorithm" in exc.value.detail.lower()
