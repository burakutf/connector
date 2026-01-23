from django.db import models


class ProviderChoices(models.TextChoices):
    GITHUB = 'github', 'GitHub'

class WriterChoices(models.TextChoices):
    JSON = 'json', 'JSON Writer'
    # LOOKERSTUDIO = 'lookerstudio', 'Looker Studio Writer'  # Example additional writer
    # POSTGRESQL = 'postgresql', 'PostgreSQL Writer'  # Example additional writer
    # Add more writers as needed

class SyncLog(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    unique_id = models.CharField(max_length=100, unique=True)
    provider = models.CharField(max_length=100, choices=ProviderChoices.choices)
    data_is_written = models.CharField(max_length=100, choices=WriterChoices.choices, null=True, blank=True)
    details = models.TextField()

    def __str__(self):
        return f"SyncLog {self.id} - {self.unique_id} at {self.created_at}"