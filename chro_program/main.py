"""CHRO Program - Main CLI entry point."""

from __future__ import annotations

from datetime import date

from chro_program.models.department import Department
from chro_program.models.position import Position
from chro_program.modules.analytics import HRAnalytics, run_analytics_menu
from chro_program.modules.compensation import CompensationManager, run_compensation_menu
from chro_program.modules.employee_management import EmployeeManager, run_employee_menu
from chro_program.modules.performance import PerformanceManager, run_performance_menu
from chro_program.modules.recruitment import RecruitmentManager, run_recruitment_menu
from chro_program.modules.training import TrainingManager, run_training_menu
from chro_program.utils.storage import Storage


class CHROProgram:
    """Main application orchestrator."""

    def __init__(self, data_dir: str | None = None):
        self.storage = Storage(data_dir) if data_dir else Storage()
        self.employee_mgr = EmployeeManager(self.storage)
        self.recruitment_mgr = RecruitmentManager(self.storage)
        self.performance_mgr = PerformanceManager(self.storage)
        self.compensation_mgr = CompensationManager(self.storage)
        self.training_mgr = TrainingManager(self.storage)
        self.analytics = HRAnalytics(self.storage)

    def _load_departments(self) -> dict[str, str]:
        data = self.storage.load("departments")
        return {d["department_id"]: d["name"] for d in data}

    def _load_positions(self) -> dict[str, str]:
        data = self.storage.load("positions")
        return {p["position_id"]: p["title"] for p in data}

    def _load_employee_names(self) -> dict[str, str]:
        data = self.storage.load("employees")
        return {e["employee_id"]: f"{e['first_name']} {e['last_name']}" for e in data}

    def manage_departments(self) -> None:
        """Department management sub-menu."""
        while True:
            print("\n--- Department Management ---")
            print("1. Add Department")
            print("2. List Departments")
            print("3. Back")

            choice = input("\nSelect option: ").strip()

            if choice == "1":
                name = input("Department name: ").strip()
                desc = input("Description: ").strip()
                budget = input("Budget: ").strip()
                dept = Department(
                    name=name,
                    description=desc,
                    budget=float(budget) if budget else 0.0,
                )
                self.storage.add("departments", dept.to_dict())
                print(f"Department '{name}' added with ID: {dept.department_id}")

            elif choice == "2":
                depts = self.storage.load("departments")
                if depts:
                    for d in depts:
                        print(f"  [{d['department_id']}] {d['name']} - Budget: ${d.get('budget', 0):,.2f}")
                else:
                    print("No departments found.")

            elif choice == "3":
                break

    def manage_positions(self) -> None:
        """Position management sub-menu."""
        departments = self._load_departments()
        while True:
            print("\n--- Position Management ---")
            print("1. Add Position")
            print("2. List Positions")
            print("3. Back")

            choice = input("\nSelect option: ").strip()

            if choice == "1":
                title = input("Position title: ").strip()
                desc = input("Description: ").strip()
                if departments:
                    print("Departments:")
                    for did, dname in departments.items():
                        print(f"  {did}: {dname}")
                dept_id = input("Department ID: ").strip()
                min_sal = input("Min salary: ").strip()
                max_sal = input("Max salary: ").strip()
                is_open = input("Is open? (yes/no): ").strip().lower() == "yes"

                pos = Position(
                    title=title,
                    description=desc,
                    department_id=dept_id,
                    min_salary=float(min_sal) if min_sal else 0.0,
                    max_salary=float(max_sal) if max_sal else 0.0,
                    is_open=is_open,
                )
                self.storage.add("positions", pos.to_dict())
                print(f"Position '{title}' added with ID: {pos.position_id}")

            elif choice == "2":
                positions = self.storage.load("positions")
                if positions:
                    for p in positions:
                        dept_name = departments.get(p["department_id"], p["department_id"])
                        status = "Open" if p.get("is_open") else "Closed"
                        print(f"  [{p['position_id']}] {p['title']} ({dept_name}) - {status}")
                else:
                    print("No positions found.")

            elif choice == "3":
                break

    def run(self) -> None:
        """Run the main program loop."""
        print("=" * 50)
        print("  CHRO Program - HR Management System")
        print("  Chief Human Resources Officer Suite")
        print("=" * 50)

        while True:
            departments = self._load_departments()
            positions = self._load_positions()
            employee_names = self._load_employee_names()

            print("\n===== Main Menu =====")
            print("1. Employee Management")
            print("2. Recruitment Tracking")
            print("3. Performance Reviews")
            print("4. Compensation & Benefits")
            print("5. Training & Development")
            print("6. HR Analytics & Reports")
            print("7. Manage Departments")
            print("8. Manage Positions")
            print("9. Exit")

            choice = input("\nSelect module: ").strip()

            if choice == "1":
                run_employee_menu(self.employee_mgr, departments, positions)
            elif choice == "2":
                run_recruitment_menu(self.recruitment_mgr, positions)
            elif choice == "3":
                run_performance_menu(self.performance_mgr, employee_names)
            elif choice == "4":
                run_compensation_menu(self.compensation_mgr, employee_names)
            elif choice == "5":
                run_training_menu(self.training_mgr, employee_names)
            elif choice == "6":
                run_analytics_menu(self.analytics, departments)
            elif choice == "7":
                self.manage_departments()
            elif choice == "8":
                self.manage_positions()
            elif choice == "9":
                print("\nGoodbye!")
                break
            else:
                print("Invalid option. Please try again.")


def main():
    import sys
    # If any arguments are passed (beyond the script name), use the CLI mode
    if len(sys.argv) > 1:
        from chro_program.cli import run_cli
        sys.exit(run_cli())
    else:
        program = CHROProgram()
        program.run()


if __name__ == "__main__":
    main()
