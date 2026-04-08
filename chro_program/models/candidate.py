"""Candidate data model for recruitment tracking."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class CandidateStatus(Enum):
    APPLIED = "applied"
    SCREENING = "screening"
    INTERVIEWING = "interviewing"
    OFFER_EXTENDED = "offer_extended"
    HIRED = "hired"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


@dataclass
class Candidate:
    first_name: str
    last_name: str
    email: str
    position_id: str
    candidate_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    phone: str = ""
    resume_summary: str = ""
    application_date: date = field(default_factory=date.today)
    status: CandidateStatus = CandidateStatus.APPLIED
    interview_notes: list[str] = field(default_factory=list)
    rating: Optional[int] = None

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def to_dict(self) -> dict:
        return {
            "candidate_id": self.candidate_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "phone": self.phone,
            "position_id": self.position_id,
            "resume_summary": self.resume_summary,
            "application_date": str(self.application_date),
            "status": self.status.value,
            "interview_notes": self.interview_notes,
            "rating": self.rating,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Candidate:
        data = data.copy()
        data["status"] = CandidateStatus(data.get("status", "applied"))
        if data.get("application_date") and isinstance(data["application_date"], str):
            data["application_date"] = date.fromisoformat(data["application_date"])
        return cls(**data)
