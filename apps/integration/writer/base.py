from abc import ABC, abstractmethod
import json
import os
from datetime import datetime


class BaseWriter(ABC):
    @abstractmethod
    def write(self, data: list[dict], filename: str) -> str:
        raise NotImplementedError


class JSONWriter(BaseWriter):
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def write(self, data: list[dict], filename: str = None) -> str:
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"commits_{timestamp}.json"

        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return filepath