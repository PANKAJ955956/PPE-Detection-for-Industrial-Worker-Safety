import pytest
from jose import jwt
from datetime import timedelta

from backend.app.core import security
from backend.app.config.config import settings

def test_password_hashing():
    """
    Verifies password salt hashing and signature validations.
    """
    password = "SuperSecurePassword123"
    hashed = security.get_password_hash(password)
    
    assert hashed != password
    assert security.verify_password(password, hashed) is True
    assert security.verify_password("wrongpassword", hashed) is False

def test_access_token_generation():
    """
    Verifies JWT token encoding and payload decoding checks.
    """
    username = "safety_supervisor_01"
    token = security.create_access_token(subject=username)
    
    payload = security.decode_token(token)
    assert payload is not None
    assert payload.get("sub") == username
    assert "exp" in payload

def test_refresh_token_generation():
    """
    Verifies JWT refresh session token generations.
    """
    username = "safety_manager_99"
    token = security.create_refresh_token(subject=username)
    
    payload = security.decode_token(token)
    assert payload is not None
    assert payload.get("sub") == username
    assert "exp" in payload
