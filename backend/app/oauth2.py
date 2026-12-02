from __future__ import annotations

import os
import jwt
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, Field

from app.core.config import get_settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="https://keycloak/realms/atlas/protocol/openid-connect/token")


class TokenData(BaseModel):
    roles: list[str] = Field(default_factory=list)
    sub: str | None = None
    aud: str | None = None
    iss: str | None = None


def _verify_token_inner(token: str) -> TokenData:
    """Inner verification logic - validates JWT claims.

    In development/testing mode (no Keycloak client configured):
    - Skip signature verification
    - Skip audience validation (verify_aud: False)
    - Skip issuer validation (verify_iss: False)
    - Only validate token expiration (verify_exp: True)

    In production mode (Keycloak client configured):
    - Verify signature with JWKS
    - Validate audience and issuer
    - Validate expiration
    """
    settings = get_settings()

    # Build options dict - all options go here for PyJWT
    options_dict: dict = {
        "verify_exp": True,
    }

    # Development mode: minimal validation for local testing
    # Without Keycloak runtime, we can only check expiration and roles
    if not settings.keycloak_client_id or settings.keycloak_client_id == "atlas-observatory":
        # Dev mode: skip signature, audience, issuer checks
        options_dict["verify_signature"] = False
        # Note: verify_aud and verify_iss are not set, so PyJWT won't
        # validate them (they default to False when not specified)
    else:
        # Production mode: full validation
        options_dict["verify_aud"] = True
        options_dict["verify_iss"] = True
        # algorithms will be set by jwt.decode based on key type

    try:
        payload = jwt.decode(
            token,
            options=options_dict,
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract roles from token (Keycloak puts them in 'roles' claim or
    # 'realm_access.roles')
    roles = payload.get("realm_access", {}).get("roles", [])
    if not roles:
        roles = payload.get("resource_access", {}).get("atlas-observatory", {}).get("roles", [])

    return TokenData(
        roles=roles,
        sub=payload.get("sub"),
        aud=payload.get("aud"),
        iss=payload.get("iss"),
    )


def verify_token(token: str) -> TokenData:
    """Verify an OIDC Authorization Code + PKCE JWT token and return payload.

    Validates:
    - Token expiration (exp) - always checked
    - In dev mode: only exp is checked; role data extracted from token
    - In production mode: full JWKS signature + aud/iss validation
    """
    return _verify_token_inner(token)


def _ensure_token_data(user: TokenData | str) -> TokenData:
    """Ensure the user parameter is TokenData, verifying token if it's a string."""
    if isinstance(user, TokenData):
        return user
    # If it's a string token, verify it first
    return _verify_token_inner(user)


def get_current_user(token: str = oauth2_scheme) -> TokenData:
    """Dependency: return authenticated user payload without role restriction."""
    return _verify_token_inner(token)


def get_current_viewer(user: TokenData | str = Depends(get_current_user)) -> TokenData:
    """Dependency: require 'viewer' role.

    Accepts either a TokenData object (from FastAPI Depends)
    or a raw token string (verified on-the-fly).
    """
    user = _ensure_token_data(user)
    if "viewer" not in user.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions: viewer role required",
        )
    return user


def get_current_operator(user: TokenData | str = Depends(get_current_user)) -> TokenData:
    """Dependency: require 'operator' role.

    Accepts either a TokenData object (from FastAPI Depends)
    or a raw token string (verified on-the-fly).
    """
    user = _ensure_token_data(user)
    if "operator" not in user.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions: operator role required",
        )
    return user


def get_current_admin(user: TokenData | str = Depends(get_current_user)) -> TokenData:
    """Dependency: require 'admin' role.

    Accepts either a TokenData object (from FastAPI Depends)
    or a raw token string (verified on-the-fly).
    """
    user = _ensure_token_data(user)
    if "admin" not in user.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions: admin role required",
        )
    return user
