from django.test import TestCase
from unittest.mock import patch, Mock, MagicMock
import os
import json

from apps.integration.pipeline import GitHubCommitPipeline
from apps.core.models import SyncLog, ProviderChoices, WriterChoices


class GitHubCommitPipelineTestCase(TestCase):
    def setUp(self):
        self.pipeline = GitHubCommitPipeline()

    def test_get_available_fields(self):
        """Test getting available fields from schema"""
        fields = self.pipeline.get_available_fields()

        self.assertIn("sha", fields)
        self.assertIn("repo_name", fields)
        self.assertIn("message", fields)
        self.assertIn("author_name", fields)

    @patch('apps.integration.pipeline.GitHubCommitCollector')
    def test_extract(self, mock_collector_class):
        """Test extract method calls collector"""
        mock_collector = Mock()
        mock_collector.fetch_all.return_value = [
            {"sha": "test123", "commit": {"message": "Test"}}
        ]
        mock_collector_class.return_value = mock_collector

        pipeline = GitHubCommitPipeline()
        result = pipeline.extract("owner/repo")

        mock_collector.fetch_all.assert_called_once()
        self.assertEqual(len(result), 1)

    def test_transform(self):
        """Test transform method"""
        raw_data = [
            {
                "sha": "abc123",
                "repo_name": "owner/repo",
                "commit": {
                    "message": "Test message",
                    "author": {
                        "name": "John Doe",
                        "email": "john@example.com"
                    }
                }
            }
        ]
        selected_fields = ["sha", "message", "author_name"]

        result = self.pipeline.transform(raw_data, selected_fields)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["sha"], "abc123")
        self.assertEqual(result[0]["message"], "Test message")
        self.assertEqual(result[0]["author_name"], "John Doe")

    def test_filter_new_records(self):
        """Test filtering new vs existing records"""
        SyncLog.objects.create(
            unique_id="existing_sha",
            provider=ProviderChoices.GITHUB,
            raw_data={},
            written_to=WriterChoices.JSON  # Mark as written
        )

        data = [
            {"sha": "new_sha_1", "repo_name": "owner/repo"},
            {"sha": "existing_sha", "repo_name": "owner/repo"},
            {"sha": "new_sha_2", "repo_name": "owner/repo"},
        ]

        new_records, existing_records = self.pipeline.filter_new_records(data)

        self.assertEqual(len(new_records), 2)
        self.assertEqual(len(existing_records), 1)
        self.assertEqual(existing_records[0]["sha"], "existing_sha")

    def test_sync_to_log(self):
        """Test syncing records to log"""
        raw_data = [
            {"sha": "sha1", "commit": {"message": "Test 1"}},
            {"sha": "sha2", "commit": {"message": "Test 2"}},
        ]

        count = self.pipeline.sync_to_log(raw_data)

        self.assertEqual(count, 2)
        self.assertEqual(SyncLog.objects.count(), 2)
        self.assertTrue(SyncLog.objects.filter(unique_id="sha1").exists())
        self.assertTrue(SyncLog.objects.filter(unique_id="sha2").exists())

    def test_sync_to_log_no_duplicates(self):
        """Test sync_to_log doesn't create duplicates"""
        raw_data = [{"sha": "sha1", "commit": {"message": "Test"}}]

        count1 = self.pipeline.sync_to_log(raw_data)
        count2 = self.pipeline.sync_to_log(raw_data)

        self.assertEqual(count1, 1)
        self.assertEqual(count2, 0)
        self.assertEqual(SyncLog.objects.count(), 1)

    @patch('apps.integration.pipeline.JSONWriter')
    def test_load(self, mock_writer_class):
        """Test load method writes data"""
        mock_writer = Mock()
        mock_writer.write.return_value = "/path/to/output.json"
        mock_writer_class.return_value = mock_writer

        pipeline = GitHubCommitPipeline()
        data = [{"sha": "test", "message": "Test"}]

        filepath = pipeline.load(data)

        mock_writer.write.assert_called_once()
        self.assertEqual(filepath, "/path/to/output.json")

    @patch('apps.integration.pipeline.GitHubCommitCollector')
    @patch('apps.integration.pipeline.JSONWriter')
    def test_run_full_pipeline(self, mock_writer_class, mock_collector_class):
        """Test full pipeline run"""
        mock_collector = Mock()
        mock_collector.fetch_all.return_value = [
            {
                "sha": "abc123",
                "repo_name": "owner/repo",
                "commit": {
                    "message": "Test commit",
                    "author": {"name": "John", "email": "john@example.com"}
                }
            }
        ]
        mock_collector_class.return_value = mock_collector

        mock_writer = Mock()
        mock_writer.write.return_value = "/output/test.json"
        mock_writer_class.return_value = mock_writer

        pipeline = GitHubCommitPipeline()
        result = pipeline.run(
            repo_name="owner/repo",
            selected_fields=["sha", "message"],
            only_new=False  # Don't filter out synced records
        )

        self.assertEqual(result["total_fetched"], 1)
        self.assertEqual(result["written_count"], 1)
        self.assertEqual(result["filepath"], "/output/test.json")

    @patch('apps.integration.pipeline.GitHubCommitCollector')
    @patch('apps.integration.pipeline.JSONWriter')
    def test_run_only_new_filter(self, mock_writer_class, mock_collector_class):
        """Test run with only_new=True filters existing records"""
        # Pre-create a SyncLog entry that's already written
        SyncLog.objects.create(
            unique_id="existing",
            provider=ProviderChoices.GITHUB,
            raw_data={},
            written_to=WriterChoices.JSON  # Mark as already written
        )

        mock_collector = Mock()
        mock_collector.fetch_all.return_value = [
            {
                "sha": "new",
                "repo_name": "owner/repo",
                "commit": {"message": "New"}
            },
            {
                "sha": "existing",
                "repo_name": "owner/repo",
                "commit": {"message": "Existing"}
            }
        ]
        mock_collector_class.return_value = mock_collector

        mock_writer = Mock()
        mock_writer.write.return_value = "/output/test.json"
        mock_writer_class.return_value = mock_writer

        pipeline = GitHubCommitPipeline()
        result = pipeline.run(
            repo_name="owner/repo",
            selected_fields=["sha"],
            only_new=True
        )

        self.assertEqual(result["written_count"], 1)
        self.assertEqual(result["skipped_existing"], 1)
