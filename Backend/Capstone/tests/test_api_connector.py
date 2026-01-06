import pytest
from fastapi.testclient import TestClient
import sys
import os
from unittest.mock import patch, MagicMock

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from utils.api_connector import extract_asin_from_url, fetch_reviews_from_amazon, test_api_connection

client = TestClient(app)

@pytest.fixture
def mock_auth():
    """Mock the authentication middleware to bypass authentication"""
    with patch("routes.analyze_url.get_current_user") as mock_get_current_user:
        mock_get_current_user.return_value = "testuser"
        yield


class TestApiConnector:
    """Test the API connector functionality"""

    def test_extract_asin_from_url(self):
        """Test ASIN extraction from different URL formats"""
        # Test standard format
        url1 = "https://www.amazon.com/dp/B08N5WRWNW"
        assert extract_asin_from_url(url1) == "B08N5WRWNW"
        
        # Test alternative format
        url2 = "https://www.amazon.com/Product-Name/dp/B07FZ8S74R/ref=sr_1_1"
        assert extract_asin_from_url(url2) == "B07FZ8S74R"
        
        # Test with gp/product format
        url3 = "https://www.amazon.com/gp/product/B084DDDNRP"
        assert extract_asin_from_url(url3) == "B084DDDNRP"
        
        # Test with asin parameter
        url4 = "https://www.amazon.com/something?asin=B08F7PTF53"
        assert extract_asin_from_url(url4) == "B08F7PTF53"
        
        # Test with invalid URL
        with pytest.raises(ValueError) as exc_info:
            extract_asin_from_url("https://www.amazon.com/invalid-url")
        assert "Invalid Amazon URL" in str(exc_info.value)

    @patch("utils.api_connector.requests.get")
    def test_fetch_reviews_from_amazon_success(self, mock_get):
        """Test fetching reviews from Amazon API - success case"""
        # Mock the API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "ProductName": "Test Product",
            "ProductRating": "4.5",
            "Reviewers": [
                {"ReviewTitle": "Great", "ReviewContent": "This is a great product!", "Review": "Great product"},
                {"ReviewTitle": "Good", "ReviewContent": "Works as expected", "Review": "Good product"},
                {"ReviewTitle": "Okay", "ReviewContent": "Could be better", "Review": "Okay product"}
            ]
        }
        mock_get.return_value = mock_response
        
        # Test with a sample ASIN
        asin = "B08N5WRWNW"
        reviews = fetch_reviews_from_amazon(asin, max_pages=1)
        
        # Assertions
        assert len(reviews) == 3
        assert "Great product" in reviews
        assert "Good product" in reviews
        assert "Okay product" in reviews
        
        # Verify the API was called with correct parameters
        mock_get.assert_called_once()
        args, kwargs = mock_get.call_args
        assert kwargs["params"]["asin"] == asin
        assert kwargs["params"]["domain"] == "amazon.com"
        assert kwargs["params"]["pageNum"] == "1"

    @patch("utils.api_connector.requests.get")
    def test_fetch_reviews_from_amazon_error(self, mock_get):
        """Test fetching reviews with API error"""
        # Mock an error response
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"
        mock_get.return_value = mock_response
        
        # Test with a sample ASIN
        asin = "B08N5WRWNW"
        reviews = fetch_reviews_from_amazon(asin, max_pages=1)
        
        # Should return sample reviews when API fails
        assert len(reviews) > 0
        assert isinstance(reviews, list)
        assert all(isinstance(review, str) for review in reviews)

    @patch("utils.api_connector.requests.get")
    def test_fetch_reviews_multiple_pages(self, mock_get):
        """Test fetching reviews from multiple pages"""
        # Create different responses for different pages
        def mock_response(url, **kwargs):
            page = kwargs["params"]["pageNum"]
            resp = MagicMock()
            resp.status_code = 200
            
            if page == "1":
                resp.json.return_value = {
                    "Reviewers": [
                        {"Review": "First page review 1"},
                        {"Review": "First page review 2"}
                    ]
                }
            elif page == "2":
                resp.json.return_value = {
                    "Reviewers": [
                        {"Review": "Second page review 1"},
                        {"Review": "Second page review 2"}
                    ]
                }
            else:
                resp.json.return_value = {"Reviewers": []}
                
            return resp
            
        mock_get.side_effect = mock_response
        
        # Test with a sample ASIN and multiple pages
        asin = "B08N5WRWNW"
        reviews = fetch_reviews_from_amazon(asin, max_pages=2)
        
        # Assertions
        assert len(reviews) == 4
        assert "First page review 1" in reviews
        assert "Second page review 2" in reviews
        
        # Verify API was called twice
        assert mock_get.call_count == 2

    @patch("utils.api_connector.requests.get")
    def test_test_api_connection(self, mock_get):
        """Test the API connection test function"""
        # Mock a successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = '{"ProductName": "Test Product", "Reviewers": []}'
        mock_response.json.return_value = {"ProductName": "Test Product", "Reviewers": []}
        mock_get.return_value = mock_response
        # Ensure settings values exist so logging slices don't fail
        from config.settings import settings
        settings.RAPIDAPI_KEY = settings.RAPIDAPI_KEY or "test-key"
        settings.RAPIDAPI_HOST = settings.RAPIDAPI_HOST or "amazon-product-reviews1.p.rapidapi.com"

        # Test the function
        result = test_api_connection("B08N5WRWNW")
        
        # Assertions
        assert result["success"] is True
        assert result["status_code"] == 200
        assert "response_keys" in result
        assert "ProductName" in result["response_keys"]
        
        # Test with error response
        mock_response.status_code = 401
        mock_response.text = "Unauthorized"
        result = test_api_connection("B08N5WRWNW")
        
        # Assertions for error case
        assert result["success"] is False
        assert result["status_code"] == 401