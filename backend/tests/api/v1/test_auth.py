"""
Basic tests for authentication endpoints.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient) -> None:
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_register_and_login(client: AsyncClient) -> None:
    # Register
    register_data = {
        "email": "test@teethcore.com",
        "password": "SecurePass123!",
        "first_name": "Test",
        "last_name": "User",
    }
    response = await client.post("/api/v1/auth/register", json=register_data)
    assert response.status_code == 201
    tokens = response.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert tokens["token_type"] == "bearer"

    # Login with same credentials
    login_data = {"email": "test@teethcore.com", "password": "SecurePass123!"}
    response = await client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 200
    tokens = response.json()
    assert "access_token" in tokens


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient) -> None:
    data = {
        "email": "dupe@teethcore.com",
        "password": "SecurePass123!",
        "first_name": "Dupe",
        "last_name": "User",
    }
    await client.post("/api/v1/auth/register", json=data)
    response = await client.post("/api/v1/auth/register", json=data)
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient) -> None:
    data = {
        "email": "wrong@teethcore.com",
        "password": "SecurePass123!",
        "first_name": "Wrong",
        "last_name": "User",
    }
    await client.post("/api/v1/auth/register", json=data)
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "wrong@teethcore.com", "password": "BadPassword"},
    )
    assert response.status_code == 401
