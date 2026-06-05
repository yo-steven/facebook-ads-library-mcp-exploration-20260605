import pytest
import os
import sys
from unittest.mock import patch

# Ensure the src directory is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

@pytest.fixture(autouse=True)
def mock_env_vars():
    """Set environment variables for all tests."""
    with patch.dict(os.environ, {
        'SCRAPECREATORS_API_KEY': 'test-sc-api-key',
        'GEMINI_API_KEY': 'test-gemini-key'
    }):
        yield

@pytest.fixture
def mock_requests_get():
    """Fixture to mock requests.get."""
    with patch('requests.get') as mock:
        yield mock

@pytest.fixture
def mock_requests_post():
    """Fixture to mock requests.post."""
    with patch('requests.post') as mock:
        yield mock