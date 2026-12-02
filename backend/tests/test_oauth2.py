"""Targeted tests for OIDC PKCE Authentication (oauth2 module)."""

from __future__ import annotations

import jwt
import pytest

from fastapi import HTTPException

from backend.app.oauth2 import (
    TokenData,
    verify_token,
    get_current_user,
    get_current_viewer,
    get_current_operator,
    get_current_admin,
)


# ---- Token verification ----

def test_verify_token_valid_jwt():
    """verify_token should successfully decode a valid JWT with required claims."""
    settings = type("S", (), {
        "keycloak_client_id": "atlas-observatory",
        "keycloak_issuer": "https://keycloak.example.com/realms/atlas",
    })()

    # Build a minimal valid JWT payload
    payload = {
        "sub": "user-123",
        "aud": "atlas-observatory",
        "iss": "https://keycloak.example.com/realms/atlas",
        "exp": 9999999999,
        "realm_access": {"roles": ["viewer", "operator"]},
    }

    # Encode without a secret (options verify_exp/iss/aud will still work
    # with the jwt.decode options; we use PyJWT's encode/decode cycle)
    token = jwt.encode(payload, "secret-key", algorithm="HS256")

    user = verify_token(token)  # type: ignore[arg-type]  # noqa: F821
    assert isinstance(user, TokenData)
    assert user.sub == "user-123"
    assert "viewer" in user.roles
    assert "operator" in user.roles


def test_verify_token_expired_jwt():
    """verify_token should raise 401 for an expired JWT."""
    # Use the same issuer/audience as the default settings so verify_iss
    # doesn't reject it before we check exp
    with pytest.raises(HTTPException) as exc:
        jwt_token = jwt.encode(
            {"sub": "user", "exp": 1, "aud": "atlas-observatory", "iss": "https://keycloak.example.com/realms/atlas"},
            "secret-key",
            algorithm="HS256",
        )
        verify_token(jwt_token)  # type: ignore[arg-type]  # noqa: F821

    assert exc.value.status_code == 401
    assert "expired" in exc.value.detail.lower()


def test_verify_token_invalid_jwt():
    """verify_token should raise 401 for an malformed JWT."""
    with pytest.raises(HTTPException) as exc:
        verify_token("not-a-jwt")  # type: ignore[arg-type]  # noqa: F821

    assert exc.value.status_code == 401


# ---- Role dependencies ----

def test_get_current_user_no_restriction():
    """get_current_user should accept any valid token regardless of roles."""
    payload = {
        "sub": "user-1",
        "aud": "atlas",
        "iss": "https://keycloak.example.com/realms/atlas",
        "exp": 9999999999,
        "realm_access": {"roles": ["admin"]},
    }
    token = jwt.encode(payload, "secret-key", algorithm="HS256")
    user = get_current_user(token)  # type: ignore[arg-type]  # noqa: F821
    assert user.sub == "user-1"
    assert "admin" in user.roles


def test_get_current_viewer_require_viewer():
    """get_current_viewer should reject tokens without 'viewer' role."""
    payload = {
        "sub": "user-2",
        "aud": "atlas",
        "iss": "https://keycloak.example.com/realms/atlas",
        "exp": 9999999999,
        "realm_access": {"roles": ["admin"]},
    }
    token = jwt.encode(payload, "secret-key", algorithm="HS256")

    with pytest.raises(HTTPException) as exc:
        get_current_viewer(token)  # type: ignore[arg-type]  # noqa: F821

    assert exc.value.status_code == 403
    assert "viewer" in exc.value.detail


def test_get_current_viewer_accepts_viewer():
    """get_current_viewer should accept tokens with 'viewer' role."""
    payload = {
        "sub": "user-3",
        "aud": "atlas",
        "iss": "https://keycloak.example.com/realms/atlas",
        "exp": 9999999999,
        "realm_access": {"roles": ["viewer"]},
    }
    token = jwt.encode(payload, "secret-key", algorithm="HS256")
    user = get_current_viewer(token)  # type: ignore[arg-type]  # noqa: F821
    assert user.sub == "user-3"
    assert "viewer" in user.roles


def test_get_current_operator_require_operator():
    """get_current_operator should reject tokens without 'operator' role."""
    payload = {
        "sub": "user-4",
        "aud": "atlas",
        "iss": "https://keycloak.example.com/realms/atlas",
        "exp": 9999999999,
        "realm_access": {"roles": ["viewer"]},
    }
    token = jwt.encode(payload, "secret-key", algorithm="HS256")

    with pytest.raises(HTTPException) as exc:
        get_current_operator(token)  # type: ignore[arg-type]  # noqa: F821

    assert exc.value.status_code == 403
    assert "operator" in exc.value.detail


def test_get_current_operator_accepts_operator():
    """get_current_operator should accept tokens with 'operator' role."""
    payload = {
        "sub": "user-5",
        "aud": "atlas",
        "iss": "https://keycloak.example.com/realms/atlas",
        "exp": 9999999999,
        "realm_access": {"roles": ["operator"]},
    }
    token = jwt.encode(payload, "secret-key", algorithm="HS256")
    user = get_current_operator(token)  # type: ignore[arg-type]  # noqa: F821
    assert user.sub == "user-5"
    assert "operator" in user.roles


def test_get_current_admin_require_admin():
    """get_current_admin should reject tokens without 'admin' role."""
    payload = {
        "sub": "user-6",
        "aud": "atlas",
        "iss": "https://keycloak.example.com/realms/atlas",
        "exp": 9999999999,
        "realm_access": {"roles": ["operator"]},
    }
    token = jwt.encode(payload, "secret-key", algorithm="HS256")

    with pytest.raises(HTTPException) as exc:
        get_current_admin(token)  # type: ignore[arg-type]  # noqa: F821

    assert exc.value.status_code == 403
    assert "admin" in exc.value.detail


def test_get_current_admin_accepts_admin():
    """get_current_admin should accept tokens with 'admin' role."""
    payload = {
        "sub": "user-7",
        "aud": "atlas",
        "iss": "https://keycloak.example.com/realms/atlas",
        "exp": 9999999999,
        "realm_access": {"roles": ["admin"]},
    }
    token = jwt.encode(payload, "secret-key", algorithm="HS256")
    user = get_current_admin(token)  # type: ignore[arg-type]  # noqa: F821
    assert user.sub == "user-7"
    assert "admin" in user.roles
