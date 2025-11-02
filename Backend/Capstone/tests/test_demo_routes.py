import pytest
import sys
import os
from unittest.mock import patch, MagicMock
from datetime import datetime

# Add the parent directory to the path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from routes.demo import check_demo_limit, demo_attempts

class TestDemoRateLimiting:
    """Test the demo rate limiting functionality"""
    
    def setup_method(self):
        """Reset demo attempts before each test"""
        demo_attempts.clear()
    
    def test_first_attempt(self):
        """Test first demo attempt for a new IP"""
        ip = "192.168.1.1"
        result = check_demo_limit(ip)
        
        # First attempt should be allowed
        assert result is True
        assert ip in demo_attempts
        assert demo_attempts[ip]["count"] == 1
        assert isinstance(demo_attempts[ip]["last_try"], datetime)
    
    def test_multiple_attempts_within_limit(self):
        """Test multiple attempts within the allowed limit"""
        ip = "192.168.1.2"
        
        # First attempt
        result1 = check_demo_limit(ip)
        assert result1 is True
        assert demo_attempts[ip]["count"] == 1
        
        # Second attempt
        result2 = check_demo_limit(ip)
        assert result2 is True
        assert demo_attempts[ip]["count"] == 2
        
        # Third attempt (still within limit)
        result3 = check_demo_limit(ip)
        assert result3 is True
        assert demo_attempts[ip]["count"] == 3
    
    def test_exceed_limit(self):
        """Test exceeding the demo attempt limit"""
        ip = "192.168.1.3"
        
        # Use up all 3 attempts
        check_demo_limit(ip)
        check_demo_limit(ip)
        check_demo_limit(ip)
        assert demo_attempts[ip]["count"] == 3
        
        # Fourth attempt should be rejected
        result = check_demo_limit(ip)
        assert result is False
        assert demo_attempts[ip]["count"] >= 3  # Count shouldn't go down
    
    def test_reset_after_time(self):
        """Test counter reset after time period"""
        ip = "192.168.1.4"
        
        # Use up all attempts
        check_demo_limit(ip)
        check_demo_limit(ip)
        check_demo_limit(ip)
        
        # Mock that 24 hours have passed
        with patch("routes.demo.datetime") as mock_datetime:
            # Current time is 25 hours later
            now = datetime.now()
            future = demo_attempts[ip]["last_try"]
            future = future.replace(day=future.day + 1, hour=future.hour + 1)
            mock_datetime.now.return_value = future
            
            # Try again after time reset
            result = check_demo_limit(ip)
            assert result is True
            assert demo_attempts[ip]["count"] == 1  # Count should reset


@pytest.fixture
def mock_request():
    """Create a mock request with client IP"""
    mock_req = MagicMock()
    mock_req.client.host = "192.168.1.100"
    return mock_req


class TestDemoEndpoints:
    """Test the demo endpoints"""
    
    def setup_method(self):
        """Reset demo attempts before each test"""
        demo_attempts.clear()
    
    @pytest.mark.asyncio
    @patch("routes.demo.review_analyzer")
    async def test_demo_analyze_text(self, mock_analyzer, mock_request):
        """Test demo text analysis endpoint"""
        from routes.demo import demo_analyze_text
        from models.schemas import TextAnalysisInput
        
        # Configure mock analyzer
        mock_analyzer.analyze_reviews.return_value = {
            "total_reviews": 2,
            "fake_count": 1,
            "overall_sentiment": "positive",
            "fake_percentage": 50.0
        }
        
        # Test with sample data
        data = TextAnalysisInput(reviews=["Review 1", "Review 2"])
        result = await demo_analyze_text(data, mock_request)
        
        # Assertions
        assert result["total_reviews"] == 2
        assert result["fake_count"] == 1
        assert result["overall_sentiment"] == "positive"
        assert result["fake_percentage"] == 50.0
        assert "message" in result
        assert "2 tries remaining" in result["message"]
        
        # Verify analyzer was called correctly
        mock_analyzer.analyze_reviews.assert_called_once_with(["Review 1", "Review 2"])
    
    @pytest.mark.asyncio
    @patch("routes.demo.extract_asin_from_url")
    @patch("routes.demo.fetch_reviews_from_amazon")
    @patch("routes.demo.review_analyzer")
    async def test_demo_analyze_url(self, mock_analyzer, mock_fetch, mock_extract, mock_request):
        """Test demo URL analysis endpoint"""
        from routes.demo import demo_analyze_url
        from models.schemas import ReviewInput
        
        # Configure mocks
        mock_extract.return_value = "B08N5WRWNW"
        mock_fetch.return_value = ["Review from URL 1", "Review from URL 2"]
        mock_analyzer.analyze_reviews.return_value = {
            "total_reviews": 2,
            "fake_count": 0,
            "overall_sentiment": "positive",
            "fake_percentage": 0.0
        }
        
        # Test with URL data
        data = ReviewInput(product_url="https://www.amazon.com/dp/B08N5WRWNW")
        result = await demo_analyze_url(data, mock_request)
        
        # Assertions
        assert result["total_reviews"] == 2
        assert result["fake_count"] == 0
        assert result["overall_sentiment"] == "positive"
        assert result["fake_percentage"] == 0.0
        assert "message" in result
        assert "2 tries remaining" in result["message"]
        
        # Verify mocks were called correctly
        mock_extract.assert_called_once_with("https://www.amazon.com/dp/B08N5WRWNW")
        mock_fetch.assert_called_once_with("B08N5WRWNW", max_pages=1)
        mock_analyzer.analyze_reviews.assert_called_once()
    
    @pytest.mark.asyncio
    @patch("routes.demo.check_demo_limit")
    async def test_demo_limit_exceeded(self, mock_check_limit, mock_request):
        """Test demo endpoint when limit is exceeded"""
        from routes.demo import demo_analyze_text, demo_attempts
        from models.schemas import TextAnalysisInput
        import pytest
        from fastapi import HTTPException
        
        # Set up the demo_attempts dictionary with a test IP
        mock_request.client.host = "192.168.1.100"
        demo_attempts[mock_request.client.host] = {
            "count": 3,  # Max attempts reached
            "last_try": datetime.now()
        }
        
        # Configure mock to indicate limit exceeded
        mock_check_limit.return_value = False
        
        # Test with sample data
        data = TextAnalysisInput(reviews=["Review 1"])
        
        # Should raise HTTPException with 429 status
        with pytest.raises(HTTPException) as exc_info:
            await demo_analyze_text(data, mock_request)
        
        # Verify exception details
        assert exc_info.value.status_code == 429
        assert "Demo limit reached" in str(exc_info.value.detail)