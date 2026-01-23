from datetime import datetime
from typing import Optional
import logging

from apps.core.models import SyncLog, ProviderChoices, WriterChoices
from .collector.github import GitHubCommitCollector
from .mapper.base import GitHubCommitMapper
from .writer.base import JSONWriter
from .schemas.github import GitHubCommitSchema

logger = logging.getLogger(__name__)


class GitHubCommitPipeline:
    def __init__(self, token: Optional[str] = None):
        self.collector = GitHubCommitCollector(token=token)
        self.schema = GitHubCommitSchema
        self.mapper = GitHubCommitMapper(self.schema.get_field_mapping())
        self.writer = JSONWriter()
        self.provider = ProviderChoices.GITHUB

    def get_available_fields(self) -> list[str]:
        return self.schema.get_available_fields()

    def extract(
        self,
        repo_name: str,
        since: Optional[datetime] = None,
        until: Optional[datetime] = None,
        branch: Optional[str] = None,
    ) -> list[dict]:
        return self.collector.fetch_all(repo_name, since, until, branch)

    def transform(
        self,
        raw_data: list[dict],
        selected_fields: list[str],
    ) -> list[dict]:
        fields_to_map = list(set(selected_fields + self.schema.REQUIRED_FIELDS))
        return self.mapper.map(raw_data, fields_to_map)

    def filter_new_records(
        self,
        data: list[dict],
    ) -> tuple[list[dict], list[dict]]:
        """Filter records by whether they've been written before"""
        written_ids = SyncLog.get_written_ids(self.provider)
        unique_field = self.schema.UNIQUE_FIELD

        new_records = []
        existing_records = []

        for item in data:
            unique_id = item.get(unique_field)
            if unique_id in written_ids:
                existing_records.append(item)
            else:
                new_records.append(item)

        return new_records, existing_records

    def sync_to_log(self, raw_data: list[dict]):
        unique_field = self.schema.UNIQUE_FIELD
        synced_ids = SyncLog.get_synced_ids(self.provider)

        logs_to_create = []
        for item in raw_data:
            unique_id = item.get(unique_field)
            if unique_id and unique_id not in synced_ids:
                logs_to_create.append(
                    SyncLog(
                        unique_id=unique_id,
                        provider=self.provider,
                        raw_data=item,
                    )
                )

        if logs_to_create:
            SyncLog.objects.bulk_create(logs_to_create, ignore_conflicts=True)

        return len(logs_to_create)

    def load(
        self,
        data: list[dict],
        filename: Optional[str] = None,
    ) -> str:
        filepath = self.writer.write(data, filename)

        unique_field = self.schema.UNIQUE_FIELD
        unique_ids = [item.get(unique_field) for item in data if item.get(unique_field)]
        SyncLog.mark_as_written(self.provider, unique_ids, WriterChoices.JSON)

        return filepath

    def run(
        self,
        repo_name: str,
        selected_fields: Optional[list[str]] = None,
        since: Optional[datetime] = None,
        until: Optional[datetime] = None,
        branch: Optional[str] = None,
        only_new: bool = True,
        exclude_ids: Optional[list[str]] = None,
        filename: Optional[str] = None,
    ) -> dict:
        logger.info(f"Starting pipeline for repo: {repo_name}")
        
        if not selected_fields:
            selected_fields = self.get_available_fields()

        try:
            raw_data = self.extract(repo_name, since, until, branch)
            logger.info(f"Extracted {len(raw_data)} commits")
            
            synced_count = self.sync_to_log(raw_data)
            logger.info(f"Synced {synced_count} new commits to log")
            
            transformed_data = self.transform(raw_data, selected_fields)
            logger.info(f"Transformed {len(transformed_data)} records")

            if only_new:
                new_records, existing_records = self.filter_new_records(transformed_data)
                data_to_write = new_records
                logger.info(f"Filtered: {len(new_records)} new, {len(existing_records)} existing")
            else:
                data_to_write = transformed_data
                existing_records = []

            if exclude_ids:
                unique_field = self.schema.UNIQUE_FIELD
                original_count = len(data_to_write)
                data_to_write = [
                    item for item in data_to_write
                    if item.get(unique_field) not in exclude_ids
                ]
                logger.info(f"Excluded {original_count - len(data_to_write)} records")

            filepath = None
            if data_to_write:
                filepath = self.load(data_to_write, filename)
                logger.info(f"Written {len(data_to_write)} records to {filepath}")
            else:
                logger.info("No data to write")

            result = {
                "total_fetched": len(raw_data),
                "new_synced": synced_count,
                "written_count": len(data_to_write),
                "skipped_existing": len(existing_records),
                "filepath": filepath,
            }
            logger.info(f"Pipeline completed: {result}")
            return result
        except Exception as e:
            logger.exception(f"Pipeline failed for {repo_name}: {str(e)}")
            raise
