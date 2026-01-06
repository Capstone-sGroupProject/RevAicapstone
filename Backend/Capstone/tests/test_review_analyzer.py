import pytest
from unittest.mock import patch, MagicMock
import sys
import os
from fastapi.testclient import TestClient

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from utils.prediction import ReviewAnalyzer
from models.schemas import SentimentType, CategoryType, FakeDetectionResult

client = TestClient(app)

@pytest.fixture
def mock_auth():
    """Mock the authentication middleware to bypass authentication"""
    with patch("routes.analyze_text.get_current_user") as mock_get_current_user:
        mock_get_current_user.return_value = "testuser"
        yield


@pytest.fixture
def review_analyzer():
    """Create an instance of the ReviewAnalyzer for testing"""
    return ReviewAnalyzer()


class TestReviewAnalysis:
    """Test the review analysis functionality"""
    
    def test_detect_fake_review_with_model(self, review_analyzer):
        """Test fake review detection with ML model"""
        with patch("utils.prediction.model_loader") as mock_model_loader:
            # Mock the model and vectorizer
            mock_model = MagicMock()
            mock_vectorizer = MagicMock()
            
            # Configure the mock model to return fake prediction
            mock_model.predict.return_value = ["fake"]
            mock_model.predict_proba.return_value = [[0.2, 0.8]]  # 80% confidence it's fake
            
            # Configure the mock vectorizer
            mock_vectorizer.transform.return_value = "transformed_features"
            
            # Set up the model loader attributes
            mock_model_loader.fake_detection_model = mock_model
            mock_model_loader.vectorizer = mock_vectorizer
            
            # Test the function
            review = "This product is AMAZING! Life-changing! Best ever!"
            result, confidence = review_analyzer.detect_fake_review(review)
            
            # Assertions
            assert result == FakeDetectionResult.FAKE
            assert confidence == 0.8
            mock_vectorizer.transform.assert_called_once()
            mock_model.predict.assert_called_once()
    
    def test_detect_fake_review_without_model(self, review_analyzer):
        """Test fake review detection with heuristic fallback"""
        with patch("utils.prediction.model_loader") as mock_model_loader:
            # Set model and vectorizer to None to force heuristic method
            mock_model_loader.fake_detection_model = None
            mock_model_loader.vectorizer = None
            
            # Set a seed for consistent random results
            import random
            random.seed(42)
            
            # Test with likely fake review
            fake_review = "This is the BEST PRODUCT EVER!!!! Amazing!!! Life-changing!!!"
            result, confidence = review_analyzer.detect_fake_review(fake_review)
            
            # Assert it's detected as fake with reasonable confidence
            assert result == FakeDetectionResult.FAKE
            assert confidence > 0.5
            
            # Test with likely real review
            real_review = "It's a decent product. Does what it says. Shipping was okay."
            result, confidence = review_analyzer.detect_fake_review(real_review)
            
            # Assertions may vary due to randomness in the heuristic
            # But with seed 42, this should be consistent
            assert result == FakeDetectionResult.REAL
    
    def test_analyze_sentiment_with_model(self, review_analyzer):
        """Test sentiment analysis with ML model"""
        with patch("utils.prediction.model_loader") as mock_model_loader:
            # Mock the sentiment model
            mock_sentiment_model = MagicMock()
            
            # Configure the mock model
            mock_sentiment_model.predict.return_value = ["positive"]
            
            # Create a numpy-like array with a max() method
            mock_proba = MagicMock()
            mock_proba.max.return_value = 0.8
            mock_sentiment_model.predict_proba.return_value = [mock_proba]
            
            # Set up the model loader attributes
            mock_model_loader.sentiment_model = mock_sentiment_model
            
            # Test the function
            review = "I love this product! It's amazing!"
            sentiment, score = review_analyzer.analyze_sentiment(review)
            
            # Assertions
            assert sentiment == SentimentType.POSITIVE
            assert score == 0.8
            mock_sentiment_model.predict.assert_called_once()
    
    def test_analyze_sentiment_with_textblob(self, review_analyzer):
        """Test sentiment analysis with TextBlob fallback"""
        with patch("utils.prediction.model_loader") as mock_model_loader, \
             patch("utils.prediction.TextBlob") as mock_textblob:
            # Set sentiment model to None to force TextBlob fallback
            mock_model_loader.sentiment_model = None
            
            # Setup TextBlob mock with controllable polarity values
            mock_blob_pos = MagicMock()
            mock_blob_pos.sentiment.polarity = 0.8  # Strong positive
            
            mock_blob_neg = MagicMock()
            mock_blob_neg.sentiment.polarity = -0.8  # Strong negative
            
            mock_blob_neu = MagicMock()
            mock_blob_neu.sentiment.polarity = 0.0  # Neutral
            
            # Configure TextBlob to return different sentiment mocks for different inputs
            def side_effect(text):
                if "love" in text.lower():
                    return mock_blob_pos
                elif "terrible" in text.lower():
                    return mock_blob_neg
                else:
                    return mock_blob_neu
            mock_textblob.side_effect = side_effect
            
            # Test with positive review
            pos_review = "I love this product! It's amazing and works great!"
            sentiment, score = review_analyzer.analyze_sentiment(pos_review)
            assert sentiment == SentimentType.POSITIVE
            assert score > 0
            
            # Test with negative review
            neg_review = "This is terrible. Worst purchase ever. Do not buy!"
            sentiment, score = review_analyzer.analyze_sentiment(neg_review)
            assert sentiment == SentimentType.NEGATIVE
            assert score > 0
            
            # Test with neutral review
            neutral_review = "It's okay. Nothing special."
            sentiment, score = review_analyzer.analyze_sentiment(neutral_review)
            assert sentiment == SentimentType.NEUTRAL
    
    def test_categorize_review_with_model(self, review_analyzer):
        """Test review categorization with ML model"""
        with patch("utils.prediction.model_loader") as mock_model_loader:
            # Mock the category model
            mock_category_model = MagicMock()
            
            # Configure the mock model
            mock_category_model.predict.return_value = ["quality"]
            
            # Set up the model loader attributes
            mock_model_loader.category_model = mock_category_model
            
            # Test the function
            review = "The build quality is excellent!"
            category = review_analyzer.categorize_review(review)
            
            # Assertions
            assert category == CategoryType.QUALITY
            mock_category_model.predict.assert_called_once()
    
    def test_categorize_review_with_keywords(self, review_analyzer):
        """Test review categorization with keyword fallback"""
        with patch("utils.prediction.model_loader") as mock_model_loader:
            # Set category model to None to force keyword fallback
            mock_model_loader.category_model = None
            
            # Test with quality-related review
            quality_review = "The build quality is excellent and material is durable!"
            category = review_analyzer.categorize_review(quality_review)
            assert category == CategoryType.QUALITY
            
            # Test with price-related review
            price_review = "This product is overpriced for what it offers. Not worth the money."
            category = review_analyzer.categorize_review(price_review)
            assert category == CategoryType.PRICE
            
            # Test with delivery-related review
            delivery_review = "The shipping was fast and packaging was excellent!"
            category = review_analyzer.categorize_review(delivery_review)
            assert category == CategoryType.DELIVERY
            
            # Test with general review (no specific category)
            general_review = "I liked it. Would recommend."
            category = review_analyzer.categorize_review(general_review)
            assert category == CategoryType.GENERAL
    
    def test_analyze_single_review(self, review_analyzer):
        """Test analyzing a single review"""
        with patch.object(review_analyzer, "detect_fake_review") as mock_detect_fake, \
             patch.object(review_analyzer, "analyze_sentiment") as mock_analyze_sentiment, \
             patch.object(review_analyzer, "categorize_review") as mock_categorize:
            
            # Configure the mocks
            mock_detect_fake.return_value = (FakeDetectionResult.REAL, 0.85)
            mock_analyze_sentiment.return_value = (SentimentType.POSITIVE, 0.9)
            mock_categorize.return_value = CategoryType.QUALITY
            
            # Test the function
            review = "Great quality product!"
            result = review_analyzer.analyze_single_review(review)
            
            # Assertions
            assert result.review_text == review
            assert result.is_fake == FakeDetectionResult.REAL
            assert result.sentiment == SentimentType.POSITIVE
            assert result.sentiment_score == 0.9
            assert result.category == CategoryType.QUALITY
            assert result.confidence_score == 0.85
            
            # Verify mock calls
            mock_detect_fake.assert_called_once_with(review)
            mock_analyze_sentiment.assert_called_once_with(review)
            mock_categorize.assert_called_once_with(review)
    
    def test_analyze_reviews(self, review_analyzer):
        """Test analyzing multiple reviews"""
        # Create a mock for analyze_single_review
        with patch.object(review_analyzer, "analyze_single_review") as mock_analyze_single:
            # Configure the mock to return different results for different reviews
            def side_effect(review):
                if "good" in review.lower():
                    return MagicMock(
                        review_text=review,
                        is_fake=FakeDetectionResult.REAL,
                        sentiment=SentimentType.POSITIVE,
                        sentiment_score=0.8,
                        category=CategoryType.QUALITY,
                        confidence_score=0.9
                    )
                else:
                    return MagicMock(
                        review_text=review,
                        is_fake=FakeDetectionResult.FAKE,
                        sentiment=SentimentType.NEGATIVE,
                        sentiment_score=0.7,
                        category=CategoryType.PRICE,
                        confidence_score=0.8
                    )
            
            mock_analyze_single.side_effect = side_effect
            
            # Test the function
            reviews = [
                "Good quality product!",
                "Bad price, too expensive!",
                "Good service!"
            ]
            
            result = review_analyzer.analyze_reviews(reviews)
            
            # Assertions
            assert result["total_reviews"] == 3
            assert result["fake_count"] == 1  # One fake review
            assert result["real_count"] == 2  # Two real reviews
            assert result["fake_percentage"] == 33.33  # 1/3 fake
            
            # Verify mock calls
            assert mock_analyze_single.call_count == 3