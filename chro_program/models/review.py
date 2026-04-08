"""Performance review data model."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class ReviewRating(Enum):
    EXCEPTIONAL = 5
    EXCEEDS_EXPECTATIONS = 4
    MEETS_EXPECTATIONS = 3
    NEEDS_IMPROVEMENT = 2
    UNSATISFACTORY = 1


@dataclass
class PerformanceReview:
    employee_id: str
    reviewer_id: str
    review_period_start: date
    review_period_end: date
    review_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    review_date: date = field(default_factory=date.today)
    overall_rating: Optional[ReviewRating] = None
    goals_met: list[str] = field(default_factory=list)
    goals_missed: list[str] = field(default_factory=list)
    strengths: list[str] = field(default_factory=list)
    areas_for_improvement: list[str] = field(default_factory=list)
    comments: str = ""
    employee_comments: str = ""
    is_finalized: bool = False

    def to_dict(self) -> dict:
        return {
            "review_id": self.review_id,
            "employee_id": self.employee_id,
            "reviewer_id": self.reviewer_id,
            "review_date": str(self.review_date),
            "review_period_start": str(self.review_period_start),
            "review_period_end": str(self.review_period_end),
            "overall_rating": self.overall_rating.value if self.overall_rating else None,
            "goals_met": self.goals_met,
            "goals_missed": self.goals_missed,
            "strengths": self.strengths,
            "areas_for_improvement": self.areas_for_improvement,
            "comments": self.comments,
            "employee_comments": self.employee_comments,
            "is_finalized": self.is_finalized,
        }

    @classmethod
    def from_dict(cls, data: dict) -> PerformanceReview:
        data = data.copy()
        if data.get("overall_rating") is not None:
            data["overall_rating"] = ReviewRating(data["overall_rating"])
        for date_field in ["review_date", "review_period_start", "review_period_end"]:
            if data.get(date_field) and isinstance(data[date_field], str):
                data[date_field] = date.fromisoformat(data[date_field])
        return cls(**data)
