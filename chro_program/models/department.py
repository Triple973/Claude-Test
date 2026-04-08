"""Department data model."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Department:
    name: str
    department_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    description: str = ""
    manager_id: Optional[str] = None
    budget: float = 0.0

    def to_dict(self) -> dict:
        return {
            "department_id": self.department_id,
            "name": self.name,
            "description": self.description,
            "manager_id": self.manager_id,
            "budget": self.budget,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Department:
        return cls(**data)
