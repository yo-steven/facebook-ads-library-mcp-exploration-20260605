import pytest
from unittest.mock import patch, Mock
from src.services.scrapecreators_service import (
    get_scrapecreators_api_key,
    get_platform_id,
    get_platform_ids_batch,
    get_ads,
    get_ads_batch,
    CreditExhaustedException,
    RateLimitException,
    check_credit_status
)
import requests

class TestGetScrapeCreatorsApiKey:
    def test_from_env(self, mock_env_vars):
        key = get_scrapecreators_api_key()
        assert key == 'test-sc-api-key'

    def test_fails_when_missing(self):
        with patch.dict('os.environ', {}, clear=True):
            with pytest.raises(Exception, match="API key must be provided"):
                get_scrapecreators_api_key()

class TestCheckCreditStatus:
    def test_credit_exhausted_402(self):
        response = Mock(status_code=402)
        with pytest.raises(CreditExhaustedException):
            check_credit_status(response)

    def test_rate_limit_429(self):
        response = Mock(status_code=429, headers={'retry-after': '10'})
        with pytest.raises(RateLimitException) as excinfo:
            check_credit_status(response)
        assert excinfo.value.retry_after == 10

    def test_returns_credit_info(self):
        response = Mock(status_code=200, headers={'x-credits-remaining': '100', 'x-credit-cost': '1'})
        result = check_credit_status(response)
        assert result == {'credits_remaining': 100, 'credit_cost': 1}

    def test_no_credit_headers(self):
        response = Mock(status_code=200, headers={})
        result = check_credit_status(response)
        assert result is None

class TestGetPlatformId:
    @patch('src.services.scrapecreators_service.requests.get')
    def test_success_single_result(self, mock_get):
        mock_get.return_value.json.return_value = {
            'searchResults': [
                {'name': 'TestBrand', 'page_id': '12345'}
            ]
        }
        mock_get.return_value.status_code = 200
        mock_get.return_value.headers = {}
        result = get_platform_id('TestBrand')
        assert result == {'TestBrand': '12345'}

    @patch('src.services.scrapecreators_service.requests.get')
    def test_no_results(self, mock_get):
        mock_get.return_value.json.return_value = {'searchResults': []}
        mock_get.return_value.status_code = 200
        mock_get.return_value.headers = {}
        result = get_platform_id('Unknown')
        assert result == {}

    @patch('src.services.scrapecreators_service.requests.get')
    def test_api_error(self, mock_get):
        mock_get.side_effect = requests.RequestException('API error')
        with pytest.raises(requests.RequestException):
            get_platform_id('Test')

class TestGetPlatformIdsBatch:
    @patch('src.services.scrapecreators_service.requests.get')
    def test_batch_success(self, mock_get):
        def side_effect(url, **kwargs):
            resp = Mock()
            resp.status_code = 200
            resp.headers = {}
            query = kwargs['params']['query']
            if query == 'Brand1':
                resp.json.return_value = {'searchResults': [{'name': 'Brand1', 'page_id': '1'}]}
            else:
                resp.json.return_value = {'searchResults': []}
            return resp
        mock_get.side_effect = side_effect
        result = get_platform_ids_batch(['Brand1', 'Brand2'])
        assert result == {'Brand1': {'Brand1': '1'}, 'Brand2': {}}

class TestGetAds:
    @patch('src.services.scrapecreators_service.requests.get')
    def test_success(self, mock_get):
        mock_get.return_value.json.return_value = {
            'ads': [{'id': 'ad1', 'page_id': '123'}]
        }
        mock_get.return_value.status_code = 200
        mock_get.return_value.headers = {}
        result = get_ads('12345')
        assert 'ads' in result

    @patch('src.services.scrapecreators_service.requests.get')
    def test_credit_exhausted(self, mock_get):
        mock_get.return_value.status_code = 402
        with pytest.raises(CreditExhaustedException):
            get_ads('12345')

class TestGetAdsBatch:
    @patch('src.services.scrapecreators_service.requests.get')
    def test_batch_success(self, mock_get):
        def side_effect(url, **kwargs):
            resp = Mock()
            resp.status_code = 200
            resp.headers = {}
            pid = kwargs['params']['platform_id']
            resp.json.return_value = {'ads': [{'id': f'ad_{pid}'}]}
            return resp
        mock_get.side_effect = side_effect
        result = get_ads_batch(['1', '2'])
        assert len(result) == 2
        assert 'ad_1' in [a['id'] for a in result['1']['ads']]