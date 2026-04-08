"""Compensation and benefits management module."""

from __future__ import annotations

from chro_program.utils.storage import Storage

AVAILABLE_BENEFITS = [
    "Health Insurance",
    "Dental Insurance",
    "Vision Insurance",
    "401(k) Retirement Plan",
    "Life Insurance",
    "Disability Insurance",
    "Flexible Spending Account",
    "Paid Time Off",
    "Parental Leave",
    "Tuition Reimbursement",
]


class CompensationManager:
    """Manages salary adjustments and benefits enrollment."""

    EMPLOYEES_COLLECTION = "employees"

    def __init__(self, storage: Storage):
        self.storage = storage

    def get_salary(self, employee_id: str) -> float | None:
        emp = self.storage.find(self.EMPLOYEES_COLLECTION, "employee_id", employee_id)
        return emp["salary"] if emp else None

    def adjust_salary(self, employee_id: str, new_salary: float, reason: str = "") -> bool:
        emp = self.storage.find(self.EMPLOYEES_COLLECTION, "employee_id", employee_id)
        if not emp:
            return False

        # Record salary history
        history = self.storage.load("salary_history")
        history.append({
            "employee_id": employee_id,
            "old_salary": emp["salary"],
            "new_salary": new_salary,
            "reason": reason,
        })
        self.storage.save("salary_history", history)

        return self.storage.update(
            self.EMPLOYEES_COLLECTION, "employee_id", employee_id,
            {"salary": new_salary},
        )

    def give_raise(self, employee_id: str, percentage: float, reason: str = "") -> bool:
        current = self.get_salary(employee_id)
        if current is None:
            return False
        new_salary = round(current * (1 + percentage / 100), 2)
        return self.adjust_salary(employee_id, new_salary, reason)

    def enroll_benefit(self, employee_id: str, benefit: str) -> bool:
        emp = self.storage.find(self.EMPLOYEES_COLLECTION, "employee_id", employee_id)
        if not emp:
            return False
        benefits = emp.get("benefits_enrolled", [])
        if benefit in benefits:
            return False
        benefits.append(benefit)
        return self.storage.update(
            self.EMPLOYEES_COLLECTION, "employee_id", employee_id,
            {"benefits_enrolled": benefits},
        )

    def remove_benefit(self, employee_id: str, benefit: str) -> bool:
        emp = self.storage.find(self.EMPLOYEES_COLLECTION, "employee_id", employee_id)
        if not emp:
            return False
        benefits = emp.get("benefits_enrolled", [])
        if benefit not in benefits:
            return False
        benefits.remove(benefit)
        return self.storage.update(
            self.EMPLOYEES_COLLECTION, "employee_id", employee_id,
            {"benefits_enrolled": benefits},
        )

    def get_employee_benefits(self, employee_id: str) -> list[str]:
        emp = self.storage.find(self.EMPLOYEES_COLLECTION, "employee_id", employee_id)
        return emp.get("benefits_enrolled", []) if emp else []

    def get_salary_statistics(self) -> dict:
        employees = self.storage.find_all(self.EMPLOYEES_COLLECTION, status="active")
        if not employees:
            return {"count": 0, "min": 0, "max": 0, "average": 0, "total": 0}
        salaries = [e["salary"] for e in employees]
        return {
            "count": len(salaries),
            "min": min(salaries),
            "max": max(salaries),
            "average": round(sum(salaries) / len(salaries), 2),
            "total": sum(salaries),
        }


def run_compensation_menu(manager: CompensationManager, employee_names: dict[str, str]) -> None:
    """Interactive CLI menu for compensation and benefits."""
    while True:
        print("\n--- Compensation & Benefits ---")
        print("1. View Employee Salary")
        print("2. Adjust Salary")
        print("3. Give Raise (Percentage)")
        print("4. Enroll in Benefit")
        print("5. Remove Benefit")
        print("6. View Employee Benefits")
        print("7. Salary Statistics")
        print("8. Back to Main Menu")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            emp_id = input("Employee ID: ").strip()
            salary = manager.get_salary(emp_id)
            if salary is not None:
                name = employee_names.get(emp_id, emp_id)
                print(f"  {name}: ${salary:,.2f}")
            else:
                print("Employee not found.")

        elif choice == "2":
            emp_id = input("Employee ID: ").strip()
            current = manager.get_salary(emp_id)
            if current is None:
                print("Employee not found.")
                continue
            name = employee_names.get(emp_id, emp_id)
            print(f"  Current salary for {name}: ${current:,.2f}")
            try:
                new_salary = float(input("New salary: ").strip())
                reason = input("Reason: ").strip()
                if manager.adjust_salary(emp_id, new_salary, reason):
                    print(f"  Salary updated to ${new_salary:,.2f}")
                else:
                    print("Failed to update salary.")
            except ValueError:
                print("Invalid salary amount.")

        elif choice == "3":
            emp_id = input("Employee ID: ").strip()
            current = manager.get_salary(emp_id)
            if current is None:
                print("Employee not found.")
                continue
            name = employee_names.get(emp_id, emp_id)
            print(f"  Current salary for {name}: ${current:,.2f}")
            try:
                pct = float(input("Raise percentage: ").strip())
                reason = input("Reason: ").strip()
                if manager.give_raise(emp_id, pct, reason):
                    new_salary = round(current * (1 + pct / 100), 2)
                    print(f"  New salary: ${new_salary:,.2f} (+{pct}%)")
                else:
                    print("Failed to give raise.")
            except ValueError:
                print("Invalid percentage.")

        elif choice == "4":
            emp_id = input("Employee ID: ").strip()
            print("Available benefits:")
            for i, b in enumerate(AVAILABLE_BENEFITS, 1):
                print(f"  {i}. {b}")
            try:
                idx = int(input("Select benefit number: ").strip()) - 1
                benefit = AVAILABLE_BENEFITS[idx]
                if manager.enroll_benefit(emp_id, benefit):
                    print(f"  Enrolled in {benefit}.")
                else:
                    print("Already enrolled or employee not found.")
            except (ValueError, IndexError):
                print("Invalid selection.")

        elif choice == "5":
            emp_id = input("Employee ID: ").strip()
            benefits = manager.get_employee_benefits(emp_id)
            if not benefits:
                print("No benefits enrolled or employee not found.")
                continue
            print("Current benefits:")
            for i, b in enumerate(benefits, 1):
                print(f"  {i}. {b}")
            try:
                idx = int(input("Select benefit to remove: ").strip()) - 1
                benefit = benefits[idx]
                if manager.remove_benefit(emp_id, benefit):
                    print(f"  Removed {benefit}.")
                else:
                    print("Failed to remove benefit.")
            except (ValueError, IndexError):
                print("Invalid selection.")

        elif choice == "6":
            emp_id = input("Employee ID: ").strip()
            benefits = manager.get_employee_benefits(emp_id)
            name = employee_names.get(emp_id, emp_id)
            if benefits:
                print(f"\n  Benefits for {name}:")
                for b in benefits:
                    print(f"    - {b}")
            else:
                print("No benefits enrolled or employee not found.")

        elif choice == "7":
            stats = manager.get_salary_statistics()
            print("\n-- Salary Statistics --")
            print(f"  Active Employees: {stats['count']}")
            print(f"  Min Salary: ${stats['min']:,.2f}")
            print(f"  Max Salary: ${stats['max']:,.2f}")
            print(f"  Average Salary: ${stats['average']:,.2f}")
            print(f"  Total Payroll: ${stats['total']:,.2f}")

        elif choice == "8":
            break
