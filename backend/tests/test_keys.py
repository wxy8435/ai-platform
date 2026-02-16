"""Integration tests for API key endpoints."""

import pytest
from httpx import AsyncClient
from app.models.api_key import APIKey
from app.models.user import User


class TestAPIKeyList:
    """Tests for listing API keys."""

    @pytest.mark.asyncio
    async def test_list_keys_as_user(self, client: AsyncClient, test_api_key: APIKey, auth_headers: dict):
        response = await client.get("/api/keys", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    @pytest.mark.asyncio
    async def test_list_keys_unauthenticated(self, client: AsyncClient):
        response = await client.get("/api/keys")
        
        assert response.status_code == 401


class TestAPIKeyCreate:
    """Tests for creating API keys."""

    @pytest.mark.asyncio
    async def test_create_key_success(self, client: AsyncClient, auth_headers: dict):
        response = await client.post(
            "/api/keys",
            headers=auth_headers,
            json={
                "name": "new-api-key",
                "monthly_limit": 100.0,
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "new-api-key"
        assert "key_hash" in data
        assert "key_prefix" in data
        assert data["key_prefix"].startswith("sk-")

    @pytest.mark.asyncio
    async def test_create_key_without_limit(self, client: AsyncClient, auth_headers: dict):
        response = await client.post(
            "/api/keys",
            headers=auth_headers,
            json={
                "name": "no-limit-key",
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["monthly_limit"] is None


class TestAPIKeyDelete:
    """Tests for deleting API keys."""

    @pytest.mark.asyncio
    async def test_delete_own_key(self, client: AsyncClient, test_user: User, auth_headers: dict):
        create_response = await client.post(
            "/api/keys",
            headers=auth_headers,
            json={"name": "delete-me"},
        )
        key_id = create_response.json()["id"]
        
        response = await client.delete(f"/api/keys/{key_id}", headers=auth_headers)
        
        assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_cannot_delete_other_user_key(self, client: AsyncClient, second_user: User, auth_headers: dict):
        from app.models.api_key import APIKey
        from sqlalchemy.ext.asyncio import AsyncSession
        from app.core.security import get_password_hash
        
        other_key = APIKey(
            key_hash="sk-other-hash",
            key_prefix="sk-other",
            user_id=second_user.id,
        )
        
        async def add_key():
            from app.database import async_session_maker
            async with async_session_maker() as session:
                session.add(other_key)
                await session.commit()
        
        await add_key()
        
        response = await client.delete(f"/api/keys/{other_key.id}", headers=auth_headers)
        
        assert response.status_code == 404


class TestAPIKeyIsolation:
    """Tests for API key data isolation."""

    @pytest.mark.asyncio
    async def test_user_only_sees_own_keys(self, client: AsyncClient, test_api_key: APIKey, second_user: User, auth_headers: dict):
        from app.models.api_key import APIKey
        from app.database import async_session_maker
        
        other_key = APIKey(
            key_hash="sk-second-hash",
            key_prefix="sk-second",
            user_id=second_user.id,
        )
        
        async def add_key():
            async with async_session_maker() as session:
                session.add(other_key)
                await session.commit()
        
        await add_key()
        
        response = await client.get("/api/keys", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        for key in data:
            assert key["user_id"] == test_api_key.user_id
