"""JSON-based data storage for the CHRO program."""

from __future__ import annotations

import json
import os
from typing import Any

DEFAULT_DATA_DIR = os.path.join(os.path.expanduser("~"), ".chro_data")


class Storage:
    """Simple JSON file storage for HR data."""

    def __init__(self, data_dir: str = DEFAULT_DATA_DIR):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

    def _file_path(self, collection: str) -> str:
        return os.path.join(self.data_dir, f"{collection}.json")

    def load(self, collection: str) -> list[dict[str, Any]]:
        path = self._file_path(collection)
        if not os.path.exists(path):
            return []
        with open(path, "r") as f:
            return json.load(f)

    def save(self, collection: str, data: list[dict[str, Any]]) -> None:
        path = self._file_path(collection)
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    def add(self, collection: str, item: dict[str, Any]) -> None:
        data = self.load(collection)
        data.append(item)
        self.save(collection, data)

    def update(self, collection: str, key_field: str, key_value: str, updates: dict[str, Any]) -> bool:
        data = self.load(collection)
        for item in data:
            if item.get(key_field) == key_value:
                item.update(updates)
                self.save(collection, data)
                return True
        return False

    def delete(self, collection: str, key_field: str, key_value: str) -> bool:
        data = self.load(collection)
        new_data = [item for item in data if item.get(key_field) != key_value]
        if len(new_data) < len(data):
            self.save(collection, new_data)
            return True
        return False

    def find(self, collection: str, key_field: str, key_value: str) -> dict[str, Any] | None:
        data = self.load(collection)
        for item in data:
            if item.get(key_field) == key_value:
                return item
        return None

    def find_all(self, collection: str, **filters: Any) -> list[dict[str, Any]]:
        data = self.load(collection)
        if not filters:
            return data
        results = []
        for item in data:
            if all(item.get(k) == v for k, v in filters.items()):
                results.append(item)
        return results
