from django.db import models


class ProviderChoices(models.TextChoices):
    GITHUB = 'github', 'GitHub'


class WriterChoices(models.TextChoices):
    JSON = 'json', 'JSON Writer'


class SyncLog(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    unique_id = models.CharField(max_length=100)
    provider = models.CharField(max_length=100, choices=ProviderChoices.choices)
    written_to = models.CharField(max_length=100, choices=WriterChoices.choices, null=True, blank=True)
    raw_data = models.JSONField(default=dict)

    class Meta:
        unique_together = ["unique_id", "provider"]

    def __str__(self):
        return f"{self.provider}:{self.unique_id}"

    @classmethod
    def get_synced_ids(cls, provider: str) -> set:
        """Get all synced IDs regardless of written status"""
        return set(
            cls.objects.filter(provider=provider)
            .values_list("unique_id", flat=True)
        )

    @classmethod
    def get_written_ids(cls, provider: str) -> set:
        """Get IDs that have been written to a writer"""
        return set(
            cls.objects.filter(provider=provider, written_to__isnull=False)
            .values_list("unique_id", flat=True)
        )

    @classmethod
    def mark_as_written(cls, provider: str, unique_ids: list, writer: str):
        cls.objects.filter(
            provider=provider,
            unique_id__in=unique_ids
        ).update(written_to=writer)