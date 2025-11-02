import pytest
from fastapi.testclient import TestClient
import sys
import os
from unittest.mock import patch, MagicMock

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from routes.analyze_url import fetch_reviews, complete_analysis

client = TestClient(app)


@pytest.fixture
def mock_auth():
    """Mock the authentication middleware to bypass authentication"""
    with patch("routes.analyze_url.get_current_user") as mock_get_current_user:
        mock_get_current_user.return_value = "testuser"
        yield


@pytest.fixture
def mock_extract_asin():
    """Mock the extract_asin_from_url function"""
    with patch("routes.analyze_url.extract_asin_from_url") as mock_extract:
        mock_extract.return_value = "B08N5WRWNW"  # Mock a valid ASIN
        yield mock_extract


@pytest.fixture
def mock_fetch_reviews():
    """Mock the fetch_reviews_from_amazon function"""
    with patch("routes.analyze_url.fetch_reviews_from_amazon") as mock_fetch:
        mock_fetch.return_value = [
            "This is a great product!",
            "I love it!",
            "Works as expected.",
            "Not worth the money."
        ]
        yield mock_fetch


@pytest.fixture
def mock_analyzer():
    """Mock the review analyzer"""
    with patch("routes.analyze_url.review_analyzer") as mock_review_analyzer:
        # Create mock analyze_reviews method
        mock_analyze_reviews = MagicMock()
        mock_analyze_reviews.return_value = {
            "total_reviews": 4,
            "fake_count": 1,
            "real_count": 3,
            "sentiment_distribution": {
                "positive": 2,
                "negative": 1,
                "neutral": 1
            },
            "category_distribution": {
                "quality": 2,
                "price": 1,
                "delivery": 0,
                "service": 0,
                "general": 1
            },
            "detailed_results": [],  # Simplified for test
            "overall_sentiment": "positive",
            "fake_percentage": 25.0
        }
        
        # Assign the mock method to the mock analyzer
        mock_review_analyzer.analyze_reviews = mock_analyze_reviews
        
        yield mock_review_analyzer


class TestAnalyzeUrlRoutes:
    """Test the analyze_url route handlers"""
    
    def test_fetch_reviews_from_url(self, mock_auth, mock_extract_asin, mock_fetch_reviews):
        """Test fetching reviews from URL"""
        response = client.post(
            "/analyze/fetch-reviews",
            json={"product_url": "https://www.amazon.com/dp/B08N5WRWNW"}
        )
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert data["total_reviews"] == 4
        assert len(data["reviews"]) == 4
        assert data["source"] == "url"
        
        # Verify mocks were called correctly
        mock_extract_asin.assert_called_once_with("https://www.amazon.com/dp/B08N5WRWNW")
        mock_fetch_reviews.assert_called_once_with("B08N5WRWNW")
    
    def test_fetch_reviews_manual(self, mock_auth):
        """Test fetching manual reviews"""
        response = client.post(
            "/analyze/fetch-reviews",
            json={"manual_reviews": ["Review 1", "Review 2", "Review 3"]}
        )
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert data["total_reviews"] == 3
        assert len(data["reviews"]) == 3
        assert data["source"] == "manual"
        assert "Review 1" in data["reviews"]
        assert "Review 2" in data["reviews"]
        assert "Review 3" in data["reviews"]
    
    def test_fetch_reviews_mixed(self, mock_auth, mock_extract_asin, mock_fetch_reviews):
        """Test fetching both URL and manual reviews"""
        response = client.post(
            "/analyze/fetch-reviews",
            json={
                "product_url": "https://www.amazon.com/dp/B08N5WRWNW",
                "manual_reviews": ["Manual review 1", "Manual review 2"]
            }
        )
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert data["total_reviews"] == 6  # 4 from URL + 2 manual
        assert len(data["reviews"]) == 6
        assert data["source"] == "mixed"
        
        # Check both URL and manual reviews are included
        assert "This is a great product!" in data["reviews"]  # From URL mock
        assert "Manual review 1" in data["reviews"]  # Manual review
    
    def test_fetch_reviews_no_input(self, mock_auth):
        """Test fetching reviews with no input"""
        response = client.post(
            "/analyze/fetch-reviews",
            json={}
        )
        
        # Should return 400 Bad Request
        assert response.status_code == 400
        assert "No valid reviews found or provided" in response.json()["detail"]
    
    def test_complete_analysis(self, mock_auth, mock_extract_asin, mock_fetch_reviews, mock_analyzer):
        """Test complete analysis endpoint with URL"""
        response = client.post(
            "/analyze/complete-analysis",
            json={"product_url": "https://www.amazon.com/dp/B08N5WRWNW"}
        )
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert data["total_reviews"] == 4
        assert data["fake_count"] == 1
        assert data["real_count"] == 3
        assert data["fake_percentage"] == 25.0
        assert data["overall_sentiment"] == "positive"
        
        # Verify mocks were called correctly
        mock_extract_asin.assert_called_once()
        mock_fetch_reviews.assert_called_once()
        mock_analyzer.analyze_reviews.assert_called_once()
    
    def test_complete_analysis_manual_reviews(self, mock_auth, mock_analyzer):
        """Test complete analysis with manual reviews"""
        response = client.post(
            "/analyze/complete-analysis",
            json={"manual_reviews": ["Review 1", "Review 2", "Review 3"]}
        )
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert data["total_reviews"] == 4  # From our mock response
        assert data["fake_count"] == 1
        assert data["fake_percentage"] == 25.0
        
        # Verify analyzer was called with correct reviews
        mock_analyzer.analyze_reviews.assert_called_once()
        args, _ = mock_analyzer.analyze_reviews.call_args
        assert len(args[0]) == 3
        assert "Review 1" in args[0]
        assert "Review 2" in args[0]
        assert "Review 3" in args[0]
    
    def test_complete_analysis_invalid_url(self, mock_auth, mock_extract_asin):
        """Test complete analysis with invalid URL"""
        # Make extract_asin raise ValueError
        mock_extract_asin.side_effect = ValueError("Invalid Amazon URL")
        
        response = client.post(
            "/analyze/complete-analysis",
            json={"product_url": "https://www.amazon.com/invalid-url"}
        )
        
        # Should return 400 Bad Request
        assert response.status_code == 400
        assert "Invalid Amazon URL" in response.json()["detail"]
    
    def test_test_api_connection(self, mock_auth):
        """Test the API connection test endpoint"""
        # The route imports test_api_connection from utils.api_connector at call time,
        # so patch the original function in its defining module.
        with patch("utils.api_connector.test_api_connection") as mock_test_api:
            mock_test_api.return_value = {
                "success": True,
                "status_code": 200,
                "response_preview": "JSON response...",
                "response_keys": ["ProductName", "Reviewers"],
                "reviewers_count": 10,
                "product_name": "Test Product"
            }
            
            # Ensure the auth dependency is overridden for this request
            import utils.auth_utils as auth_utils
            app.dependency_overrides[auth_utils.get_current_user] = lambda: "testuser"
            try:
                response = client.get("/analyze/test-api")
            finally:
                app.dependency_overrides.pop(auth_utils.get_current_user, None)
            
            # Assertions
            assert response.status_code == 200
            data = response.json()
            
            assert data["success"] is True
            assert "API connection test completed" in data["message"]
            assert data["data"]["success"] is True
            assert data["data"]["status_code"] == 200
            assert "reviewers_count" in data["data"]
            assert data["data"]["reviewers_count"] == 10