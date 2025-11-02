import pytest
from fastapi.testclient import TestClient
from fastapi import HTTPException
import sys
import os
from unittest.mock import patch, MagicMock, Mock
from jose import jwt, JWTError
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import app first so we can properly apply patches
from main import app
from models.schemas import SignupUser, LoginUser
from utils.auth_utils import get_current_user
from database.user_db import create_user, get_user_by_username, get_user_by_email
from utils.auth_utils import hash_password, verify_password, create_access_token

# Test user data
TEST_USER = {
    "_id": "12345",
    "username": "testuser",
    "email": "test@example.com",
    "password": "hashed_password"
}

# Create a test token function for authenticated routes
def get_test_token():
    """Generate a valid JWT token for testing"""
    from config.settings import settings
    payload = {
        "sub": "testuser",
        "exp": datetime.utcnow() + timedelta(minutes=30)
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

# Create our override for the get_current_user dependency
async def override_get_current_user(token: str = None):
    """Mock token validation for testing"""
    # This mirrors the actual get_current_user function but uses the test token
    from config.settings import settings
    try:
        if token is None:
            return "testuser"  # Fallback for when no token is provided
        payload = jwt.decode(token.split(" ")[1] if " " in token else token,
                           settings.SECRET_KEY,
                           algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401)
        return username
    except JWTError:
        raise HTTPException(status_code=401)

# Set up dependency override for protected routes
app.dependency_overrides[get_current_user] = override_get_current_user

# Now create the test client after setting up dependency overrides
client = TestClient(app)

@pytest.fixture
def mock_db():
    """Set up mock database functions"""
    with patch("routes.auth.get_user_by_username") as mock_get_by_username, \
         patch("routes.auth.get_user_by_email") as mock_get_by_email, \
         patch("routes.auth.create_user") as mock_create_user:
        
        # Configure create_user
        mock_create_user.return_value = {
            "_id": "12345",
            "username": "newuser",
            "email": "newuser@example.com"
        }
        
        # Configure username lookup
        def get_by_username(username):
            if username == "testuser":
                return TEST_USER
            return None
        mock_get_by_username.side_effect = get_by_username
        
        # Configure email lookup
        def get_by_email(email):
            if email == "test@example.com":
                return TEST_USER
            return None
        mock_get_by_email.side_effect = get_by_email
        
        yield (mock_get_by_username, mock_get_by_email, mock_create_user)

@pytest.fixture
def mock_auth_utils():
    """Set up mock authentication utility functions"""
    with patch("routes.auth.hash_password") as mock_hash, \
         patch("routes.auth.verify_password") as mock_verify, \
         patch("routes.auth.create_access_token") as mock_token:
         
        # Configure the mocks
        mock_hash.return_value = "hashed_password"
        mock_verify.return_value = True
        mock_token.return_value = "test_token"
        
        yield (mock_hash, mock_verify, mock_token)


class TestAuth:
    """Test authentication routes"""
    
    def test_signup_success(self, mock_db, mock_auth_utils):
        """Test successful user signup"""
        # Configure mocks for this test
        mock_get_by_username, mock_get_by_email, _ = mock_db
        mock_get_by_username.return_value = None
        mock_get_by_email.return_value = None
        
        # Test the endpoint
        response = client.post(
            "/auth/signup",
            json={"username": "newuser", "email": "newuser@example.com", "password": "password123"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "User created successfully" in data["message"]
        assert data["data"]["username"] == "newuser"
        assert data["data"]["email"] == "newuser@example.com"
    
    def test_signup_username_exists(self, mock_db, mock_auth_utils):
        """Test signup with existing username"""
        # Configure mocks for this test
        mock_get_by_username, _, _ = mock_db
        mock_get_by_username.return_value = TEST_USER
        
        # Test the endpoint
        response = client.post(
            "/auth/signup",
            json={"username": "testuser", "email": "different@example.com", "password": "password123"}
        )
        assert response.status_code == 400
        assert "Username already exists" in response.json()["detail"]
    
    def test_signup_email_exists(self, mock_db, mock_auth_utils):
        """Test signup with existing email"""
        # Configure mocks for this test
        mock_get_by_username, mock_get_by_email, _ = mock_db
        mock_get_by_username.return_value = None
        mock_get_by_email.return_value = TEST_USER
        
        # Test the endpoint
        response = client.post(
            "/auth/signup",
            json={"username": "different", "email": "test@example.com", "password": "password123"}
        )
        assert response.status_code == 400
        assert "Email already exists" in response.json()["detail"]
    
    def test_login_success_username(self, mock_db, mock_auth_utils):
        """Test successful login with username"""
        # Configure mocks for this test
        mock_get_by_username, mock_get_by_email, _ = mock_db
        _, mock_verify, mock_token = mock_auth_utils
        
        mock_get_by_username.return_value = TEST_USER
        mock_get_by_email.return_value = None
        mock_verify.return_value = True
        mock_token.return_value = "test_token"
        
        # Test the endpoint
        response = client.post(
            "/auth/login",
            json={"identifier": "testuser", "password": "password123"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["access_token"] == "test_token"
        assert data["token_type"] == "bearer"
        assert data["user_info"]["username"] == "testuser"
        assert data["user_info"]["email"] == "test@example.com"
    
    def test_login_success_email(self, mock_db, mock_auth_utils):
        """Test successful login with email"""
        # Configure mocks for this test
        mock_get_by_username, mock_get_by_email, _ = mock_db
        _, mock_verify, mock_token = mock_auth_utils
        
        mock_get_by_username.return_value = None
        mock_get_by_email.return_value = TEST_USER
        mock_verify.return_value = True
        mock_token.return_value = "test_token"
        
        # Test the endpoint
        response = client.post(
            "/auth/login",
            json={"identifier": "test@example.com", "password": "password123"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["access_token"] == "test_token"
        assert data["token_type"] == "bearer"
        assert data["user_info"]["username"] == "testuser"
    
    def test_login_invalid_credentials(self, mock_db, mock_auth_utils):
        """Test login with invalid password"""
        # Configure mocks for this test
        mock_get_by_username, _, _ = mock_db
        _, mock_verify, _ = mock_auth_utils
        
        mock_get_by_username.return_value = TEST_USER
        mock_verify.return_value = False  # Password verification fails
        
        # Test the endpoint
        response = client.post(
            "/auth/login",
            json={"identifier": "testuser", "password": "wrongpassword"}
        )
        assert response.status_code == 401
        assert "Invalid credentials" in response.json()["detail"]
    
    def test_login_user_not_found(self, mock_db, mock_auth_utils):
        """Test login with non-existent user"""
        # Configure mocks for this test
        mock_get_by_username, mock_get_by_email, _ = mock_db
        
        mock_get_by_username.return_value = None
        mock_get_by_email.return_value = None
        
        response = client.post(
            "/auth/login",
            json={"identifier": "nonexistent", "password": "password123"}
        )
        assert response.status_code == 401
        assert "Invalid credentials" in response.json()["detail"]

    def test_current_user_info(self, mock_db):
        """Test getting current user info"""
        # Configure mock for username lookup
        mock_get_by_username, _, _ = mock_db
        mock_get_by_username.return_value = TEST_USER
        
        # Get a valid JWT token
        token = get_test_token()
        
        # Add authorization header with valid token
        headers = {"Authorization": f"Bearer {token}"}
        
        # Test the endpoint
        response = client.get("/auth/me", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["username"] == "testuser"
        assert data["data"]["email"] == "test@example.com"
            
    def test_secure_route(self):
        """Test protected route access"""
        # Get a valid JWT token
        token = get_test_token()
        
        # Add authorization header with valid token
        headers = {"Authorization": f"Bearer {token}"}
        
        # Test the endpoint
        response = client.get("/auth/secure", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "Welcome, testuser" in data["message"]