"""Training and development module."""

from __future__ import annotations

from datetime import date

from chro_program.models.training import (
    Enrollment,
    EnrollmentStatus,
    TrainingProgram,
    TrainingStatus,
)
from chro_program.utils.storage import Storage


class TrainingManager:
    """Manages training programs and employee enrollments."""

    PROGRAMS_COLLECTION = "training_programs"
    ENROLLMENTS_COLLECTION = "enrollments"

    def __init__(self, storage: Storage):
        self.storage = storage

    def create_program(self, program: TrainingProgram) -> str:
        self.storage.add(self.PROGRAMS_COLLECTION, program.to_dict())
        return program.program_id

    def get_program(self, program_id: str) -> TrainingProgram | None:
        data = self.storage.find(self.PROGRAMS_COLLECTION, "program_id", program_id)
        return TrainingProgram.from_dict(data) if data else None

    def list_programs(self, status: TrainingStatus | None = None) -> list[TrainingProgram]:
        filters = {}
        if status:
            filters["status"] = status.value
        data = self.storage.find_all(self.PROGRAMS_COLLECTION, **filters)
        return [TrainingProgram.from_dict(d) for d in data]

    def update_program_status(self, program_id: str, status: TrainingStatus) -> bool:
        return self.storage.update(
            self.PROGRAMS_COLLECTION, "program_id", program_id,
            {"status": status.value},
        )

    def enroll_employee(self, employee_id: str, program_id: str) -> str | None:
        program = self.get_program(program_id)
        if not program:
            return None
        if program.max_participants > 0:
            current = self.storage.find_all(self.ENROLLMENTS_COLLECTION, program_id=program_id)
            active = [e for e in current if e["status"] in ("enrolled", "in_progress")]
            if len(active) >= program.max_participants:
                return None

        enrollment = Enrollment(employee_id=employee_id, program_id=program_id)
        self.storage.add(self.ENROLLMENTS_COLLECTION, enrollment.to_dict())
        return enrollment.enrollment_id

    def complete_enrollment(self, enrollment_id: str, score: float | None = None) -> bool:
        updates: dict = {
            "status": EnrollmentStatus.COMPLETED.value,
            "completion_date": str(date.today()),
        }
        if score is not None:
            updates["score"] = score
        return self.storage.update(self.ENROLLMENTS_COLLECTION, "enrollment_id", enrollment_id, updates)

    def get_employee_enrollments(self, employee_id: str) -> list[Enrollment]:
        data = self.storage.find_all(self.ENROLLMENTS_COLLECTION, employee_id=employee_id)
        return [Enrollment.from_dict(d) for d in data]

    def get_program_enrollments(self, program_id: str) -> list[Enrollment]:
        data = self.storage.find_all(self.ENROLLMENTS_COLLECTION, program_id=program_id)
        return [Enrollment.from_dict(d) for d in data]


def run_training_menu(manager: TrainingManager, employee_names: dict[str, str]) -> None:
    """Interactive CLI menu for training and development."""
    while True:
        print("\n--- Training & Development ---")
        print("1. Create Training Program")
        print("2. View Training Program")
        print("3. List Training Programs")
        print("4. Enroll Employee")
        print("5. Complete Enrollment")
        print("6. View Employee Training History")
        print("7. View Program Participants")
        print("8. Back to Main Menu")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            print("\n-- Create Training Program --")
            name = input("Program name: ").strip()
            description = input("Description: ").strip()
            start_str = input("Start date (YYYY-MM-DD, blank for TBD): ").strip()
            end_str = input("End date (YYYY-MM-DD, blank for TBD): ").strip()
            max_p = input("Max participants (0 for unlimited): ").strip()

            start_date = date.fromisoformat(start_str) if start_str else None
            end_date = date.fromisoformat(end_str) if end_str else None

            program = TrainingProgram(
                name=name,
                description=description,
                start_date=start_date,
                end_date=end_date,
                max_participants=int(max_p) if max_p else 0,
            )
            pid = manager.create_program(program)
            print(f"Training program created with ID: {pid}")

        elif choice == "2":
            pid = input("Program ID: ").strip()
            p = manager.get_program(pid)
            if p:
                print(f"\n  Name: {p.name}")
                print(f"  Description: {p.description}")
                print(f"  Start: {p.start_date or 'TBD'}")
                print(f"  End: {p.end_date or 'TBD'}")
                print(f"  Max Participants: {p.max_participants or 'Unlimited'}")
                print(f"  Status: {p.status.value}")
                enrollments = manager.get_program_enrollments(pid)
                print(f"  Current Enrollments: {len(enrollments)}")
            else:
                print("Program not found.")

        elif choice == "3":
            programs = manager.list_programs()
            if programs:
                for p in programs:
                    print(f"  [{p.program_id}] {p.name} ({p.status.value})")
            else:
                print("No training programs found.")

        elif choice == "4":
            emp_id = input("Employee ID: ").strip()
            programs = manager.list_programs()
            if programs:
                print("Available programs:")
                for p in programs:
                    print(f"  [{p.program_id}] {p.name}")
            pid = input("Program ID: ").strip()
            eid = manager.enroll_employee(emp_id, pid)
            if eid:
                name = employee_names.get(emp_id, emp_id)
                print(f"  {name} enrolled. Enrollment ID: {eid}")
            else:
                print("Enrollment failed (program full or not found).")

        elif choice == "5":
            eid = input("Enrollment ID: ").strip()
            score_str = input("Score (blank to skip): ").strip()
            score = float(score_str) if score_str else None
            if manager.complete_enrollment(eid, score):
                print("Enrollment marked as completed.")
            else:
                print("Enrollment not found.")

        elif choice == "6":
            emp_id = input("Employee ID: ").strip()
            enrollments = manager.get_employee_enrollments(emp_id)
            name = employee_names.get(emp_id, emp_id)
            if enrollments:
                print(f"\nTraining history for {name}:")
                for e in enrollments:
                    program = manager.get_program(e.program_id)
                    p_name = program.name if program else e.program_id
                    print(f"  [{e.enrollment_id}] {p_name} - {e.status.value} (Score: {e.score or 'N/A'})")
            else:
                print("No training records found.")

        elif choice == "7":
            pid = input("Program ID: ").strip()
            enrollments = manager.get_program_enrollments(pid)
            program = manager.get_program(pid)
            if program:
                print(f"\nParticipants for {program.name}:")
                for e in enrollments:
                    name = employee_names.get(e.employee_id, e.employee_id)
                    print(f"  {name} - {e.status.value}")
            else:
                print("Program not found.")

        elif choice == "8":
            break
