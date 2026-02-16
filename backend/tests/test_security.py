"""Unit tests for security functions."""

import pytest
from datetime import datetime, timedelta
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.config import get_settings


class TestPasswordHashing:
    """Tests for password hashing functions."""

    def test_hash_password(self):
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert hashed is not None
        assert hashed != password
        assert len(hashed) > 0

    def test_verify_correct_password(self):
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True

    def test_verify_wrong_password(self):
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False

    def test_different_hashes_same_password(self):
        password = "testpassword123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        assert hash1 != hash2
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


class TestTokenCreation:
    """Tests for JWT token creation."""

    def test_create_access_token(self):
        data = {"sub": "1", "username": "testuser"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0

    def test_create_access_token_with_expiry(self):
        data = {"sub": "1", "username": "testuser"}
        expires = timedelta(minutes=30)
        token = create_access_token(data, expires_delta=expires)
        
        assert token is not None

    def test_create_refresh_token(self):
        data = {"sub": "1"}
        token = create_refresh_token(data)
        
        assert token is not None
        assert isinstance(token, str)

    def test_access_token_contains_type(self):
        data = {"sub": "1", "username": "testuser"}
        token = create_access_token(data)
        payload = decode_token(token)
        
        assert payload is not None
        assert payload.get("type") == "access"

    def test_refresh_token_contains_type(self):
        data = {"sub": "1"}
        token = create_refresh_token(data)
        payload = decode_token(token)
        
        assert payload is not None
        assert payload.get("type") == "refresh"


class TestTokenDecode:
    """Tests for token decoding."""

    def test_decode_valid_token(self):
        data = {"sub": "1", "username": "testuser"}
        token = create_access_token(data)
        payload = decode_token(token)
        
        assert payload is not None
        assert payload.get("sub") == "1"
        assert payload.get("username") == "testuser"

    def test_decode_invalid_token(self):
        payload = decode_token("invalid-token-string")
        
        assert payload is None

    def test_decode_tampered_token(self):
        data = {"sub": "1", "username": "testuser"}
        token = create_access_token(data)
        tampered = token[:-5] + "xxxxx"
        payload = decode_token(tampered)
        
        assert payload is None
