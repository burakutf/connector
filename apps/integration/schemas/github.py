from dataclasses import dataclass, fields
from typing import Optional


class GitHubCommitSchema:
    @dataclass
    class Commit:
        repo_name: str
        sha: str
        node_id: Optional[str] = None
        message: Optional[str] = None
        author_name: Optional[str] = None
        author_email: Optional[str] = None
        author_date: Optional[str] = None
        author_login: Optional[str] = None
        committer_name: Optional[str] = None
        committer_email: Optional[str] = None
        committer_date: Optional[str] = None
        committer_login: Optional[str] = None
        url: Optional[str] = None
        html_url: Optional[str] = None
        comment_count: Optional[int] = None
        verified: Optional[bool] = None
        parent_shas: Optional[list[str]] = None

    UNIQUE_FIELD = "sha"
    REQUIRED_FIELDS = ["repo_name", "sha"]

    @classmethod
    def get_available_fields(cls) -> list[str]:
        return [f.name for f in fields(cls.Commit)]

    @classmethod
    def get_field_mapping(cls) -> dict[str, str]:
        return {
            "repo_name": "repo_name",
            "sha": "sha",
            "node_id": "node_id",
            "message": "commit.message",
            "author_name": "commit.author.name",
            "author_email": "commit.author.email",
            "author_date": "commit.author.date",
            "author_login": "author.login",
            "committer_name": "commit.committer.name",
            "committer_email": "commit.committer.email",
            "committer_date": "commit.committer.date",
            "committer_login": "committer.login",
            "url": "url",
            "html_url": "html_url",
            "comment_count": "commit.comment_count",
            "verified": "commit.verification.verified",
            "parent_shas": "parents[*].sha",
        }

