import pytest
import sys
import os
from unittest.mock import patch, MagicMock

# Add the parent directory to the path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.model_loader import ModelLoader
import joblib


class TestModelLoader:
    """Test the model loader functionality"""
    
    def test_init(self):
        """Test initialization of ModelLoader"""
        loader = ModelLoader()
        
        # Check initial state
        assert loader.fake_detection_model is None
        assert loader.sentiment_model is None
        assert loader.category_model is None
        assert loader.vectorizer is None
        assert loader.models_loaded is False
        assert loader.is_ready() is False
    
    @patch("os.path.exists")
    @patch("joblib.load")
    def test_load_models_success(self, mock_joblib_load, mock_path_exists):
        """Test successful model loading"""
        # Configure mocks
        mock_path_exists.return_value = True
        
        # Mock the models
        fake_model = MagicMock()
        vectorizer = MagicMock()
        sentiment_model = MagicMock()
        category_model = MagicMock()
        
        # Configure joblib.load to return different models
        def mock_load(path):
            if "svm_fake_review_model.pkl" in path:
                return fake_model
            elif "tfidf_vectorizer.pkl" in path:
                return vectorizer
            elif "sentiment_model.pkl" in path:
                return sentiment_model
            elif "category_model.pkl" in path:
                return category_model
            return None
        
        mock_joblib_load.side_effect = mock_load
        
        # Create loader and load models
        loader = ModelLoader()
        result = loader.load_models()
        
        # Assertions
        assert result is True
        assert loader.models_loaded is True
        assert loader.fake_detection_model is fake_model
        assert loader.vectorizer is vectorizer
        assert loader.sentiment_model is sentiment_model
        assert loader.category_model is category_model
        assert loader.is_ready() is True
        
        # Check calls to joblib.load
        assert mock_joblib_load.call_count == 4
    
    @patch("os.path.exists")
    def test_load_models_failure(self, mock_path_exists):
        """Test model loading failure"""
        # Configure mocks
        mock_path_exists.return_value = False
        
        # Create loader and load models
        loader = ModelLoader()
        result = loader.load_models()
        
        # Assertions
        assert result is False
        assert loader.models_loaded is False
        assert loader.fake_detection_model is None
        assert loader.sentiment_model is None
        assert loader.category_model is None
        assert loader.vectorizer is None
        assert loader.is_ready() is False
    
    @patch("os.path.exists")
    @patch("joblib.load")
    def test_load_models_partial_success(self, mock_joblib_load, mock_path_exists):
        """Test partial model loading success"""
        # Configure mocks
        def mock_exists(path):
            # Only fake model exists
            return "fake_review_model" in path
        
        mock_path_exists.side_effect = mock_exists
        
        # Mock the fake detection model
        fake_model = MagicMock()
        mock_joblib_load.return_value = fake_model
        
        # Create loader and load models
        loader = ModelLoader()
        result = loader.load_models()
        
        # Assertions
        assert result is True
        assert loader.models_loaded is True
        assert loader.fake_detection_model is fake_model
        assert loader.sentiment_model is None
        assert loader.category_model is None
        assert loader.vectorizer is None
        assert loader.is_ready() is True
    
    @patch("os.path.exists")
    @patch("joblib.load")
    def test_load_models_exception(self, mock_joblib_load, mock_path_exists):
        """Test exception handling during model loading"""
        # Configure mocks
        mock_path_exists.return_value = True
        mock_joblib_load.side_effect = Exception("Mock error loading model")
        
        # Create loader and load models
        loader = ModelLoader()
        result = loader.load_models()
        
        # Assertions
        assert result is False
        assert loader.models_loaded is False
        assert loader.fake_detection_model is None
        assert loader.sentiment_model is None
        assert loader.category_model is None
        assert loader.vectorizer is None
        assert loader.is_ready() is False