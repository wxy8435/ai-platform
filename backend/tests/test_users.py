"""Integration tests for user management endpoints."""

import pytest
from httpx import AsyncClient
from app.models.user import User, UserRole


class TestUserList:
    """Tests for listing users (admin only)."""

    @pytest.mark.asyncio
    async def test_list_users_as_admin(self, client: AsyncClient, admin_user: User, admin_headers: dict):
        response = await client.get("/api/users", headers=admin_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    @pytest.mark.asyncio
    async def test_list_users_as_regular_user(self, client: AsyncClient, test_user: User, auth_headers: dict):
        response = await client.get("/api/users", headers=auth_headers)
        
        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_list_users_unauthenticated(self, client: AsyncClient):
        response = await client.get("/api/users")
        
        assert response.status_code == 401


class TestUserGetCurrent:
    """Tests for getting current user."""

    @pytest.mark.asyncio
    async def test_get_current_user(self, client: AsyncClient, test_user: User, auth_headers: dict):
        response = await client.get("/api/users/me", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"
        assert data["id"] == test_user.id


class TestUserGetById:
    """Tests for getting user by ID."""

    @pytest.mark.asyncio
    async def test_get_user_by_id_as_admin(self, client: AsyncClient, test_user: User, admin_headers: dict):
        response = await client.get(f"/api/users/{test_user.id}", headers=admin_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_user.id

    @pytest.mark.asyncio
    async def test_get_user_by_id_not_found(self, client: AsyncClient, admin_headers: dict):
        response = await client.get("/api/users/99999", headers=admin_headers)
        
        assert response.status_code == 404


class TestUserCreate:
    """Tests for creating users (admin only)."""

    @pytest.mark.asyncio
    async def test_create_user_as_admin(self, client: AsyncClient, admin_headers: dict):
        response = await client.post(
            "/api/users",
            headers=admin_headers,
            json={
                "username": "newadminuser",
                "phone": "13812345678",
                "email": "newadmin@example.com",
                "password": "password123",
                "role": "user",
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "newadminuser"
        assert data["role"] == "user"

    @pytest.mark.asyncio
    async def test_create_user_as_regular_user(self, client: AsyncClient, auth_headers: dict):
        response = await client.post(
            "/api/users",
            headers=auth_headers,
            json={
                "username": "newuser",
                "phone": "13812345679",
                "password": "password123",
            }
        )
        
        assert response.status_code == 403


class TestUserUpdate:
    """Tests for updating users."""

    @pytest.mark.asyncio
    async def test_update_user_as_admin(self, client: AsyncClient, test_user: User, admin_headers: dict):
        response = await client.put(
            f"/api/users/{test_user.id}",
            headers=admin_headers,
            json={
                "email": "updated@example.com",
                "is_active": False,
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "updated@example.com"

    @pytest.mark.asyncio
    async def test_update_own_profile(self, client: AsyncClient, test_user: User, auth_headers: dict):
        response = await client.put(
            f"/api/users/{test_user.id}",
            headers=auth_headers,
            json={
                "phone": "13900000000",
            }
        )
        
        assert response.status_code == 200


class TestUserDelete:
    """Tests for deleting users (admin only)."""

    @pytest.mark.asyncio
    async def test_delete_user_as_admin(self, client: AsyncClient, admin_user: User, admin_headers: dict):
        create_response = await client.post(
            "/api/users",
            headers=admin_headers,
            json={
                "username": "deleteableuser",
                "phone": "13812345670",
                "password": "password123",
            }
        )
        user_id = create_response.json()["id"]
        
        response = await client.delete(f"/api/users/{user_id}", headers=admin_headers)
        
        assert response.status_code == 204
