from django.test import TestCase
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from apps.integration.collector.github import GitHubCommitCollector


class GitHubCommitCollectorTestCase(TestCase):
    def setUp(self):
        self.collector = GitHubCommitCollector()
        self.collector_with_token = GitHubCommitCollector(token="test_token")

    def test_init_without_token(self):
        """Test collector initialization without token"""
        self.assertIsNone(self.collector.token)
        self.assertIn("Accept", self.collector.headers)
        self.assertNotIn("Authorization", self.collector.headers)

    def test_init_with_token(self):
        """Test collector initialization with token"""
        self.assertEqual(self.collector_with_token.token, "test_token")
        self.assertIn("Authorization", self.collector_with_token.headers)
        self.assertEqual(self.collector_with_token.headers["Authorization"], "Bearer test_token")

    @patch('apps.integration.collector.github.send_request')
    def test_fetch_success(self, mock_send_request):
        """Test successful fetch with pagination"""
        mock_response_page1 = Mock()
        mock_response_page1.status_code = 200
        mock_response_page1.json.return_value = [
            {"sha": "abc123", "commit": {"message": "Test commit 1"}},
            {"sha": "def456", "commit": {"message": "Test commit 2"}},
        ]

        mock_response_page2 = Mock()
        mock_response_page2.status_code = 200
        mock_response_page2.json.return_value = []

        mock_send_request.side_effect = [mock_response_page1, mock_response_page2]

        results = list(self.collector.fetch("owner/repo"))

        self.assertEqual(len(results), 1)
        self.assertEqual(len(results[0]), 2)
        self.assertEqual(results[0][0]["repo_name"], "owner/repo")

    @patch('apps.integration.collector.github.send_request')
    def test_fetch_404_error(self, mock_send_request):
        """Test fetch with 404 repository not found"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_send_request.return_value = mock_response

        with self.assertRaises(ValueError) as context:
            list(self.collector.fetch("nonexistent/repo"))

        self.assertIn("not found", str(context.exception))

    @patch('apps.integration.collector.github.send_request')
    def test_fetch_403_rate_limit(self, mock_send_request):
        """Test fetch with 403 rate limit exceeded"""
        mock_response = Mock()
        mock_response.status_code = 403
        mock_send_request.return_value = mock_response

        with self.assertRaises(ValueError) as context:
            list(self.collector.fetch("owner/repo"))

        self.assertIn("rate limit", str(context.exception).lower())

    @patch('apps.integration.collector.github.send_request')
    def test_fetch_with_date_filters(self, mock_send_request):
        """Test fetch with date filters"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = []
        mock_send_request.return_value = mock_response

        since = datetime(2024, 1, 1)
        until = datetime(2024, 12, 31)

        list(self.collector.fetch("owner/repo", since=since, until=until))

        call_args = mock_send_request.call_args
        params = call_args[1]["params"]

        self.assertIn("since", params)
        self.assertIn("until", params)

    @patch('apps.integration.collector.github.send_request')
    def test_fetch_all(self, mock_send_request):
        """Test fetch_all aggregates all pages"""
        mock_response_page1 = Mock()
        mock_response_page1.status_code = 200
        mock_response_page1.json.return_value = [
            {"sha": "abc", "commit": {"message": "Test 1"}},
        ]

        mock_response_page2 = Mock()
        mock_response_page2.status_code = 200
        mock_response_page2.json.return_value = [
            {"sha": "def", "commit": {"message": "Test 2"}},
        ]

        mock_response_page3 = Mock()
        mock_response_page3.status_code = 200
        mock_response_page3.json.return_value = []

        mock_send_request.side_effect = [
            mock_response_page1,
            mock_response_page2,
            mock_response_page3
        ]

        results = self.collector.fetch_all("owner/repo")

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["sha"], "abc")
        self.assertEqual(results[1]["sha"], "def")
