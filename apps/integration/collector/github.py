from typing import Optional, Generator
from datetime import datetime
import logging
from .base import BaseCollector
from apps.core import send_request

logger = logging.getLogger(__name__)


class GitHubCommitCollector(BaseCollector):
    BASE_URL = "https://api.github.com/repos"
    PER_PAGE = 100

    def __init__(self, token: Optional[str] = None):
        self.token = token
        self.headers = {
            "Accept": "application/vnd.github+json",
        }
        if token:
            self.headers["Authorization"] = f"Bearer {token}"
            logger.info("GitHub collector initialized with authentication token")
        else:
            logger.info("GitHub collector initialized without token (anonymous mode)")

    def authenticate(self):
        pass

    def fetch(
        self,
        repo: str,
        since: Optional[datetime] = None,
        until: Optional[datetime] = None,
        branch: Optional[str] = None,
    ) -> Generator[list[dict], None, None]:
        url = f"{self.BASE_URL}/{repo}/commits"
        params = {"per_page": self.PER_PAGE}

        if since:
            params["since"] = since.isoformat()
        if until:
            params["until"] = until.isoformat()
        if branch:
            params["sha"] = branch

        logger.info(f"Starting to fetch commits from {repo}")
        page = 1
        total_commits = 0
        
        while True:
            params["page"] = page
            try:
                response = send_request(url, method="GET", headers=self.headers, params=params)

                if not response:
                    logger.error(f"No response received for {repo} page {page}")
                    break

                if response.status_code == 404:
                    logger.error(f"Repository not found: {repo}")
                    raise ValueError(f"Repository '{repo}' not found")
                elif response.status_code == 403:
                    logger.error(f"Rate limit exceeded or access forbidden for {repo}")
                    raise ValueError("GitHub API rate limit exceeded or access forbidden")
                elif response.status_code != 200:
                    logger.error(f"HTTP {response.status_code} for {repo} page {page}")
                    break

                commits = response.json()
                if not commits:
                    break

                for commit in commits:
                    commit["repo_name"] = repo

                total_commits += len(commits)
                logger.debug(f"Fetched page {page} with {len(commits)} commits from {repo}")
                yield commits
                page += 1
            except Exception as e:
                logger.exception(f"Error fetching commits from {repo} page {page}: {str(e)}")
                raise
        
        logger.info(f"Completed fetching {total_commits} commits from {repo} ({page-1} pages)")

    def fetch_all(
        self,
        repo: str,
        since: Optional[datetime] = None,
        until: Optional[datetime] = None,
        branch: Optional[str] = None,
    ) -> list[dict]:
        all_commits = []
        for batch in self.fetch(repo, since, until, branch):
            all_commits.extend(batch)
        return all_commits

    def normalize(self, data):
        return data