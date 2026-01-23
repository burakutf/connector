from .base import BaseCollector
from core import send_request

class GitHubCommitCollector(BaseCollector):
    def authenticate(self):
        # Implementation for GitHub authentication
        pass

    def fetch(self, repo):
        """"Fetch data from a GitHub repository.
        https://api.github.com/repos/felixxm/drf-nested-routers/commits
        """
        base_url = "https://api.github.com/repos"
        url = f"{base_url}/{repo}/commits"
        
        response = send_request("GET", url)

        return response.json()

    def normalize(self, data):
        # Implementation for normalizing GitHub data
        return data