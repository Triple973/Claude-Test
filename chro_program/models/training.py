"""Training and development data models."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class TrainingStatus(Enum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class EnrollmentStatus(Enum):
    ENROLLED = "enrolled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    DROPPED = "dropped"


@dataclass
class TrainingProgram:
    name: str
    description: str
    program_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    max_participants: int = 0
    status: TrainingStatus = TrainingStatus.PLANNED
    required_for_departments: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "program_id": self.program_id,
            "name": self.name,
            "description": self.description,
            "start_date": str(self.start_date) if self.start_date else None,
            "end_date": str(self.end_date) if self.end_date else None,
            "max_participants": self.max_participants,
            "status": self.status.value,
            "required_for_departments": self.required_for_departments,
        }

    @classmethod
    def from_dict(cls, data: dict) -> TrainingProgram:
        data = data.copy()
        data["status"] = TrainingStatus(data.get("status", "planned"))
        for date_field in ["start_date", "end_date"]:
            if data.get(date_field) and isinstance(data[date_field], str):
                data[date_field] = date.fromisoformat(data[date_field])
        return cls(**data)


@dataclass
class Enrollment:
    employee_id: str
    program_id: str
    enrollment_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    enrollment_date: date = field(default_factory=date.today)
    completion_date: Optional[date] = None
    status: EnrollmentStatus = EnrollmentStatus.ENROLLED
    score: Optional[float] = None

    def to_dict(self) -> dict:
        return {
            "enrollment_id": self.enrollment_id,
            "employee_id": self.employee_id,
            "program_id": self.program_id,
            "enrollment_date": str(self.enrollment_date),
            "completion_date": str(self.completion_date) if self.completion_date else None,
            "status": self.status.value,
            "score": self.score,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Enrollment:
        data = data.copy()
        data["status"] = EnrollmentStatus(data.get("status", "enrolled"))
        for date_field in ["enrollment_date", "completion_date"]:
            if data.get(date_field) and isinstance(data[date_field], str):
                data[date_field] = date.fromisoformat(data[date_field])
        return cls(**data)
