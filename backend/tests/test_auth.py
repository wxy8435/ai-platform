"""Integration tests for authentication endpoints."""

import pytest
from httpx import AsyncClient
from app.models.user import User


class TestRegister:
    """Tests for user registration endpoint."""

    @pytest.mark.asyncio
    async def test_register_success(self, client: AsyncClient):
        response = await client.post(
            "/api/auth/register",
            json={
                "username": "newuser",
                "phone": "13812345678",
                "email": "new@example.com",
                "password": "password123",
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "new@example.com"
        assert "id" in data

    @pytest.mark.asyncio
    async def test_register_duplicate_username(self, client: AsyncClient, test_user: User):
        response = await client.post(
            "/api/auth/register",
            json={
                "username": "testuser",
                "phone": "13812345679",
                "password": "password123",
            }
        )
        
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_register_duplicate_phone(self, client: AsyncClient, test_user: User):
        response = await client.post(
            "/api/auth/register",
            json={
                "username": "newuser2",
                "phone": "13800138000",
                "password": "password123",
            }
        )
        
        assert response.status_code == 400
        assert "Phone already exists" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, client: AsyncClient, test_user: User):
        response = await client.post(
            "/api/auth/register",
            json={
                "username": "newuser3",
                "phone": "13812345670",
                "email": "test@example.com",
                "password": "password123",
            }
        )
        
        assert response.status_code == 400
        assert "Email already exists" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_register_short_password(self, client: AsyncClient):
        response = await client.post(
            "/api/auth/register",
            json={
                "username": "newuser4",
                "phone": "13812345671",
                "password": "123",
            }
        )
        
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_register_short_username(self, client: AsyncClient):
        response = await client.post(
            "/api/auth/register",
            json={
                "username": "ab",
                "phone": "13812345672",
                "password": "password123",
            }
        )
        
        assert response.status_code == 422


class TestLogin:
    """Tests for user login endpoint."""

    @pytest.mark.asyncio
    async def test_login_success(self, client: AsyncClient, test_user: User):
        response = await client.post(
            "/api/auth/login",
            json={
                "username": "testuser",
                "password": "password123",
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_login_wrong_password(self, client: AsyncClient, test_user: User):
        response = await client.post(
            "/api/auth/login",
            json={
                "username": "testuser",
                "password": "wrongpassword",
            }
        )
        
        assert response.status_code == 401
        assert "Invalid credentials" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client: AsyncClient):
        response = await client.post(
            "/api/auth/login",
            json={
                "username": "nonexistent",
                "password": "password123",
            }
        )
        
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_login_inactive_user(self, test_db, test_user: User):
        from app.models.user import User
        from sqlalchemy import select
        result = await test_db.execute(select(User).where(User.id == test_user.id))
        user = result.scalar_one()
        user.is_active = False
        await test_db.commit()
        
        from httpx import AsyncClient, ASGITransport
        from app.main import app
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/auth/login",
                json={
                    "username": "testuser",
                    "password": "password123",
                }
            )
        
        assert response.status_code == 403
        assert "inactive" in response.json()["detail"]


class TestRefreshToken:
    """Tests for token refresh endpoint."""

    @pytest.mark.asyncio
    async def test_refresh_token_success(self, client: AsyncClient, test_user: User):
        login_response = await client.post(
            "/api/auth/login",
            json={
                "username": "testuser",
                "password": "password123",
            }
        )
        refresh_token = login_response.json()["refresh_token"]
        
        response = await client.post(
            f"/api/auth/refresh?refresh_token={refresh_token}"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    @pytest.mark.asyncio
    async def test_refresh_invalid_token(self, client: AsyncClient):
        response = await client.post(
            "/api/auth/refresh?refresh_token=invalid-token"
        )
        
        assert response.status_code == 401


class TestChangePassword:
    """Tests for password change endpoint."""

    @pytest.mark.asyncio
    async def test_change_password_success(self, client: AsyncClient, test_user: User, auth_headers: dict):
        response = await client.post(
            f"/api/auth/change-password?user_id={test_user.id}",
            headers=auth_headers,
            json={
                "old_password": "password123",
                "new_password": "newpassword456",
            }
        )
        
        assert response.status_code == 200
        
        login_response = await client.post(
            "/api/auth/login",
            json={
                "username": "testuser",
                "password": "newpassword456",
            }
        )
        assert login_response.status_code == 200

    @pytest.mark.asyncio
    async def test_change_password_wrong_old(self, client: AsyncClient, test_user: User, auth_headers: dict):
        response = await client.post(
            f"/api/auth/change-password?user_id={test_user.id}",
            headers=auth_headers,
            json={
                "old_password": "wrongoldpassword",
                "new_password": "newpassword456",
            }
        )
        
        assert response.status_code == 400
