"""Recruitment tracking module."""

from __future__ import annotations

from datetime import date

from chro_program.models.candidate import Candidate, CandidateStatus
from chro_program.utils.storage import Storage


class RecruitmentManager:
    """Manages candidate tracking and hiring pipeline."""

    COLLECTION = "candidates"

    def __init__(self, storage: Storage):
        self.storage = storage

    def add_candidate(self, candidate: Candidate) -> str:
        self.storage.add(self.COLLECTION, candidate.to_dict())
        return candidate.candidate_id

    def get_candidate(self, candidate_id: str) -> Candidate | None:
        data = self.storage.find(self.COLLECTION, "candidate_id", candidate_id)
        return Candidate.from_dict(data) if data else None

    def update_candidate_status(self, candidate_id: str, status: CandidateStatus) -> bool:
        return self.storage.update(self.COLLECTION, "candidate_id", candidate_id, {"status": status.value})

    def add_interview_note(self, candidate_id: str, note: str) -> bool:
        candidate = self.get_candidate(candidate_id)
        if not candidate:
            return False
        candidate.interview_notes.append(note)
        return self.storage.update(
            self.COLLECTION, "candidate_id", candidate_id,
            {"interview_notes": candidate.interview_notes},
        )

    def rate_candidate(self, candidate_id: str, rating: int) -> bool:
        if not 1 <= rating <= 5:
            return False
        return self.storage.update(self.COLLECTION, "candidate_id", candidate_id, {"rating": rating})

    def list_candidates(self, position_id: str | None = None, status: CandidateStatus | None = None) -> list[Candidate]:
        filters = {}
        if position_id:
            filters["position_id"] = position_id
        if status:
            filters["status"] = status.value
        data = self.storage.find_all(self.COLLECTION, **filters)
        return [Candidate.from_dict(d) for d in data]

    def get_pipeline_summary(self) -> dict[str, int]:
        all_candidates = self.storage.load(self.COLLECTION)
        summary: dict[str, int] = {}
        for c in all_candidates:
            status = c.get("status", "unknown")
            summary[status] = summary.get(status, 0) + 1
        return summary


def run_recruitment_menu(manager: RecruitmentManager, positions: dict[str, str]) -> None:
    """Interactive CLI menu for recruitment tracking."""
    while True:
        print("\n--- Recruitment Tracking ---")
        print("1. Add Candidate")
        print("2. View Candidate")
        print("3. Update Candidate Status")
        print("4. Add Interview Note")
        print("5. Rate Candidate")
        print("6. List Candidates")
        print("7. Pipeline Summary")
        print("8. Back to Main Menu")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            print("\n-- Add New Candidate --")
            first = input("First name: ").strip()
            last = input("Last name: ").strip()
            email = input("Email: ").strip()
            phone = input("Phone: ").strip()

            if positions:
                print("Open positions:")
                for pid, ptitle in positions.items():
                    print(f"  {pid}: {ptitle}")
            pos_id = input("Position ID: ").strip()
            resume = input("Resume summary: ").strip()

            candidate = Candidate(
                first_name=first,
                last_name=last,
                email=email,
                phone=phone,
                position_id=pos_id,
                resume_summary=resume,
            )
            cid = manager.add_candidate(candidate)
            print(f"Candidate added with ID: {cid}")

        elif choice == "2":
            cid = input("Candidate ID: ").strip()
            c = manager.get_candidate(cid)
            if c:
                print(f"\n  Name: {c.full_name}")
                print(f"  Email: {c.email}")
                print(f"  Position: {positions.get(c.position_id, c.position_id)}")
                print(f"  Status: {c.status.value}")
                print(f"  Applied: {c.application_date}")
                print(f"  Rating: {c.rating or 'N/A'}")
                if c.interview_notes:
                    print("  Interview Notes:")
                    for i, note in enumerate(c.interview_notes, 1):
                        print(f"    {i}. {note}")
            else:
                print("Candidate not found.")

        elif choice == "3":
            cid = input("Candidate ID: ").strip()
            print("Statuses: applied, screening, interviewing, offer_extended, hired, rejected, withdrawn")
            new_status = input("New status: ").strip()
            try:
                status = CandidateStatus(new_status)
                if manager.update_candidate_status(cid, status):
                    print("Status updated.")
                else:
                    print("Candidate not found.")
            except ValueError:
                print("Invalid status.")

        elif choice == "4":
            cid = input("Candidate ID: ").strip()
            note = input("Interview note: ").strip()
            if manager.add_interview_note(cid, note):
                print("Note added.")
            else:
                print("Candidate not found.")

        elif choice == "5":
            cid = input("Candidate ID: ").strip()
            try:
                rating = int(input("Rating (1-5): ").strip())
                if manager.rate_candidate(cid, rating):
                    print("Rating recorded.")
                else:
                    print("Invalid rating or candidate not found.")
            except ValueError:
                print("Invalid rating.")

        elif choice == "6":
            candidates = manager.list_candidates()
            if candidates:
                for c in candidates:
                    print(f"  [{c.candidate_id}] {c.full_name} - {positions.get(c.position_id, c.position_id)} ({c.status.value})")
            else:
                print("No candidates found.")

        elif choice == "7":
            summary = manager.get_pipeline_summary()
            print("\n-- Recruitment Pipeline --")
            for status, count in sorted(summary.items()):
                print(f"  {status}: {count}")
            total = sum(summary.values())
            print(f"  Total: {total}")

        elif choice == "8":
            break
