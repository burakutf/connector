from django.test import TestCase

from apps.integration.mapper.base import GitHubCommitMapper
from apps.integration.schemas.github import GitHubCommitSchema


class GitHubCommitMapperTestCase(TestCase):
    def setUp(self):
        field_mapping = GitHubCommitSchema.get_field_mapping()
        self.mapper = GitHubCommitMapper(field_mapping)

        self.sample_data = [
            {
                "sha": "abc123",
                "node_id": "node_abc",
                "url": "https://api.github.com/commits/abc123",
                "html_url": "https://github.com/owner/repo/commit/abc123",
                "commit": {
                    "message": "Test commit message",
                    "author": {
                        "name": "John Doe",
                        "email": "john@example.com",
                        "date": "2024-01-15T10:00:00Z"
                    },
                    "committer": {
                        "name": "GitHub",
                        "email": "noreply@github.com",
                        "date": "2024-01-15T10:00:00Z"
                    },
                    "comment_count": 5,
                    "verification": {
                        "verified": True,
                        "reason": "valid"
                    }
                },
                "author": {
                    "login": "johndoe"
                },
                "committer": {
                    "login": "github"
                },
                "parents": [
                    {"sha": "parent1"},
                    {"sha": "parent2"}
                ],
                "repo_name": "owner/repo"
            }
        ]

    def test_map_basic_fields(self):
        """Test mapping basic top-level fields"""
        selected_fields = ["repo_name", "sha", "node_id", "url"]
        result = self.mapper.map(self.sample_data, selected_fields)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["sha"], "abc123")
        self.assertEqual(result[0]["node_id"], "node_abc")
        self.assertEqual(result[0]["repo_name"], "owner/repo")

    def test_map_nested_fields(self):
        """Test mapping nested fields"""
        selected_fields = ["sha", "author_name", "author_email", "message"]
        result = self.mapper.map(self.sample_data, selected_fields)

        self.assertEqual(result[0]["author_name"], "John Doe")
        self.assertEqual(result[0]["author_email"], "john@example.com")
        self.assertEqual(result[0]["message"], "Test commit message")

    def test_map_author_login(self):
        """Test mapping author login from different path"""
        selected_fields = ["sha", "author_login", "committer_login"]
        result = self.mapper.map(self.sample_data, selected_fields)

        self.assertEqual(result[0]["author_login"], "johndoe")
        self.assertEqual(result[0]["committer_login"], "github")

    def test_map_verification_fields(self):
        """Test mapping verification fields"""
        selected_fields = ["sha", "verified"]
        result = self.mapper.map(self.sample_data, selected_fields)

        self.assertEqual(result[0]["verified"], True)

    def test_map_parent_shas(self):
        """Test mapping parent SHAs array"""
        selected_fields = ["sha", "parent_shas"]
        result = self.mapper.map(self.sample_data, selected_fields)

        self.assertEqual(len(result[0]["parent_shas"]), 2)
        self.assertIn("parent1", result[0]["parent_shas"])
        self.assertIn("parent2", result[0]["parent_shas"])

    def test_map_missing_fields(self):
        """Test mapping with missing fields returns None"""
        data = [{"sha": "test", "repo_name": "owner/repo"}]
        selected_fields = ["sha", "message", "author_name"]
        result = self.mapper.map(data, selected_fields)

        self.assertIsNone(result[0]["message"])
        self.assertIsNone(result[0]["author_name"])

    def test_map_all_fields(self):
        """Test mapping all available fields"""
        all_fields = GitHubCommitSchema.get_available_fields()
        result = self.mapper.map(self.sample_data, all_fields)

        self.assertEqual(len(result), 1)
        self.assertIn("sha", result[0])
        self.assertIn("repo_name", result[0])
        self.assertIn("author_name", result[0])

    def test_map_multiple_records(self):
        """Test mapping multiple records"""
        data = [
            {**self.sample_data[0], "sha": "sha1"},
            {**self.sample_data[0], "sha": "sha2"},
            {**self.sample_data[0], "sha": "sha3"},
        ]
        selected_fields = ["sha", "repo_name"]
        result = self.mapper.map(data, selected_fields)

        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]["sha"], "sha1")
        self.assertEqual(result[1]["sha"], "sha2")
        self.assertEqual(result[2]["sha"], "sha3")
