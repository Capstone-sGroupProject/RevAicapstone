import pytest
from pytest import fixture
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def pytest_configure(config):
    """Set up pytest configuration"""
    config.addinivalue_line("markers", "unit: marks test as a unit test")
    config.addinivalue_line("markers", "integration: marks test as an integration test")
    config.addinivalue_line("markers", "auth: tests related to authentication")
    config.addinivalue_line("markers", "api: tests related to API functionality")
    config.addinivalue_line("markers", "models: tests related to ML models")

# Define common fixtures that can be used across test files
@fixture(scope="session")
def base_url():
    """Return the base URL for API testing"""
    return "http://localhost:8000"

@fixture(scope="session")
def test_user_credentials():
    """Return credentials for test user"""
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123"
    }