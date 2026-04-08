"""Employee management module."""

from __future__ import annotations

from datetime import date

from chro_program.models.employee import Employee, EmploymentStatus
from chro_program.utils.storage import Storage


class EmployeeManager:
    """Handles CRUD operations and queries for employees."""

    COLLECTION = "employees"

    def __init__(self, storage: Storage):
        self.storage = storage

    def add_employee(self, employee: Employee) -> str:
        self.storage.add(self.COLLECTION, employee.to_dict())
        return employee.employee_id

    def get_employee(self, employee_id: str) -> Employee | None:
        data = self.storage.find(self.COLLECTION, "employee_id", employee_id)
        return Employee.from_dict(data) if data else None

    def update_employee(self, employee_id: str, **updates) -> bool:
        if "status" in updates and isinstance(updates["status"], EmploymentStatus):
            updates["status"] = updates["status"].value
        return self.storage.update(self.COLLECTION, "employee_id", employee_id, updates)

    def terminate_employee(self, employee_id: str) -> bool:
        return self.update_employee(employee_id, status=EmploymentStatus.TERMINATED)

    def list_employees(self, department_id: str | None = None, status: EmploymentStatus | None = None) -> list[Employee]:
        filters = {}
        if department_id:
            filters["department_id"] = department_id
        if status:
            filters["status"] = status.value
        data = self.storage.find_all(self.COLLECTION, **filters)
        return [Employee.from_dict(d) for d in data]

    def search_employees(self, query: str) -> list[Employee]:
        all_employees = self.storage.load(self.COLLECTION)
        query_lower = query.lower()
        results = []
        for emp_data in all_employees:
            searchable = f"{emp_data.get('first_name', '')} {emp_data.get('last_name', '')} {emp_data.get('email', '')}".lower()
            if query_lower in searchable:
                results.append(Employee.from_dict(emp_data))
        return results

    def get_headcount(self) -> int:
        employees = self.storage.find_all(self.COLLECTION, status="active")
        return len(employees)

    def get_department_headcount(self) -> dict[str, int]:
        employees = self.storage.find_all(self.COLLECTION, status="active")
        counts: dict[str, int] = {}
        for emp in employees:
            dept = emp["department_id"]
            counts[dept] = counts.get(dept, 0) + 1
        return counts


def run_employee_menu(manager: EmployeeManager, departments: dict[str, str], positions: dict[str, str]) -> None:
    """Interactive CLI menu for employee management."""
    while True:
        print("\n--- Employee Management ---")
        print("1. Add Employee")
        print("2. View Employee")
        print("3. Update Employee")
        print("4. Search Employees")
        print("5. List All Employees")
        print("6. Terminate Employee")
        print("7. Back to Main Menu")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            print("\n-- Add New Employee --")
            first = input("First name: ").strip()
            last = input("Last name: ").strip()
            email = input("Email: ").strip()
            phone = input("Phone: ").strip()

            if departments:
                print("Departments:")
                for did, dname in departments.items():
                    print(f"  {did}: {dname}")
            dept_id = input("Department ID: ").strip()

            if positions:
                print("Positions:")
                for pid, ptitle in positions.items():
                    print(f"  {pid}: {ptitle}")
            pos_id = input("Position ID: ").strip()

            salary = float(input("Salary: ").strip() or "0")
            hire_date_str = input("Hire date (YYYY-MM-DD, blank for today): ").strip()
            hire_date = date.fromisoformat(hire_date_str) if hire_date_str else date.today()

            emp = Employee(
                first_name=first,
                last_name=last,
                email=email,
                phone=phone,
                department_id=dept_id,
                position_id=pos_id,
                salary=salary,
                hire_date=hire_date,
            )
            emp_id = manager.add_employee(emp)
            print(f"Employee added with ID: {emp_id}")

        elif choice == "2":
            emp_id = input("Employee ID: ").strip()
            emp = manager.get_employee(emp_id)
            if emp:
                print(f"\n  Name: {emp.full_name}")
                print(f"  Email: {emp.email}")
                print(f"  Phone: {emp.phone}")
                print(f"  Department: {departments.get(emp.department_id, emp.department_id)}")
                print(f"  Position: {positions.get(emp.position_id, emp.position_id)}")
                print(f"  Salary: ${emp.salary:,.2f}")
                print(f"  Hire Date: {emp.hire_date}")
                print(f"  Status: {emp.status.value}")
            else:
                print("Employee not found.")

        elif choice == "3":
            emp_id = input("Employee ID: ").strip()
            emp = manager.get_employee(emp_id)
            if not emp:
                print("Employee not found.")
                continue
            print(f"Updating {emp.full_name} (leave blank to keep current value)")
            email = input(f"  Email [{emp.email}]: ").strip()
            phone = input(f"  Phone [{emp.phone}]: ").strip()
            salary = input(f"  Salary [{emp.salary}]: ").strip()
            updates = {}
            if email:
                updates["email"] = email
            if phone:
                updates["phone"] = phone
            if salary:
                updates["salary"] = float(salary)
            if updates:
                manager.update_employee(emp_id, **updates)
                print("Employee updated.")
            else:
                print("No changes made.")

        elif choice == "4":
            query = input("Search (name or email): ").strip()
            results = manager.search_employees(query)
            if results:
                for emp in results:
                    print(f"  [{emp.employee_id}] {emp.full_name} - {emp.email} ({emp.status.value})")
            else:
                print("No employees found.")

        elif choice == "5":
            employees = manager.list_employees()
            if employees:
                print(f"\nTotal employees: {len(employees)}")
                for emp in employees:
                    print(f"  [{emp.employee_id}] {emp.full_name} - {departments.get(emp.department_id, emp.department_id)} ({emp.status.value})")
            else:
                print("No employees found.")

        elif choice == "6":
            emp_id = input("Employee ID to terminate: ").strip()
            confirm = input("Are you sure? (yes/no): ").strip().lower()
            if confirm == "yes":
                if manager.terminate_employee(emp_id):
                    print("Employee terminated.")
                else:
                    print("Employee not found.")

        elif choice == "7":
            break
