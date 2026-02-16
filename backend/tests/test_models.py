"""Unit tests for SQLAlchemy models."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User, UserRole
from app.models.provider import Provider
from app.models.llm_model import LLMModel
from app.models.api_key import APIKey
from app.models.usage_log import UsageLog
from app.core.security import get_password_hash


class TestUserModel:
    """Tests for User model."""

    @pytest.mark.asyncio
    async def test_create_user(self, test_db: AsyncSession):
        user = User(
            username="newuser",
            phone="13800000000",
            email="new@example.com",
            hashed_password=get_password_hash("password"),
            role=UserRole.USER,
            is_active=True,
        )
        test_db.add(user)
        await test_db.commit()
        await test_db.refresh(user)
        
        assert user.id is not None
        assert user.username == "newuser"
        assert user.role == UserRole.USER
        assert user.is_active is True

    @pytest.mark.asyncio
    async def test_user_default_role(self, test_db: AsyncSession):
        user = User(
            username="defaultrole",
            phone="13800000001",
            hashed_password=get_password_hash("password"),
        )
        test_db.add(user)
        await test_db.commit()
        
        assert user.role == UserRole.USER

    @pytest.mark.asyncio
    async def test_user_relationships(self, test_db: AsyncSession, test_user: User):
        from sqlalchemy import select
        result = await test_db.execute(select(User).where(User.id == test_user.id))
        user = result.scalar_one()
        
        assert hasattr(user, 'api_keys')
        assert hasattr(user, 'usage_logs')


class TestProviderModel:
    """Tests for Provider model."""

    @pytest.mark.asyncio
    async def test_create_provider(self, test_db: AsyncSession, test_user: User):
        provider = Provider(
            name="new-provider",
            display_name="New Provider",
            provider_type="openai",
            api_base="https://api.openai.com/v1",
            api_key="test-key",
            user_id=test_user.id,
        )
        test_db.add(provider)
        await test_db.commit()
        await test_db.refresh(provider)
        
        assert provider.id is not None
        assert provider.name == "new-provider"
        assert provider.is_enabled is True

    @pytest.mark.asyncio
    async def test_provider_default_enabled(self, test_db: AsyncSession, test_user: User):
        provider = Provider(
            name="default-enabled",
            display_name="Default Enabled",
            provider_type="ollama",
            user_id=test_user.id,
        )
        test_db.add(provider)
        await test_db.commit()
        
        assert provider.is_enabled is True


class TestLLMModel:
    """Tests for LLMModel model."""

    @pytest.mark.asyncio
    async def test_create_llm_model(self, test_db: AsyncSession, test_provider: Provider):
        model = LLMModel(
            provider_id=test_provider.id,
            model_id="gpt-4",
            model_name="GPT-4",
            input_price=0.03,
            output_price=0.06,
            context_window=8192,
            is_enabled=True,
        )
        test_db.add(model)
        await test_db.commit()
        await test_db.refresh(model)
        
        assert model.id is not None
        assert model.model_id == "gpt-4"
        assert model.input_price == 0.03

    @pytest.mark.asyncio
    async def test_model_default_enabled(self, test_db: AsyncSession, test_provider: Provider):
        model = LLMModel(
            provider_id=test_provider.id,
            model_id="gpt-3.5",
            model_name="GPT-3.5",
        )
        test_db.add(model)
        await test_db.commit()
        
        assert model.is_enabled is True


class TestAPIKeyModel:
    """Tests for APIKey model."""

    @pytest.mark.asyncio
    async def test_create_api_key(self, test_db: AsyncSession, test_user: User):
        api_key = APIKey(
            key_hash="sk-hash123",
            key_prefix="sk-test",
            user_id=test_user.id,
            is_active=True,
        )
        test_db.add(api_key)
        await test_db.commit()
        await test_db.refresh(api_key)
        
        assert api_key.id is not None
        assert api_key.key_prefix == "sk-test"
        assert api_key.is_active is True

    @pytest.mark.asyncio
    async def test_api_key_default_active(self, test_db: AsyncSession, test_user: User):
        api_key = APIKey(
            key_hash="sk-hash456",
            key_prefix="sk-default",
            user_id=test_user.id,
        )
        test_db.add(api_key)
        await test_db.commit()
        
        assert api_key.is_active is True


class TestUsageLogModel:
    """Tests for UsageLog model."""

    @pytest.mark.asyncio
    async def test_create_usage_log(self, test_db: AsyncSession, test_user: User, test_provider: Provider, test_api_key: APIKey):
        usage_log = UsageLog(
            user_id=test_user.id,
            api_key_id=test_api_key.id,
            provider_id=test_provider.id,
            model_id="gpt-4",
            prompt_tokens=100,
            completion_tokens=50,
            total_tokens=150,
            cost=0.002,
            latency_ms=1000,
        )
        test_db.add(usage_log)
        await test_db.commit()
        await test_db.refresh(usage_log)
        
        assert usage_log.id is not None
        assert usage_log.prompt_tokens == 100
        assert usage_log.completion_tokens == 50
        assert usage_log.cost == 0.002
