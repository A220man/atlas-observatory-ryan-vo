"""Integration tests for OIDC PKCE Authentication role enforcement on API endpoints."""

from fastapi.testclient import TestClient
from app.main import create_app
import jwt


def make_token(roles):
    """Create a JWT token with the given roles for testing."""
    payload = {
        "sub": "user-123",
        "aud": "atlas-observatory",
        "iss": "https://keycloak.example.com/realms/atlas",
        "exp": 9999999999,
        "realm_access": {"roles": roles},
    }
    return jwt.encode(payload, "secret-key", algorithm="HS256")


def test_operator_token_grants_compare_endpoint():
    """Operator role should grant access to the compare endpoint."""
    app = create_app()
    client = TestClient(app)

    token = make_token(["operator"])
    resp = client.post(
        "/api/v1/quantized-memory-benchmark/compare?token=" + token,
        json={"vector": [1.0, 2.0], "methods": ["float32"]},
    )
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.json()}"


def test_viewer_token_grants_comparison_summary():
    """Viewer role should grant access to the comparison summary endpoint."""
    app = create_app()
    client = TestClient(app)

    token = make_token(["viewer"])
    resp = client.get(
        "/api/v1/quantized-memory-benchmark/comparison?token=" + token,
    )
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.json()}"


def test_admin_token_grants_method_info():
    """Admin role should grant access to the method info endpoint."""
    app = create_app()
    client = TestClient(app)

    token = make_token(["admin"])
    resp = client.get(
        "/api/v1/quantized-memory-benchmark/method-info?token=" + token,
    )
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.json()}"


def test_viewer_token_denied_on_compare():
    """Viewer role should be denied on the compare endpoint (requires operator)."""
    app = create_app()
    client = TestClient(app)

    token = make_token(["viewer"])  # no operator role
    resp = client.post(
        "/api/v1/quantized-memory-benchmark/compare?token=" + token,
        json={"vector": [1.0, 2.0], "methods": ["float32"]},
    )
    assert resp.status_code == 403, f"Expected 403, got {resp.status_code}: {resp.json()}"
    assert "operator" in resp.json()["detail"].lower()


def test_operator_token_denied_on_comparison_summary():
    """Operator role should be denied on the comparison summary endpoint (requires viewer)."""
    app = create_app()
    client = TestClient(app)

    token = make_token(["operator"])  # no viewer role
    resp = client.get(
        "/api/v1/quantized-memory-benchmark/comparison?token=" + token,
    )
    assert resp.status_code == 403, f"Expected 403, got {resp.status_code}: {resp.json()}"
    assert "viewer" in resp.json()["detail"].lower()


def test_operator_token_denied_on_method_info():
    """Operator role should be denied on the method info endpoint (requires admin)."""
    app = create_app()
    client = TestClient(app)

    token = make_token(["operator"])  # no admin role
    resp = client.get(
        "/api/v1/quantized-memory-benchmark/method-info?token=" + token,
    )
    assert resp.status_code == 403, f"Expected 403, got {resp.status_code}: {resp.json()}"
    assert "admin" in resp.json()["detail"].lower()


def test_token_with_multiple_roles():
    """Token with multiple roles should still be validated correctly for the most restrictive requirement."""
    app = create_app()
    client = TestClient(app)

    # Token with both viewer and operator roles
    token = make_token(["viewer", "operator"])
    resp = client.post(
        "/api/v1/quantized-memory-benchmark/compare?token=" + token,
        json={"vector": [1.0, 2.0], "methods": ["float32"]},
    )
    assert resp.status_code == 200, f"Expected 200 with viewer+operator, got {resp.status_code}: {resp.json()}"
