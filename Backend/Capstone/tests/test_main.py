import pytest
from fastapi.testclient import TestClient
import sys
import os
import json
from unittest.mock import patch, MagicMock

# Add the parent directory to the path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app

client = TestClient(app)


@pytest.fixture
def mock_db_connection():
    """Mock MongoDB connection"""
    with patch("main.ping_mongo") as mock_ping:
        # Configure the mock to do nothing
        mock_ping.return_value = None
        yield mock_ping


@pytest.fixture
def mock_model_loader():
    """Mock ML model loader"""
    with patch("main.model_loader") as mock_loader:
        # Configure the mock
        mock_loader.load_models.return_value = True
        mock_loader.is_ready.return_value = True
        yield mock_loader


class TestMainApp:
    """Test the main application endpoints"""

    def test_root_endpoint(self):
        """Test the root endpoint"""
        response = client.get("/")
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert data["message"] == "Fake Review Detection API"
        assert data["version"] == "1.0.0"
        assert data["status"] == "running"
        assert "endpoints" in data
        assert "auth" in data["endpoints"]
        assert "url_analysis" in data["endpoints"]
        assert "text_analysis" in data["endpoints"]
    
    def test_health_check(self, mock_model_loader):
        """Test the health check endpoint"""
        response = client.get("/health")
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "healthy"
        assert data["services"]["database"] == "connected"
        assert data["services"]["ml_models"] == "loaded"
        assert data["services"]["api"] == "running"
    
    def test_api_status(self, mock_model_loader):
        """Test the API status endpoint"""
        response = client.get("/status")
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert data["api"]["name"] == "Fake Review Detection API"
        assert data["api"]["version"] == "1.0.0"
        assert data["api"]["status"] == "operational"
        
        assert "services" in data
        assert data["services"]["authentication"] == "active"
        assert data["services"]["fake_detection"] == "active"
        
        assert "models" in data
        assert data["models"]["ready"] is True
    
    @pytest.mark.asyncio
    async def test_startup_event(self, mock_db_connection, mock_model_loader):
        """Test the startup event handler"""
        from main import startup_event
        
        # Execute the startup event
        await startup_event()
        
        # Verify mocks were called
        mock_db_connection.assert_called_once()
        mock_model_loader.load_models.assert_called_once()
    
    def test_shutdown_event(self):
        """Test the shutdown event handler"""
        from main import shutdown_event
        
        # Nothing to assert here really, just make sure it doesn't raise exceptions
        shutdown_event()