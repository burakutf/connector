from abc import ABC, abstractmethod
from typing import Any, Optional


class BaseMapper(ABC):
    @abstractmethod
    def map(self, data: list[dict], selected_fields: list[str]) -> list[dict]:
        raise NotImplementedError


class GitHubCommitMapper(BaseMapper):
    def __init__(self, field_mapping: dict[str, str]):
        self.field_mapping = field_mapping

    def _get_nested_value(self, data: dict, path: str) -> Any:
        if path.endswith("[*].sha"):
            list_key = path.replace("[*].sha", "")
            items = data.get(list_key, [])
            return [item.get("sha") for item in items if item.get("sha")]

        keys = path.split(".")
        value = data
        for key in keys:
            if value is None:
                return None
            value = value.get(key) if isinstance(value, dict) else None
        return value

    def map(self, data: list[dict], selected_fields: list[str]) -> list[dict]:
        result = []
        for item in data:
            mapped = {}
            for field in selected_fields:
                path = self.field_mapping.get(field)
                if path:
                    if field == "repo_name":
                        mapped[field] = item.get("repo_name")
                    else:
                        mapped[field] = self._get_nested_value(item, path)
            result.append(mapped)
        return result