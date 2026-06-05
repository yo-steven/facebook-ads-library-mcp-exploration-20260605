import pytest
from unittest.mock import patch, Mock, MagicMock
from src.services.gemini_service import (
    get_gemini_api_key,
    configure_gemini,
    upload_video_to_gemini,
    analyze_video_with_gemini,
    cleanup_gemini_file
)

class TestGetGeminiApiKey:
    def test_from_env(self, mock_env_vars):
        key = get_gemini_api_key()
        assert key == 'test-gemini-key'

    def test_fails_when_missing(self):
        with patch.dict('os.environ', {}, clear=True):
            with pytest.raises(Exception, match="Gemini API key must be provided"):
                get_gemini_api_key()

class TestConfigureGemini:
    @patch('src.services.gemini_service.genai.configure')
    @patch('src.services.gemini_service.genai.GenerativeModel')
    def test_success(self, mock_model_class, mock_configure, mock_env_vars):
        mock_model = Mock()
        mock_model_class.return_value = mock_model
        model = configure_gemini()
        mock_configure.assert_called_once_with(api_key='test-gemini-key')
        mock_model_class.assert_called_once_with('gemini-2.0-flash-exp')
        assert model == mock_model

class TestUploadVideoToGemini:
    @patch('src.services.gemini_service.genai.upload_file')
    @patch('src.services.gemini_service.genai.get_file')
    @patch('src.services.gemini_service.genai.configure')
    def test_upload_success(self, mock_configure, mock_get_file, mock_upload_file):
        mock_file = MagicMock()
        mock_file.name = 'files/test_video'
        mock_file.state.name = 'ACTIVE'
        mock_upload_file.return_value = mock_file
        mock_get_file.return_value = mock_file

        result = upload_video_to_gemini('/path/to/video.mp4')
        assert result.name == 'files/test_video'

    @patch('src.services.gemini_service.genai.upload_file')
    @patch('src.services.gemini_service.genai.get_file')
    @patch('src.services.gemini_service.genai.configure')
    def test_upload_failure(self, mock_configure, mock_get_file, mock_upload_file):
        mock_file = MagicMock()
        mock_file.state.name = 'FAILED'
        mock_upload_file.return_value = mock_file
        mock_get_file.return_value = mock_file

        with pytest.raises(Exception, match="Video processing failed"):
            upload_video_to_gemini('/path/to/video.mp4')

class TestAnalyzeVideoWithGemini:
    @patch('src.services.gemini_service.genai.configure')
    def test_success(self, mock_configure):
        model = Mock()
        model.generate_content.return_value.text = 'Analysis result'
        video_file = Mock()
        result = analyze_video_with_gemini(model, video_file, 'What is this?')
        assert result == 'Analysis result'

    @patch('src.services.gemini_service.genai.configure')
    def test_empty_response(self, mock_configure):
        model = Mock()
        model.generate_content.return_value.text = ''
        with pytest.raises(Exception, match="empty response"):
            analyze_video_with_gemini(model, Mock(), 'prompt')

class TestCleanupGeminiFile:
    @patch('src.services.gemini_service.genai.delete_file')
    @patch('src.services.gemini_service.genai.configure')
    def test_success(self, mock_configure, mock_delete):
        cleanup_gemini_file('files/test')
        mock_delete.assert_called_once_with('files/test')