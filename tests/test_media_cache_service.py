import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch
from src.services.media_cache_service import MediaCacheService

@pytest.fixture
def cache_service():
    # Use a temporary directory for cache
    with tempfile.TemporaryDirectory() as tmpdir:
        with patch('src.services.media_cache_service.CACHE_DIR', Path(tmpdir)):
            service = MediaCacheService()
            yield service

class TestMediaCacheService:
    def test_generate_url_hash(self, cache_service):
        url = 'http://example.com/image.jpg'
        hash1 = cache_service._generate_url_hash(url)
        hash2 = cache_service._generate_url_hash(url)
        assert hash1 == hash2
        assert len(hash1) == 32  # MD5 hex length

    def test_cache_image_and_retrieve(self, cache_service):
        url = 'http://test.com/img.png'
        content = b'fake_image_data'
        content_type = 'image/png'
        metadata = {'brand_name': 'TestBrand'}

        # Cache the image
        result = cache_service.cache_media(url, content, content_type, metadata=metadata)
        assert result['success'] is True

        # Retrieve it
        cached = cache_service.get_cached_media(url)
        assert cached is not None
        assert cached['file_path'].exists()
        assert cached['brand_name'] == 'TestBrand'

    def test_cache_video(self, cache_service):
        url = 'http://test.com/video.mp4'
        content = b'fake_video_data'
        content_type = 'video/mp4'
        metadata = {'media_type': 'video'}

        result = cache_service.cache_media(url, content, content_type, metadata=metadata)
        assert result['success'] is True

        cached = cache_service.get_cached_media(url, media_type='video')
        assert cached is not None
        assert 'videos' in str(cached['file_path'])

    def test_missing_file_removes_entry(self, cache_service):
        url = 'http://test.com/img.png'
        content = b'data'
        content_type = 'image/png'
        cache_service.cache_media(url, content, content_type)

        # Retrieve and delete the file manually
        cached = cache_service.get_cached_media(url)
        cached['file_path'].unlink()

        # Subsequent retrieval should return None and remove from DB
        result = cache_service.get_cached_media(url)
        assert result is None

    def test_cache_analysis_results(self, cache_service):
        url = 'http://test.com/img.png'
        content = b'data'
        content_type = 'image/png'
        cache_service.cache_media(url, content, content_type)

        analysis = {'text': 'Hello'}
        cache_service.cache_analysis_results(url, analysis)

        cached = cache_service.get_cached_media(url)
        assert cached['analysis_results'] is not None
        assert cached['analysis_results']['text'] == 'Hello'