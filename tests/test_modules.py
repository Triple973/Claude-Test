"""Tests for CHRO program modules."""

import shutil
import tempfile
import unittest
from datetime import date

from chro_program.models.candidate import Candidate, CandidateStatus
from chro_program.models.employee import Employee, EmploymentStatus
from chro_program.models.review import PerformanceReview, ReviewRating
from chro_program.models.training import TrainingProgram
from chro_program.modules.compensation import CompensationManager
from chro_program.modules.employee_management import EmployeeManager
from chro_program.modules.performance import PerformanceManager
from chro_program.modules.recruitment import RecruitmentManager
from chro_program.modules.training import TrainingManager
from chro_program.utils.storage import Storage


class TestEmployeeManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.storage = Storage(self.test_dir)
        self.manager = EmployeeManager(self.storage)

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def _create_employee(self, first="John", last="Doe", dept="eng", salary=75000):
        return Employee(
            first_name=first, last_name=last, email=f"{first.lower()}@example.com",
            department_id=dept, position_id="pos1", hire_date=date(2024, 1, 1), salary=salary,
        )

    def test_add_and_get_employee(self):
        emp = self._create_employee()
        eid = self.manager.add_employee(emp)
        retrieved = self.manager.get_employee(eid)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.full_name, "John Doe")

    def test_update_employee(self):
        emp = self._create_employee()
        eid = self.manager.add_employee(emp)
        self.manager.update_employee(eid, email="newemail@example.com")
        retrieved = self.manager.get_employee(eid)
        self.assertEqual(retrieved.email, "newemail@example.com")

    def test_terminate_employee(self):
        emp = self._create_employee()
        eid = self.manager.add_employee(emp)
        self.manager.terminate_employee(eid)
        retrieved = self.manager.get_employee(eid)
        self.assertEqual(retrieved.status, EmploymentStatus.TERMINATED)

    def test_list_employees_by_department(self):
        self.manager.add_employee(self._create_employee("Alice", "A", "eng"))
        self.manager.add_employee(self._create_employee("Bob", "B", "hr"))
        eng_employees = self.manager.list_employees(department_id="eng")
        self.assertEqual(len(eng_employees), 1)

    def test_search_employees(self):
        self.manager.add_employee(self._create_employee("Alice", "Johnson"))
        self.manager.add_employee(self._create_employee("Bob", "Smith"))
        results = self.manager.search_employees("alice")
        self.assertEqual(len(results), 1)

    def test_get_headcount(self):
        self.manager.add_employee(self._create_employee("A", "A"))
        self.manager.add_employee(self._create_employee("B", "B"))
        self.assertEqual(self.manager.get_headcount(), 2)


class TestRecruitmentManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.storage = Storage(self.test_dir)
        self.manager = RecruitmentManager(self.storage)

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_add_and_get_candidate(self):
        c = Candidate(first_name="Alice", last_name="J", email="a@test.com", position_id="pos1")
        cid = self.manager.add_candidate(c)
        retrieved = self.manager.get_candidate(cid)
        self.assertIsNotNone(retrieved)

    def test_update_status(self):
        c = Candidate(first_name="Bob", last_name="S", email="b@test.com", position_id="pos1")
        cid = self.manager.add_candidate(c)
        self.manager.update_candidate_status(cid, CandidateStatus.INTERVIEWING)
        retrieved = self.manager.get_candidate(cid)
        self.assertEqual(retrieved.status, CandidateStatus.INTERVIEWING)

    def test_add_interview_note(self):
        c = Candidate(first_name="Carol", last_name="D", email="c@test.com", position_id="pos1")
        cid = self.manager.add_candidate(c)
        self.manager.add_interview_note(cid, "Strong technical skills")
        retrieved = self.manager.get_candidate(cid)
        self.assertEqual(len(retrieved.interview_notes), 1)

    def test_pipeline_summary(self):
        self.manager.add_candidate(Candidate(first_name="A", last_name="A", email="a@t.com", position_id="p1"))
        self.manager.add_candidate(Candidate(first_name="B", last_name="B", email="b@t.com", position_id="p1"))
        summary = self.manager.get_pipeline_summary()
        self.assertEqual(summary.get("applied", 0), 2)


class TestPerformanceManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.storage = Storage(self.test_dir)
        self.manager = PerformanceManager(self.storage)

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_create_and_get_review(self):
        r = PerformanceReview(
            employee_id="emp1", reviewer_id="mgr1",
            review_period_start=date(2024, 1, 1), review_period_end=date(2024, 6, 30),
        )
        rid = self.manager.create_review(r)
        retrieved = self.manager.get_review(rid)
        self.assertIsNotNone(retrieved)

    def test_finalize_review(self):
        r = PerformanceReview(
            employee_id="emp1", reviewer_id="mgr1",
            review_period_start=date(2024, 1, 1), review_period_end=date(2024, 6, 30),
        )
        rid = self.manager.create_review(r)
        self.manager.finalize_review(rid, ReviewRating.MEETS_EXPECTATIONS)
        retrieved = self.manager.get_review(rid)
        self.assertTrue(retrieved.is_finalized)
        self.assertEqual(retrieved.overall_rating, ReviewRating.MEETS_EXPECTATIONS)


class TestCompensationManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.storage = Storage(self.test_dir)
        self.comp_mgr = CompensationManager(self.storage)
        self.emp_mgr = EmployeeManager(self.storage)
        self.emp = Employee(
            first_name="Test", last_name="User", email="test@example.com",
            department_id="dept1", position_id="pos1", hire_date=date(2024, 1, 1),
            salary=100000.0, employee_id="emp_test",
        )
        self.emp_mgr.add_employee(self.emp)

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_get_salary(self):
        salary = self.comp_mgr.get_salary("emp_test")
        self.assertEqual(salary, 100000.0)

    def test_adjust_salary(self):
        self.comp_mgr.adjust_salary("emp_test", 110000.0, "Promotion")
        salary = self.comp_mgr.get_salary("emp_test")
        self.assertEqual(salary, 110000.0)

    def test_give_raise(self):
        self.comp_mgr.give_raise("emp_test", 10, "Annual raise")
        salary = self.comp_mgr.get_salary("emp_test")
        self.assertEqual(salary, 110000.0)

    def test_enroll_and_remove_benefit(self):
        self.comp_mgr.enroll_benefit("emp_test", "Health Insurance")
        benefits = self.comp_mgr.get_employee_benefits("emp_test")
        self.assertIn("Health Insurance", benefits)

        self.comp_mgr.remove_benefit("emp_test", "Health Insurance")
        benefits = self.comp_mgr.get_employee_benefits("emp_test")
        self.assertNotIn("Health Insurance", benefits)


class TestTrainingManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.storage = Storage(self.test_dir)
        self.manager = TrainingManager(self.storage)

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_create_and_get_program(self):
        p = TrainingProgram(name="Python 101", description="Intro to Python")
        pid = self.manager.create_program(p)
        retrieved = self.manager.get_program(pid)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "Python 101")

    def test_enroll_employee(self):
        p = TrainingProgram(name="Test Program", description="Test")
        pid = self.manager.create_program(p)
        eid = self.manager.enroll_employee("emp1", pid)
        self.assertIsNotNone(eid)

    def test_enrollment_capacity(self):
        p = TrainingProgram(name="Limited", description="Limited spots", max_participants=1)
        pid = self.manager.create_program(p)
        eid1 = self.manager.enroll_employee("emp1", pid)
        eid2 = self.manager.enroll_employee("emp2", pid)
        self.assertIsNotNone(eid1)
        self.assertIsNone(eid2)

    def test_complete_enrollment(self):
        p = TrainingProgram(name="Course", description="A course")
        pid = self.manager.create_program(p)
        eid = self.manager.enroll_employee("emp1", pid)
        self.manager.complete_enrollment(eid, score=95.0)
        enrollments = self.manager.get_employee_enrollments("emp1")
        self.assertEqual(enrollments[0].status.value, "completed")
        self.assertEqual(enrollments[0].score, 95.0)


if __name__ == "__main__":
    unittest.main()
