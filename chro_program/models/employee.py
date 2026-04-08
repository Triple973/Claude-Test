"""Employee data model."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class EmploymentStatus(Enum):
    ACTIVE = "active"
    ON_LEAVE = "on_leave"
    TERMINATED = "terminated"
    RETIRED = "retired"


@dataclass
class Employee:
    first_name: str
    last_name: str
    email: str
    department_id: str
    position_id: str
    hire_date: date
    salary: float
    employee_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    phone: str = ""
    address: str = ""
    date_of_birth: Optional[date] = None
    status: EmploymentStatus = EmploymentStatus.ACTIVE
    manager_id: Optional[str] = None
    benefits_enrolled: list[str] = field(default_factory=list)
    certifications: list[str] = field(default_factory=list)

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def to_dict(self) -> dict:
        return {
            "employee_id": self.employee_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "date_of_birth": str(self.date_of_birth) if self.date_of_birth else None,
            "department_id": self.department_id,
            "position_id": self.position_id,
            "hire_date": str(self.hire_date),
            "salary": self.salary,
            "status": self.status.value,
            "manager_id": self.manager_id,
            "benefits_enrolled": self.benefits_enrolled,
            "certifications": self.certifications,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Employee:
        data = data.copy()
        data["status"] = EmploymentStatus(data.get("status", "active"))
        if data.get("hire_date") and isinstance(data["hire_date"], str):
            data["hire_date"] = date.fromisoformat(data["hire_date"])
        if data.get("date_of_birth") and isinstance(data["date_of_birth"], str):
            data["date_of_birth"] = date.fromisoformat(data["date_of_birth"])
        return cls(**data)
