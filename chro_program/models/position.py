"""Position data model."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field


@dataclass
class Position:
    title: str
    department_id: str
    position_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    description: str = ""
    min_salary: float = 0.0
    max_salary: float = 0.0
    is_open: bool = False

    def to_dict(self) -> dict:
        return {
            "position_id": self.position_id,
            "title": self.title,
            "department_id": self.department_id,
            "description": self.description,
            "min_salary": self.min_salary,
            "max_salary": self.max_salary,
            "is_open": self.is_open,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Position:
        return cls(**data)
