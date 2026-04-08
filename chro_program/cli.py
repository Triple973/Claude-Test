"""Argparse-based CLI for non-interactive usage of the CHRO program."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from chro_program.models.candidate import Candidate, CandidateStatus
from chro_program.models.department import Department
from chro_program.models.employee import Employee, EmploymentStatus
from chro_program.models.position import Position
from chro_program.models.review import PerformanceReview, ReviewRating
from chro_program.models.training import TrainingProgram, TrainingStatus
from chro_program.modules.analytics import HRAnalytics
from chro_program.modules.compensation import CompensationManager, AVAILABLE_BENEFITS
from chro_program.modules.employee_management import EmployeeManager
from chro_program.modules.performance import PerformanceManager
from chro_program.modules.recruitment import RecruitmentManager
from chro_program.modules.training import TrainingManager
from chro_program.utils.storage import Storage


def _print_table(rows: list[dict], columns: list[str]) -> None:
    """Print a simple aligned table."""
    if not rows:
        print("No results.")
        return
    widths = {col: len(col) for col in columns}
    for row in rows:
        for col in columns:
            widths[col] = max(widths[col], len(str(row.get(col, ""))))
    header = "  ".join(col.ljust(widths[col]) for col in columns)
    print(header)
    print("  ".join("-" * widths[col] for col in columns))
    for row in rows:
        print("  ".join(str(row.get(col, "")).ljust(widths[col]) for col in columns))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="chro",
        description="CHRO Program - HR Management System CLI",
    )
    parser.add_argument(
        "--data-dir", help="Custom data directory path",
    )
    parser.add_argument(
        "--json", action="store_true", dest="output_json",
        help="Output results as JSON",
    )

    sub = parser.add_subparsers(dest="command", help="Available commands")

    # --- department ---
    dept = sub.add_parser("department", help="Department management")
    dept_sub = dept.add_subparsers(dest="action")

    dept_add = dept_sub.add_parser("add", help="Add a department")
    dept_add.add_argument("name", help="Department name")
    dept_add.add_argument("--description", default="", help="Description")
    dept_add.add_argument("--budget", type=float, default=0.0, help="Budget")

    dept_sub.add_parser("list", help="List departments")

    # --- position ---
    pos = sub.add_parser("position", help="Position management")
    pos_sub = pos.add_subparsers(dest="action")

    pos_add = pos_sub.add_parser("add", help="Add a position")
    pos_add.add_argument("title", help="Position title")
    pos_add.add_argument("--department", required=True, help="Department ID")
    pos_add.add_argument("--description", default="", help="Description")
    pos_add.add_argument("--min-salary", type=float, default=0.0)
    pos_add.add_argument("--max-salary", type=float, default=0.0)
    pos_add.add_argument("--open", action="store_true", help="Mark position as open")

    pos_sub.add_parser("list", help="List positions")

    # --- employee ---
    emp = sub.add_parser("employee", help="Employee management")
    emp_sub = emp.add_subparsers(dest="action")

    emp_add = emp_sub.add_parser("add", help="Add an employee")
    emp_add.add_argument("--first-name", required=True)
    emp_add.add_argument("--last-name", required=True)
    emp_add.add_argument("--email", required=True)
    emp_add.add_argument("--department", required=True, help="Department ID")
    emp_add.add_argument("--position", required=True, help="Position ID")
    emp_add.add_argument("--salary", type=float, required=True)
    emp_add.add_argument("--phone", default="")
    emp_add.add_argument("--hire-date", default=None, help="YYYY-MM-DD (default: today)")

    emp_view = emp_sub.add_parser("view", help="View an employee")
    emp_view.add_argument("employee_id")

    emp_list = emp_sub.add_parser("list", help="List employees")
    emp_list.add_argument("--department", default=None, help="Filter by department ID")
    emp_list.add_argument("--status", default=None, choices=["active", "on_leave", "terminated", "retired"])

    emp_search = emp_sub.add_parser("search", help="Search employees")
    emp_search.add_argument("query", help="Search by name or email")

    emp_update = emp_sub.add_parser("update", help="Update an employee")
    emp_update.add_argument("employee_id")
    emp_update.add_argument("--email", default=None)
    emp_update.add_argument("--phone", default=None)
    emp_update.add_argument("--salary", type=float, default=None)
    emp_update.add_argument("--status", default=None, choices=["active", "on_leave", "terminated", "retired"])

    emp_term = emp_sub.add_parser("terminate", help="Terminate an employee")
    emp_term.add_argument("employee_id")

    # --- candidate ---
    cand = sub.add_parser("candidate", help="Recruitment / candidate management")
    cand_sub = cand.add_subparsers(dest="action")

    cand_add = cand_sub.add_parser("add", help="Add a candidate")
    cand_add.add_argument("--first-name", required=True)
    cand_add.add_argument("--last-name", required=True)
    cand_add.add_argument("--email", required=True)
    cand_add.add_argument("--position", required=True, help="Position ID")
    cand_add.add_argument("--phone", default="")
    cand_add.add_argument("--resume", default="", help="Resume summary")

    cand_view = cand_sub.add_parser("view", help="View a candidate")
    cand_view.add_argument("candidate_id")

    cand_list = cand_sub.add_parser("list", help="List candidates")
    cand_list.add_argument("--position", default=None, help="Filter by position ID")
    cand_list.add_argument("--status", default=None, choices=[s.value for s in CandidateStatus])

    cand_status = cand_sub.add_parser("status", help="Update candidate status")
    cand_status.add_argument("candidate_id")
    cand_status.add_argument("new_status", choices=[s.value for s in CandidateStatus])

    cand_note = cand_sub.add_parser("note", help="Add interview note")
    cand_note.add_argument("candidate_id")
    cand_note.add_argument("note", help="Interview note text")

    cand_rate = cand_sub.add_parser("rate", help="Rate a candidate")
    cand_rate.add_argument("candidate_id")
    cand_rate.add_argument("rating", type=int, choices=[1, 2, 3, 4, 5])

    cand_sub.add_parser("pipeline", help="Show recruitment pipeline summary")

    # --- review ---
    rev = sub.add_parser("review", help="Performance review management")
    rev_sub = rev.add_subparsers(dest="action")

    rev_add = rev_sub.add_parser("create", help="Create a review")
    rev_add.add_argument("--employee", required=True, help="Employee ID")
    rev_add.add_argument("--reviewer", required=True, help="Reviewer employee ID")
    rev_add.add_argument("--start", required=True, help="Period start YYYY-MM-DD")
    rev_add.add_argument("--end", required=True, help="Period end YYYY-MM-DD")
    rev_add.add_argument("--goals-met", default="", help="Comma-separated goals met")
    rev_add.add_argument("--goals-missed", default="", help="Comma-separated goals missed")
    rev_add.add_argument("--strengths", default="", help="Comma-separated strengths")
    rev_add.add_argument("--improvements", default="", help="Comma-separated areas for improvement")
    rev_add.add_argument("--comments", default="")

    rev_view = rev_sub.add_parser("view", help="View a review")
    rev_view.add_argument("review_id")

    rev_list = rev_sub.add_parser("list", help="List reviews for an employee")
    rev_list.add_argument("employee_id")

    rev_fin = rev_sub.add_parser("finalize", help="Finalize a review with a rating")
    rev_fin.add_argument("review_id")
    rev_fin.add_argument("rating", type=int, choices=[1, 2, 3, 4, 5],
                         help="1=Unsatisfactory .. 5=Exceptional")

    rev_sub.add_parser("distribution", help="Show rating distribution")

    # --- compensation ---
    comp = sub.add_parser("compensation", help="Compensation & benefits")
    comp_sub = comp.add_subparsers(dest="action")

    comp_view = comp_sub.add_parser("view", help="View employee salary")
    comp_view.add_argument("employee_id")

    comp_adj = comp_sub.add_parser("adjust", help="Set new salary")
    comp_adj.add_argument("employee_id")
    comp_adj.add_argument("new_salary", type=float)
    comp_adj.add_argument("--reason", default="")

    comp_raise = comp_sub.add_parser("raise", help="Give percentage raise")
    comp_raise.add_argument("employee_id")
    comp_raise.add_argument("percentage", type=float)
    comp_raise.add_argument("--reason", default="")

    comp_enroll = comp_sub.add_parser("enroll-benefit", help="Enroll in benefit")
    comp_enroll.add_argument("employee_id")
    comp_enroll.add_argument("benefit", help="Benefit name")

    comp_remove = comp_sub.add_parser("remove-benefit", help="Remove benefit")
    comp_remove.add_argument("employee_id")
    comp_remove.add_argument("benefit", help="Benefit name")

    comp_ben = comp_sub.add_parser("benefits", help="List employee benefits")
    comp_ben.add_argument("employee_id")

    comp_sub.add_parser("stats", help="Salary statistics")

    comp_sub.add_parser("available-benefits", help="List all available benefits")

    # --- training ---
    train = sub.add_parser("training", help="Training & development")
    train_sub = train.add_subparsers(dest="action")

    train_add = train_sub.add_parser("create", help="Create training program")
    train_add.add_argument("name", help="Program name")
    train_add.add_argument("--description", default="")
    train_add.add_argument("--start", default=None, help="Start date YYYY-MM-DD")
    train_add.add_argument("--end", default=None, help="End date YYYY-MM-DD")
    train_add.add_argument("--max-participants", type=int, default=0)

    train_list = train_sub.add_parser("list", help="List training programs")
    train_list.add_argument("--status", default=None, choices=[s.value for s in TrainingStatus])

    train_enroll = train_sub.add_parser("enroll", help="Enroll employee in program")
    train_enroll.add_argument("employee_id")
    train_enroll.add_argument("program_id")

    train_comp = train_sub.add_parser("complete", help="Complete enrollment")
    train_comp.add_argument("enrollment_id")
    train_comp.add_argument("--score", type=float, default=None)

    train_hist = train_sub.add_parser("history", help="Employee training history")
    train_hist.add_argument("employee_id")

    train_part = train_sub.add_parser("participants", help="Program participants")
    train_part.add_argument("program_id")

    # --- analytics ---
    an = sub.add_parser("analytics", help="HR analytics & reports")
    an_sub = an.add_subparsers(dest="action")
    an_sub.add_parser("headcount", help="Headcount report")
    an_sub.add_parser("compensation", help="Compensation report")
    an_sub.add_parser("recruitment", help="Recruitment report")
    an_sub.add_parser("training", help="Training report")
    an_sub.add_parser("performance", help="Performance report")
    an_sub.add_parser("dashboard", help="Full HR dashboard")

    return parser


def _output(data: dict | list, as_json: bool) -> None:
    if as_json:
        print(json.dumps(data, indent=2, default=str))
    elif isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, dict):
                print(f"  {k}:")
                for k2, v2 in v.items():
                    print(f"    {k2}: {v2}")
            else:
                print(f"  {k}: {v}")
    elif isinstance(data, list):
        for item in data:
            print(f"  {item}")


def run_cli(args: list[str] | None = None) -> int:
    parser = build_parser()
    parsed = parser.parse_args(args)

    if not parsed.command:
        parser.print_help()
        return 0

    storage = Storage(parsed.data_dir) if parsed.data_dir else Storage()
    as_json = parsed.output_json

    # --- department ---
    if parsed.command == "department":
        if parsed.action == "add":
            dept = Department(name=parsed.name, description=parsed.description, budget=parsed.budget)
            storage.add("departments", dept.to_dict())
            _output({"id": dept.department_id, "name": dept.name, "status": "created"}, as_json)
        elif parsed.action == "list":
            depts = storage.load("departments")
            if as_json:
                _output(depts, as_json)
            else:
                _print_table(depts, ["department_id", "name", "budget"])
        else:
            parser.parse_args([parsed.command, "-h"])

    # --- position ---
    elif parsed.command == "position":
        if parsed.action == "add":
            pos = Position(
                title=parsed.title, department_id=parsed.department,
                description=parsed.description, min_salary=parsed.min_salary,
                max_salary=parsed.max_salary, is_open=parsed.open,
            )
            storage.add("positions", pos.to_dict())
            _output({"id": pos.position_id, "title": pos.title, "status": "created"}, as_json)
        elif parsed.action == "list":
            positions = storage.load("positions")
            if as_json:
                _output(positions, as_json)
            else:
                _print_table(positions, ["position_id", "title", "department_id", "is_open"])
        else:
            parser.parse_args([parsed.command, "-h"])

    # --- employee ---
    elif parsed.command == "employee":
        mgr = EmployeeManager(storage)
        if parsed.action == "add":
            hire = date.fromisoformat(parsed.hire_date) if parsed.hire_date else date.today()
            emp = Employee(
                first_name=parsed.first_name, last_name=parsed.last_name,
                email=parsed.email, phone=parsed.phone,
                department_id=parsed.department, position_id=parsed.position,
                salary=parsed.salary, hire_date=hire,
            )
            eid = mgr.add_employee(emp)
            _output({"id": eid, "name": emp.full_name, "status": "created"}, as_json)
        elif parsed.action == "view":
            emp = mgr.get_employee(parsed.employee_id)
            if emp:
                _output(emp.to_dict(), as_json)
            else:
                print("Employee not found.")
                return 1
        elif parsed.action == "list":
            status = EmploymentStatus(parsed.status) if parsed.status else None
            employees = mgr.list_employees(department_id=parsed.department, status=status)
            if as_json:
                _output([e.to_dict() for e in employees], as_json)
            else:
                rows = [{"id": e.employee_id, "name": e.full_name, "department": e.department_id, "status": e.status.value} for e in employees]
                _print_table(rows, ["id", "name", "department", "status"])
        elif parsed.action == "search":
            results = mgr.search_employees(parsed.query)
            if as_json:
                _output([e.to_dict() for e in results], as_json)
            else:
                rows = [{"id": e.employee_id, "name": e.full_name, "email": e.email} for e in results]
                _print_table(rows, ["id", "name", "email"])
        elif parsed.action == "update":
            updates = {}
            if parsed.email:
                updates["email"] = parsed.email
            if parsed.phone:
                updates["phone"] = parsed.phone
            if parsed.salary is not None:
                updates["salary"] = parsed.salary
            if parsed.status:
                updates["status"] = parsed.status
            if not updates:
                print("No updates specified.")
                return 1
            if mgr.update_employee(parsed.employee_id, **updates):
                _output({"id": parsed.employee_id, "status": "updated", "fields": list(updates.keys())}, as_json)
            else:
                print("Employee not found.")
                return 1
        elif parsed.action == "terminate":
            if mgr.terminate_employee(parsed.employee_id):
                _output({"id": parsed.employee_id, "status": "terminated"}, as_json)
            else:
                print("Employee not found.")
                return 1
        else:
            parser.parse_args([parsed.command, "-h"])

    # --- candidate ---
    elif parsed.command == "candidate":
        mgr = RecruitmentManager(storage)
        if parsed.action == "add":
            c = Candidate(
                first_name=parsed.first_name, last_name=parsed.last_name,
                email=parsed.email, phone=parsed.phone,
                position_id=parsed.position, resume_summary=parsed.resume,
            )
            cid = mgr.add_candidate(c)
            _output({"id": cid, "name": c.full_name, "status": "created"}, as_json)
        elif parsed.action == "view":
            c = mgr.get_candidate(parsed.candidate_id)
            if c:
                _output(c.to_dict(), as_json)
            else:
                print("Candidate not found.")
                return 1
        elif parsed.action == "list":
            status = CandidateStatus(parsed.status) if parsed.status else None
            candidates = mgr.list_candidates(position_id=parsed.position, status=status)
            if as_json:
                _output([c.to_dict() for c in candidates], as_json)
            else:
                rows = [{"id": c.candidate_id, "name": c.full_name, "position": c.position_id, "status": c.status.value} for c in candidates]
                _print_table(rows, ["id", "name", "position", "status"])
        elif parsed.action == "status":
            new = CandidateStatus(parsed.new_status)
            if mgr.update_candidate_status(parsed.candidate_id, new):
                _output({"id": parsed.candidate_id, "status": parsed.new_status}, as_json)
            else:
                print("Candidate not found.")
                return 1
        elif parsed.action == "note":
            if mgr.add_interview_note(parsed.candidate_id, parsed.note):
                _output({"id": parsed.candidate_id, "note_added": True}, as_json)
            else:
                print("Candidate not found.")
                return 1
        elif parsed.action == "rate":
            if mgr.rate_candidate(parsed.candidate_id, parsed.rating):
                _output({"id": parsed.candidate_id, "rating": parsed.rating}, as_json)
            else:
                print("Invalid rating or candidate not found.")
                return 1
        elif parsed.action == "pipeline":
            summary = mgr.get_pipeline_summary()
            _output(summary, as_json)
        else:
            parser.parse_args([parsed.command, "-h"])

    # --- review ---
    elif parsed.command == "review":
        mgr = PerformanceManager(storage)
        if parsed.action == "create":
            review = PerformanceReview(
                employee_id=parsed.employee, reviewer_id=parsed.reviewer,
                review_period_start=date.fromisoformat(parsed.start),
                review_period_end=date.fromisoformat(parsed.end),
                goals_met=[g.strip() for g in parsed.goals_met.split(",") if g.strip()],
                goals_missed=[g.strip() for g in parsed.goals_missed.split(",") if g.strip()],
                strengths=[s.strip() for s in parsed.strengths.split(",") if s.strip()],
                areas_for_improvement=[a.strip() for a in parsed.improvements.split(",") if a.strip()],
                comments=parsed.comments,
            )
            rid = mgr.create_review(review)
            _output({"id": rid, "status": "created"}, as_json)
        elif parsed.action == "view":
            r = mgr.get_review(parsed.review_id)
            if r:
                _output(r.to_dict(), as_json)
            else:
                print("Review not found.")
                return 1
        elif parsed.action == "list":
            reviews = mgr.get_employee_reviews(parsed.employee_id)
            if as_json:
                _output([r.to_dict() for r in reviews], as_json)
            else:
                rows = [{"id": r.review_id, "period": f"{r.review_period_start} to {r.review_period_end}", "rating": r.overall_rating.name if r.overall_rating else "Pending", "finalized": r.is_finalized} for r in reviews]
                _print_table(rows, ["id", "period", "rating", "finalized"])
        elif parsed.action == "finalize":
            rating = ReviewRating(parsed.rating)
            if mgr.finalize_review(parsed.review_id, rating):
                _output({"id": parsed.review_id, "rating": rating.name, "status": "finalized"}, as_json)
            else:
                print("Review not found.")
                return 1
        elif parsed.action == "distribution":
            dist = mgr.get_rating_distribution()
            avg = mgr.get_average_rating()
            result = {"distribution": dist, "average_rating": avg}
            _output(result, as_json)
        else:
            parser.parse_args([parsed.command, "-h"])

    # --- compensation ---
    elif parsed.command == "compensation":
        mgr = CompensationManager(storage)
        if parsed.action == "view":
            salary = mgr.get_salary(parsed.employee_id)
            if salary is not None:
                _output({"employee_id": parsed.employee_id, "salary": salary}, as_json)
            else:
                print("Employee not found.")
                return 1
        elif parsed.action == "adjust":
            if mgr.adjust_salary(parsed.employee_id, parsed.new_salary, parsed.reason):
                _output({"employee_id": parsed.employee_id, "new_salary": parsed.new_salary, "status": "adjusted"}, as_json)
            else:
                print("Employee not found.")
                return 1
        elif parsed.action == "raise":
            current = mgr.get_salary(parsed.employee_id)
            if current is None:
                print("Employee not found.")
                return 1
            if mgr.give_raise(parsed.employee_id, parsed.percentage, parsed.reason):
                new_salary = round(current * (1 + parsed.percentage / 100), 2)
                _output({"employee_id": parsed.employee_id, "old_salary": current, "new_salary": new_salary, "raise_pct": parsed.percentage}, as_json)
            else:
                print("Failed to give raise.")
                return 1
        elif parsed.action == "enroll-benefit":
            if mgr.enroll_benefit(parsed.employee_id, parsed.benefit):
                _output({"employee_id": parsed.employee_id, "benefit": parsed.benefit, "status": "enrolled"}, as_json)
            else:
                print("Already enrolled or employee not found.")
                return 1
        elif parsed.action == "remove-benefit":
            if mgr.remove_benefit(parsed.employee_id, parsed.benefit):
                _output({"employee_id": parsed.employee_id, "benefit": parsed.benefit, "status": "removed"}, as_json)
            else:
                print("Benefit not found or employee not found.")
                return 1
        elif parsed.action == "benefits":
            benefits = mgr.get_employee_benefits(parsed.employee_id)
            _output({"employee_id": parsed.employee_id, "benefits": benefits}, as_json)
        elif parsed.action == "stats":
            stats = mgr.get_salary_statistics()
            _output(stats, as_json)
        elif parsed.action == "available-benefits":
            _output({"benefits": AVAILABLE_BENEFITS}, as_json)
        else:
            parser.parse_args([parsed.command, "-h"])

    # --- training ---
    elif parsed.command == "training":
        mgr = TrainingManager(storage)
        if parsed.action == "create":
            program = TrainingProgram(
                name=parsed.name, description=parsed.description,
                start_date=date.fromisoformat(parsed.start) if parsed.start else None,
                end_date=date.fromisoformat(parsed.end) if parsed.end else None,
                max_participants=parsed.max_participants,
            )
            pid = mgr.create_program(program)
            _output({"id": pid, "name": program.name, "status": "created"}, as_json)
        elif parsed.action == "list":
            status = TrainingStatus(parsed.status) if parsed.status else None
            programs = mgr.list_programs(status=status)
            if as_json:
                _output([p.to_dict() for p in programs], as_json)
            else:
                rows = [{"id": p.program_id, "name": p.name, "status": p.status.value} for p in programs]
                _print_table(rows, ["id", "name", "status"])
        elif parsed.action == "enroll":
            eid = mgr.enroll_employee(parsed.employee_id, parsed.program_id)
            if eid:
                _output({"enrollment_id": eid, "status": "enrolled"}, as_json)
            else:
                print("Enrollment failed (program full or not found).")
                return 1
        elif parsed.action == "complete":
            if mgr.complete_enrollment(parsed.enrollment_id, parsed.score):
                _output({"enrollment_id": parsed.enrollment_id, "status": "completed"}, as_json)
            else:
                print("Enrollment not found.")
                return 1
        elif parsed.action == "history":
            enrollments = mgr.get_employee_enrollments(parsed.employee_id)
            if as_json:
                _output([e.to_dict() for e in enrollments], as_json)
            else:
                rows = [{"id": e.enrollment_id, "program": e.program_id, "status": e.status.value, "score": e.score or "N/A"} for e in enrollments]
                _print_table(rows, ["id", "program", "status", "score"])
        elif parsed.action == "participants":
            enrollments = mgr.get_program_enrollments(parsed.program_id)
            if as_json:
                _output([e.to_dict() for e in enrollments], as_json)
            else:
                rows = [{"enrollment_id": e.enrollment_id, "employee": e.employee_id, "status": e.status.value} for e in enrollments]
                _print_table(rows, ["enrollment_id", "employee", "status"])
        else:
            parser.parse_args([parsed.command, "-h"])

    # --- analytics ---
    elif parsed.command == "analytics":
        an = HRAnalytics(storage)
        if parsed.action == "headcount":
            _output(an.headcount_report(), as_json)
        elif parsed.action == "compensation":
            _output(an.compensation_report(), as_json)
        elif parsed.action == "recruitment":
            _output(an.recruitment_report(), as_json)
        elif parsed.action == "training":
            _output(an.training_report(), as_json)
        elif parsed.action == "performance":
            _output(an.performance_report(), as_json)
        elif parsed.action == "dashboard":
            hc = an.headcount_report()
            comp = an.compensation_report()
            recruit = an.recruitment_report()
            train = an.training_report()
            perf = an.performance_report()
            dashboard = {
                "headcount": hc,
                "compensation": comp,
                "recruitment": recruit,
                "training": train,
                "performance": perf,
            }
            if as_json:
                _output(dashboard, as_json)
            else:
                print("========== HR DASHBOARD ==========")
                print(f"  Headcount: {hc['active']} active / {hc['total']} total")
                if comp.get("count", 0) > 0:
                    print(f"  Avg Salary: ${comp['average_salary']:,.2f} | Payroll: ${comp['total_payroll']:,.2f}")
                print(f"  Candidates: {recruit['total_candidates']}")
                print(f"  Training Programs: {train['total_programs']} | Enrollments: {train['total_enrollments']}")
                print(f"  Reviews: {perf['total_reviews']} ({perf['finalized_reviews']} finalized)")
                print("==================================")
        else:
            parser.parse_args([parsed.command, "-h"])

    return 0
