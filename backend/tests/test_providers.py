"""Integration tests for provider endpoints."""

import pytest
from httpx import AsyncClient
from app.models.user import User
from app.models.provider import Provider


class TestProviderList:
    """Tests for listing providers."""

    @pytest.mark.asyncio
    async def test_list_providers_authenticated(self, client: AsyncClient, test_provider: Provider, auth_headers: dict):
        response = await client.get("/api/providers", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    @pytest.mark.asyncio
    async def test_list_providers_unauthenticated(self, client: AsyncClient):
        response = await client.get("/api/providers")
        
        assert response.status_code == 401 or response.status_code == 403


class TestProviderCreate:
    """Tests for creating providers."""

    @pytest.mark.asyncio
    async def test_create_provider_success(self, client: AsyncClient, test_user: User, auth_headers: dict):
        response = await client.post(
            "/api/providers",
            headers=auth_headers,
            json={
                "name": "create-test-provider",
                "display_name": "Create Test Provider",
                "provider_type": "openai",
                "api_base": "https://api.openai.com/v1",
                "api_key": "test-key-abc",
                "is_enabled": True,
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "create-test-provider"
        assert data["provider_type"] == "openai"

    @pytest.mark.asyncio
    async def test_create_provider_duplicate_name(self, client: AsyncClient, test_provider: Provider, auth_headers: dict):
        response = await client.post(
            "/api/providers",
            headers=auth_headers,
            json={
                "name": "test-provider",
                "display_name": "Duplicate",
                "provider_type": "openai",
            }
        )
        
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_create_provider_unauthenticated(self, client: AsyncClient):
        response = await client.post(
            "/api/providers",
            json={
                "name": "unauth-provider",
                "display_name": "Unauth",
                "provider_type": "openai",
            }
        )
        
        assert response.status_code == 401


class TestProviderGet:
    """Tests for getting a single provider."""

    @pytest.mark.asyncio
    async def test_get_provider_success(self, client: AsyncClient, test_provider: Provider, auth_headers: dict):
        response = await client.get(f"/api/providers/{test_provider.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_provider.id
        assert data["name"] == test_provider.name

    @pytest.mark.asyncio
    async def test_get_provider_not_found(self, client: AsyncClient, auth_headers: dict):
        response = await client.get("/api/providers/99999", headers=auth_headers)
        
        assert response.status_code == 404


class TestProviderUpdate:
    """Tests for updating providers."""

    @pytest.mark.asyncio
    async def test_update_provider_success(self, client: AsyncClient, test_provider: Provider, auth_headers: dict):
        response = await client.put(
            f"/api/providers/{test_provider.id}",
            headers=auth_headers,
            json={
                "display_name": "Updated Name",
                "is_enabled": False,
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["display_name"] == "Updated Name"
        assert data["is_enabled"] is False


class TestProviderDelete:
    """Tests for deleting providers."""

    @pytest.mark.asyncio
    async def test_delete_provider_success(self, client: AsyncClient, test_user: User, auth_headers: dict):
        create_response = await client.post(
            "/api/providers",
            headers=auth_headers,
            json={
                "name": "delete-test-provider",
                "display_name": "Delete Test",
                "provider_type": "openai",
            }
        )
        provider_id = create_response.json()["id"]
        
        response = await client.delete(f"/api/providers/{provider_id}", headers=auth_headers)
        
        assert response.status_code == 204
        
        get_response = await client.get(f"/api/providers/{provider_id}", headers=auth_headers)
        assert get_response.status_code == 404


class TestProviderIsolation:
    """Tests for provider data isolation between users."""

    @pytest.mark.asyncio
    async def test_user_cannot_see_other_user_provider(self, client: AsyncClient, second_provider: Provider, auth_headers: dict):
        response = await client.get(f"/api/providers/{second_provider.id}", headers=auth_headers)
        
        assert response.status_code == 404
