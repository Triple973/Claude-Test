"""Performance review module."""

from __future__ import annotations

from datetime import date

from chro_program.models.review import PerformanceReview, ReviewRating
from chro_program.utils.storage import Storage


class PerformanceManager:
    """Manages employee performance reviews."""

    COLLECTION = "reviews"

    def __init__(self, storage: Storage):
        self.storage = storage

    def create_review(self, review: PerformanceReview) -> str:
        self.storage.add(self.COLLECTION, review.to_dict())
        return review.review_id

    def get_review(self, review_id: str) -> PerformanceReview | None:
        data = self.storage.find(self.COLLECTION, "review_id", review_id)
        return PerformanceReview.from_dict(data) if data else None

    def get_employee_reviews(self, employee_id: str) -> list[PerformanceReview]:
        data = self.storage.find_all(self.COLLECTION, employee_id=employee_id)
        return [PerformanceReview.from_dict(d) for d in data]

    def finalize_review(self, review_id: str, rating: ReviewRating) -> bool:
        return self.storage.update(
            self.COLLECTION, "review_id", review_id,
            {"overall_rating": rating.value, "is_finalized": True},
        )

    def update_review(self, review_id: str, **updates) -> bool:
        return self.storage.update(self.COLLECTION, "review_id", review_id, updates)

    def get_average_rating(self) -> float | None:
        reviews = self.storage.find_all(self.COLLECTION, is_finalized=True)
        ratings = [r["overall_rating"] for r in reviews if r.get("overall_rating")]
        return sum(ratings) / len(ratings) if ratings else None

    def get_rating_distribution(self) -> dict[str, int]:
        reviews = self.storage.find_all(self.COLLECTION, is_finalized=True)
        dist: dict[str, int] = {}
        for r in reviews:
            if r.get("overall_rating"):
                rating_name = ReviewRating(r["overall_rating"]).name
                dist[rating_name] = dist.get(rating_name, 0) + 1
        return dist


RATING_NAMES = {
    "1": ReviewRating.UNSATISFACTORY,
    "2": ReviewRating.NEEDS_IMPROVEMENT,
    "3": ReviewRating.MEETS_EXPECTATIONS,
    "4": ReviewRating.EXCEEDS_EXPECTATIONS,
    "5": ReviewRating.EXCEPTIONAL,
}


def run_performance_menu(manager: PerformanceManager, employee_names: dict[str, str]) -> None:
    """Interactive CLI menu for performance reviews."""
    while True:
        print("\n--- Performance Reviews ---")
        print("1. Create Review")
        print("2. View Review")
        print("3. View Employee Reviews")
        print("4. Finalize Review")
        print("5. Rating Distribution")
        print("6. Back to Main Menu")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            print("\n-- Create Performance Review --")
            emp_id = input("Employee ID: ").strip()
            reviewer_id = input("Reviewer ID: ").strip()
            start_str = input("Review period start (YYYY-MM-DD): ").strip()
            end_str = input("Review period end (YYYY-MM-DD): ").strip()

            try:
                period_start = date.fromisoformat(start_str)
                period_end = date.fromisoformat(end_str)
            except ValueError:
                print("Invalid date format.")
                continue

            goals_met = input("Goals met (comma-separated): ").strip()
            goals_missed = input("Goals missed (comma-separated): ").strip()
            strengths = input("Strengths (comma-separated): ").strip()
            improvements = input("Areas for improvement (comma-separated): ").strip()
            comments = input("Reviewer comments: ").strip()

            review = PerformanceReview(
                employee_id=emp_id,
                reviewer_id=reviewer_id,
                review_period_start=period_start,
                review_period_end=period_end,
                goals_met=[g.strip() for g in goals_met.split(",") if g.strip()],
                goals_missed=[g.strip() for g in goals_missed.split(",") if g.strip()],
                strengths=[s.strip() for s in strengths.split(",") if s.strip()],
                areas_for_improvement=[a.strip() for a in improvements.split(",") if a.strip()],
                comments=comments,
            )
            rid = manager.create_review(review)
            print(f"Review created with ID: {rid}")

        elif choice == "2":
            rid = input("Review ID: ").strip()
            r = manager.get_review(rid)
            if r:
                emp_name = employee_names.get(r.employee_id, r.employee_id)
                reviewer_name = employee_names.get(r.reviewer_id, r.reviewer_id)
                print(f"\n  Employee: {emp_name}")
                print(f"  Reviewer: {reviewer_name}")
                print(f"  Period: {r.review_period_start} to {r.review_period_end}")
                print(f"  Rating: {r.overall_rating.name if r.overall_rating else 'Pending'}")
                print(f"  Finalized: {'Yes' if r.is_finalized else 'No'}")
                if r.goals_met:
                    print(f"  Goals Met: {', '.join(r.goals_met)}")
                if r.goals_missed:
                    print(f"  Goals Missed: {', '.join(r.goals_missed)}")
                if r.strengths:
                    print(f"  Strengths: {', '.join(r.strengths)}")
                if r.areas_for_improvement:
                    print(f"  Areas for Improvement: {', '.join(r.areas_for_improvement)}")
                if r.comments:
                    print(f"  Comments: {r.comments}")
            else:
                print("Review not found.")

        elif choice == "3":
            emp_id = input("Employee ID: ").strip()
            reviews = manager.get_employee_reviews(emp_id)
            emp_name = employee_names.get(emp_id, emp_id)
            if reviews:
                print(f"\nReviews for {emp_name}:")
                for r in reviews:
                    rating = r.overall_rating.name if r.overall_rating else "Pending"
                    print(f"  [{r.review_id}] {r.review_period_start} to {r.review_period_end} - {rating}")
            else:
                print("No reviews found.")

        elif choice == "4":
            rid = input("Review ID: ").strip()
            print("Ratings: 1=Unsatisfactory, 2=Needs Improvement, 3=Meets Expectations, 4=Exceeds Expectations, 5=Exceptional")
            rating_input = input("Rating (1-5): ").strip()
            rating = RATING_NAMES.get(rating_input)
            if rating:
                if manager.finalize_review(rid, rating):
                    print("Review finalized.")
                else:
                    print("Review not found.")
            else:
                print("Invalid rating.")

        elif choice == "5":
            dist = manager.get_rating_distribution()
            avg = manager.get_average_rating()
            print("\n-- Rating Distribution --")
            for rating_name, count in sorted(dist.items()):
                print(f"  {rating_name}: {count}")
            if avg:
                print(f"  Average Rating: {avg:.2f}")
            else:
                print("  No finalized reviews yet.")

        elif choice == "6":
            break
