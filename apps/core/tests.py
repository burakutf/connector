from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch, Mock
import json

from apps.core.models import SyncLog, ProviderChoices


class SchemaFieldsViewTestCase(TestCase):
    def setUp(self):
        self.client = Client()

    def test_get_github_fields(self):
        """Test getting GitHub schema fields"""
        url = reverse('schema-fields', kwargs={'provider': 'github'})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data['provider'], 'github')
        self.assertIn('available_fields', data)
        self.assertIn('required_fields', data)
        self.assertIn('sha', data['available_fields'])
        self.assertIn('repo_name', data['required_fields'])

    def test_get_unknown_provider(self):
        """Test getting unknown provider returns error"""
        url = reverse('schema-fields', kwargs={'provider': 'unknown'})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json())


class SyncCommitsViewTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse('sync-commits')

    def test_post_without_repo_name(self):
        """Test sync without repo_name returns error"""
        response = self.client.post(
            self.url,
            data=json.dumps({}),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json())

    def test_post_invalid_json(self):
        """Test sync with invalid JSON returns error"""
        response = self.client.post(
            self.url,
            data='invalid json',
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json())

    @patch('apps.core.views.GitHubCommitPipeline')
    def test_post_success(self, mock_pipeline_class):
        """Test successful sync"""
        mock_pipeline = Mock()
        mock_pipeline.run.return_value = {
            'total_fetched': 10,
            'new_synced': 5,
            'written_count': 5,
            'skipped_existing': 5,
            'filepath': '/output/test.json'
        }
        mock_pipeline_class.return_value = mock_pipeline

        response = self.client.post(
            self.url,
            data=json.dumps({
                'repo_name': 'owner/repo',
                'fields': ['sha', 'message']
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['total_fetched'], 10)
        self.assertEqual(data['written_count'], 5)

    @patch('apps.core.views.GitHubCommitPipeline')
    def test_post_with_validation_error(self, mock_pipeline_class):
        """Test sync with validation error"""
        mock_pipeline = Mock()
        mock_pipeline.run.side_effect = ValueError("Repository not found")
        mock_pipeline_class.return_value = mock_pipeline

        response = self.client.post(
            self.url,
            data=json.dumps({
                'repo_name': 'invalid/repo',
                'fields': ['sha']
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json())


class PreviewCommitsViewTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse('preview-commits')

    def test_get_without_repo_name(self):
        """Test preview without repo_name returns error"""
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json())

    @patch('apps.core.views.GitHubCommitPipeline')
    def test_get_success(self, mock_pipeline_class):
        """Test successful preview"""
        mock_pipeline = Mock()
        mock_pipeline.extract.return_value = [
            {
                'sha': 'abc123',
                'commit': {
                    'message': 'Test commit',
                    'author': {
                        'name': 'John Doe',
                        'date': '2024-01-15T10:00:00Z'
                    }
                }
            }
        ]
        mock_pipeline.filter_new_records.return_value = ([{'sha': 'abc123'}], [])
        mock_pipeline_class.return_value = mock_pipeline

        response = self.client.get(f'{self.url}?repo_name=owner/repo')

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['total'], 1)
        self.assertEqual(len(data['preview']), 1)
        self.assertEqual(data['preview'][0]['sha'], 'abc123')


class SyncLogViewTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse('sync-logs')

    def test_get_logs(self):
        """Test getting sync logs"""
        SyncLog.objects.create(
            unique_id='sha1',
            provider=ProviderChoices.GITHUB,
            raw_data={}
        )
        SyncLog.objects.create(
            unique_id='sha2',
            provider=ProviderChoices.GITHUB,
            raw_data={}
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data['logs']), 2)

    def test_get_logs_empty(self):
        """Test getting logs when empty"""
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data['logs']), 0)
