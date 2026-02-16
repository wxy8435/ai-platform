"""Pytest configuration and shared fixtures for AI Platform tests."""

import pytest
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.database import Base, get_db
from app.models.user import User, UserRole
from app.models.provider import Provider
from app.models.api_key import APIKey
from app.core.security import get_password_hash


TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    echo=False,
)

TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    async with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function")
async def test_db() -> AsyncGenerator[AsyncSession, None]:
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestSessionLocal() as session:
        yield session
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client(test_db: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def test_user(test_db: AsyncSession) -> User:
    user = User(
        username="testuser",
        phone="13800138000",
        email="test@example.com",
        hashed_password=get_password_hash("password123"),
        role=UserRole.USER,
        is_active=True,
    )
    test_db.add(user)
    await test_db.commit()
    await test_db.refresh(user)
    return user


@pytest.fixture
async def admin_user(test_db: AsyncSession) -> User:
    user = User(
        username="admin",
        phone="13900139000",
        email="admin@example.com",
        hashed_password=get_password_hash("admin123"),
        role=UserRole.ADMIN,
        is_active=True,
    )
    test_db.add(user)
    await test_db.commit()
    await test_db.refresh(user)
    return user


@pytest.fixture
async def test_provider(test_db: AsyncSession, test_user: User) -> Provider:
    provider = Provider(
        name="test-provider",
        display_name="Test Provider",
        provider_type="openai",
        api_base="https://api.openai.com/v1",
        api_key="test-key-123",
        is_enabled=True,
        user_id=test_user.id,
    )
    test_db.add(provider)
    await test_db.commit()
    await test_db.refresh(provider)
    return provider


@pytest.fixture
async def test_api_key(test_db: AsyncSession, test_user: User) -> APIKey:
    api_key = APIKey(
        key_hash="sk-test-key-hash",
        key_prefix="sk-test",
        user_id=test_user.id,
        is_active=True,
    )
    test_db.add(api_key)
    await test_db.commit()
    await test_db.refresh(api_key)
    return api_key


@pytest.fixture
async def auth_headers(client: AsyncClient, test_user: User) -> dict:
    response = await client.post(
        "/api/auth/login",
        json={"username": "testuser", "password": "password123"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def admin_headers(client: AsyncClient, admin_user: User) -> dict:
    response = await client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin123"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def second_user(test_db: AsyncSession) -> User:
    user = User(
        username="seconduser",
        phone="13700137000",
        email="second@example.com",
        hashed_password=get_password_hash("password456"),
        role=UserRole.USER,
        is_active=True,
    )
    test_db.add(user)
    await test_db.commit()
    await test_db.refresh(user)
    return user


@pytest.fixture
async def second_provider(test_db: AsyncSession, second_user: User) -> Provider:
    provider = Provider(
        name="second-provider",
        display_name="Second Provider",
        provider_type="ollama",
        api_base="http://localhost:11434",
        api_key="",
        is_enabled=True,
        user_id=second_user.id,
    )
    test_db.add(provider)
    await test_db.commit()
    await test_db.refresh(provider)
    return provider
