import pytest
from fastapi.testclient import TestClient
import sys
import os
from unittest.mock import patch, MagicMock

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from routes.analyze_text import analyze_text_reviews, quick_analysis
from models.schemas import TextAnalysisInput

client = TestClient(app)


@pytest.fixture
def mock_auth():
    """Mock the authentication middleware to bypass authentication"""
    with patch("routes.analyze_text.get_current_user") as mock_get_current_user:
        mock_get_current_user.return_value = "testuser"
        yield


@pytest.fixture
def mock_analyzer():
    """Mock the review analyzer to return controlled results"""
    with patch("routes.analyze_text.review_analyzer") as mock_review_analyzer:
        # Create mock analyze_reviews method
        mock_analyze_reviews = MagicMock()
        mock_analyze_reviews.return_value = {
            "total_reviews": 3,
            "fake_count": 1,
            "real_count": 2,
            "sentiment_distribution": {
                "positive": 2,
                "negative": 1,
                "neutral": 0
            },
            "category_distribution": {
                "quality": 1,
                "price": 1,
                "delivery": 1,
                "service": 0,
                "general": 0
            },
            "detailed_results": [
                {
                    "review_text": "Great product!",
                    "is_fake": "real",
                    "sentiment": "positive",
                    "sentiment_score": 0.9,
                    "category": "quality",
                    "confidence_score": 0.8
                },
                {
                    "review_text": "Too expensive!",
                    "is_fake": "real",
                    "sentiment": "negative",
                    "sentiment_score": 0.7,
                    "category": "price",
                    "confidence_score": 0.85
                },
                {
                    "review_text": "Amazing delivery!!!!",
                    "is_fake": "fake",
                    "sentiment": "positive",
                    "sentiment_score": 0.95,
                    "category": "delivery",
                    "confidence_score": 0.75
                }
            ],
            "overall_sentiment": "positive",
            "fake_percentage": 33.33
        }
        
        # Assign the mock method to the mock analyzer
        mock_review_analyzer.analyze_reviews = mock_analyze_reviews
        
        yield mock_review_analyzer


class TestAnalyzeTextRoutes:
    """Test the analyze_text route handlers"""
    
    def test_analyze_text_reviews_endpoint(self, mock_auth, mock_analyzer):
        """Test the analyze text endpoint with successful analysis"""
        response = client.post(
            "/text/analyze",
            json={"reviews": ["Great product!", "Too expensive!", "Amazing delivery!!!!"]}
        )
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert data["total_reviews"] == 3
        assert data["fake_count"] == 1
        assert data["real_count"] == 2
        assert data["fake_percentage"] == 33.33
        assert data["overall_sentiment"] == "positive"
        assert len(data["detailed_results"]) == 3
        
        # Verify review analyzer was called correctly
        mock_analyzer.analyze_reviews.assert_called_once()
    
    def test_analyze_text_reviews_empty(self, mock_auth):
        """Test the analyze text endpoint with empty reviews"""
        response = client.post(
            "/text/analyze",
            json={"reviews": []}
        )
        
        # Should return 400 Bad Request for empty reviews
        assert response.status_code == 400
        assert "No reviews provided" in response.json()["detail"]
    
    def test_analyze_text_reviews_whitespace_only(self, mock_auth):
        """Test the analyze text endpoint with whitespace-only reviews"""
        response = client.post(
            "/text/analyze",
            json={"reviews": ["   ", "\n\t"]}
        )
        
        # Should return 400 Bad Request for invalid reviews
        assert response.status_code == 400
        assert "No valid reviews found" in response.json()["detail"]
    
    def test_quick_analysis_endpoint(self, mock_auth, mock_analyzer):
        """Test the quick analysis endpoint"""
        response = client.post(
            "/text/quick-analysis",
            json={"reviews": ["Great product!", "Too expensive!", "Amazing delivery!!!!"]}
        )
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert "Quick analysis completed" in data["message"]
        assert "total_analyzed" in data["data"]
        assert "fake_percentage" in data["data"]
        assert "overall_sentiment" in data["data"]
        assert "sentiment_distribution" in data["data"]
        assert "category_distribution" in data["data"]
        
        # Verify review analyzer was called correctly
        mock_analyzer.analyze_reviews.assert_called_once()
    
    def test_health_endpoint(self):
        """Test the text analysis health endpoint"""
        response = client.get("/text/health")
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert "Text analysis service is running" in data["message"]
        assert data["data"]["analyzer_ready"] is True