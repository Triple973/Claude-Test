"""Tests for CHRO program data models."""

import unittest
from datetime import date

from chro_program.models.employee import Employee, EmploymentStatus
from chro_program.models.department import Department
from chro_program.models.position import Position
from chro_program.models.candidate import Candidate, CandidateStatus
from chro_program.models.review import PerformanceReview, ReviewRating
from chro_program.models.training import TrainingProgram, TrainingStatus, Enrollment


class TestEmployee(unittest.TestCase):
    def test_create_employee(self):
        emp = Employee(
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            department_id="dept1",
            position_id="pos1",
            hire_date=date(2024, 1, 15),
            salary=75000.0,
        )
        self.assertEqual(emp.full_name, "John Doe")
        self.assertEqual(emp.status, EmploymentStatus.ACTIVE)

    def test_employee_serialization(self):
        emp = Employee(
            first_name="Jane",
            last_name="Smith",
            email="jane@example.com",
            department_id="dept1",
            position_id="pos1",
            hire_date=date(2024, 3, 1),
            salary=85000.0,
            employee_id="test123",
        )
        data = emp.to_dict()
        restored = Employee.from_dict(data)
        self.assertEqual(restored.full_name, "Jane Smith")
        self.assertEqual(restored.salary, 85000.0)
        self.assertEqual(restored.employee_id, "test123")


class TestDepartment(unittest.TestCase):
    def test_create_department(self):
        dept = Department(name="Engineering", description="Software engineering team")
        self.assertEqual(dept.name, "Engineering")

    def test_department_serialization(self):
        dept = Department(name="HR", department_id="hr1", budget=500000.0)
        data = dept.to_dict()
        restored = Department.from_dict(data)
        self.assertEqual(restored.name, "HR")
        self.assertEqual(restored.budget, 500000.0)


class TestPosition(unittest.TestCase):
    def test_create_position(self):
        pos = Position(title="Software Engineer", department_id="eng1")
        self.assertEqual(pos.title, "Software Engineer")
        self.assertFalse(pos.is_open)

    def test_position_serialization(self):
        pos = Position(
            title="Manager",
            department_id="dept1",
            position_id="pos1",
            min_salary=80000,
            max_salary=120000,
            is_open=True,
        )
        data = pos.to_dict()
        restored = Position.from_dict(data)
        self.assertEqual(restored.title, "Manager")
        self.assertTrue(restored.is_open)


class TestCandidate(unittest.TestCase):
    def test_create_candidate(self):
        c = Candidate(
            first_name="Alice",
            last_name="Johnson",
            email="alice@example.com",
            position_id="pos1",
        )
        self.assertEqual(c.full_name, "Alice Johnson")
        self.assertEqual(c.status, CandidateStatus.APPLIED)

    def test_candidate_serialization(self):
        c = Candidate(
            first_name="Bob",
            last_name="Williams",
            email="bob@example.com",
            position_id="pos1",
            candidate_id="cand1",
            status=CandidateStatus.INTERVIEWING,
            rating=4,
        )
        data = c.to_dict()
        restored = Candidate.from_dict(data)
        self.assertEqual(restored.status, CandidateStatus.INTERVIEWING)
        self.assertEqual(restored.rating, 4)


class TestPerformanceReview(unittest.TestCase):
    def test_create_review(self):
        r = PerformanceReview(
            employee_id="emp1",
            reviewer_id="mgr1",
            review_period_start=date(2024, 1, 1),
            review_period_end=date(2024, 6, 30),
        )
        self.assertFalse(r.is_finalized)
        self.assertIsNone(r.overall_rating)

    def test_review_serialization(self):
        r = PerformanceReview(
            employee_id="emp1",
            reviewer_id="mgr1",
            review_period_start=date(2024, 1, 1),
            review_period_end=date(2024, 6, 30),
            review_id="rev1",
            overall_rating=ReviewRating.EXCEEDS_EXPECTATIONS,
            is_finalized=True,
            goals_met=["Goal A", "Goal B"],
        )
        data = r.to_dict()
        restored = PerformanceReview.from_dict(data)
        self.assertEqual(restored.overall_rating, ReviewRating.EXCEEDS_EXPECTATIONS)
        self.assertTrue(restored.is_finalized)
        self.assertEqual(len(restored.goals_met), 2)


class TestTrainingProgram(unittest.TestCase):
    def test_create_program(self):
        p = TrainingProgram(name="Leadership 101", description="Intro to leadership")
        self.assertEqual(p.status, TrainingStatus.PLANNED)

    def test_program_serialization(self):
        p = TrainingProgram(
            name="Python Advanced",
            description="Advanced Python",
            program_id="prog1",
            max_participants=20,
            status=TrainingStatus.IN_PROGRESS,
        )
        data = p.to_dict()
        restored = TrainingProgram.from_dict(data)
        self.assertEqual(restored.name, "Python Advanced")
        self.assertEqual(restored.max_participants, 20)


class TestEnrollment(unittest.TestCase):
    def test_create_enrollment(self):
        e = Enrollment(employee_id="emp1", program_id="prog1")
        self.assertEqual(e.status.value, "enrolled")

    def test_enrollment_serialization(self):
        e = Enrollment(
            employee_id="emp1",
            program_id="prog1",
            enrollment_id="enr1",
            score=92.5,
        )
        data = e.to_dict()
        restored = Enrollment.from_dict(data)
        self.assertEqual(restored.score, 92.5)


if __name__ == "__main__":
    unittest.main()
