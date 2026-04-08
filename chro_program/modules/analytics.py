"""HR analytics and reporting module."""

from __future__ import annotations

from chro_program.utils.storage import Storage


class HRAnalytics:
    """Generates HR reports and analytics."""

    def __init__(self, storage: Storage):
        self.storage = storage

    def headcount_report(self) -> dict:
        employees = self.storage.load("employees")
        active = [e for e in employees if e.get("status") == "active"]
        on_leave = [e for e in employees if e.get("status") == "on_leave"]
        terminated = [e for e in employees if e.get("status") == "terminated"]

        dept_counts: dict[str, int] = {}
        for e in active:
            dept = e["department_id"]
            dept_counts[dept] = dept_counts.get(dept, 0) + 1

        return {
            "total": len(employees),
            "active": len(active),
            "on_leave": len(on_leave),
            "terminated": len(terminated),
            "by_department": dept_counts,
        }

    def compensation_report(self) -> dict:
        employees = self.storage.find_all("employees", status="active")
        if not employees:
            return {"count": 0}
        salaries = [e["salary"] for e in employees]
        dept_salaries: dict[str, list[float]] = {}
        for e in employees:
            dept = e["department_id"]
            dept_salaries.setdefault(dept, []).append(e["salary"])

        dept_averages = {
            dept: round(sum(sals) / len(sals), 2)
            for dept, sals in dept_salaries.items()
        }

        return {
            "count": len(salaries),
            "min_salary": min(salaries),
            "max_salary": max(salaries),
            "average_salary": round(sum(salaries) / len(salaries), 2),
            "total_payroll": sum(salaries),
            "average_by_department": dept_averages,
        }

    def recruitment_report(self) -> dict:
        candidates = self.storage.load("candidates")
        status_counts: dict[str, int] = {}
        for c in candidates:
            status = c.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1

        ratings = [c["rating"] for c in candidates if c.get("rating")]
        avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else None

        return {
            "total_candidates": len(candidates),
            "by_status": status_counts,
            "average_rating": avg_rating,
        }

    def training_report(self) -> dict:
        programs = self.storage.load("training_programs")
        enrollments = self.storage.load("enrollments")

        status_counts: dict[str, int] = {}
        for p in programs:
            status = p.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1

        completed = [e for e in enrollments if e.get("status") == "completed"]
        scores = [e["score"] for e in completed if e.get("score") is not None]
        avg_score = round(sum(scores) / len(scores), 2) if scores else None

        return {
            "total_programs": len(programs),
            "programs_by_status": status_counts,
            "total_enrollments": len(enrollments),
            "completed_enrollments": len(completed),
            "average_score": avg_score,
        }

    def performance_report(self) -> dict:
        reviews = self.storage.load("reviews")
        finalized = [r for r in reviews if r.get("is_finalized")]

        rating_dist: dict[int, int] = {}
        for r in finalized:
            rating = r.get("overall_rating")
            if rating:
                rating_dist[rating] = rating_dist.get(rating, 0) + 1

        ratings = [r["overall_rating"] for r in finalized if r.get("overall_rating")]
        avg = round(sum(ratings) / len(ratings), 2) if ratings else None

        return {
            "total_reviews": len(reviews),
            "finalized_reviews": len(finalized),
            "average_rating": avg,
            "rating_distribution": rating_dist,
        }


def run_analytics_menu(analytics: HRAnalytics, departments: dict[str, str]) -> None:
    """Interactive CLI menu for HR analytics."""
    while True:
        print("\n--- HR Analytics & Reports ---")
        print("1. Headcount Report")
        print("2. Compensation Report")
        print("3. Recruitment Report")
        print("4. Training Report")
        print("5. Performance Report")
        print("6. Full HR Dashboard")
        print("7. Back to Main Menu")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            report = analytics.headcount_report()
            print("\n== Headcount Report ==")
            print(f"  Total Employees: {report['total']}")
            print(f"  Active: {report['active']}")
            print(f"  On Leave: {report['on_leave']}")
            print(f"  Terminated: {report['terminated']}")
            if report.get("by_department"):
                print("  By Department:")
                for dept_id, count in report["by_department"].items():
                    dept_name = departments.get(dept_id, dept_id)
                    print(f"    {dept_name}: {count}")

        elif choice == "2":
            report = analytics.compensation_report()
            print("\n== Compensation Report ==")
            if report["count"] == 0:
                print("  No active employees.")
                continue
            print(f"  Active Employees: {report['count']}")
            print(f"  Min Salary: ${report['min_salary']:,.2f}")
            print(f"  Max Salary: ${report['max_salary']:,.2f}")
            print(f"  Average Salary: ${report['average_salary']:,.2f}")
            print(f"  Total Payroll: ${report['total_payroll']:,.2f}")
            if report.get("average_by_department"):
                print("  Average by Department:")
                for dept_id, avg in report["average_by_department"].items():
                    dept_name = departments.get(dept_id, dept_id)
                    print(f"    {dept_name}: ${avg:,.2f}")

        elif choice == "3":
            report = analytics.recruitment_report()
            print("\n== Recruitment Report ==")
            print(f"  Total Candidates: {report['total_candidates']}")
            if report.get("by_status"):
                print("  By Status:")
                for status, count in sorted(report["by_status"].items()):
                    print(f"    {status}: {count}")
            if report.get("average_rating"):
                print(f"  Average Candidate Rating: {report['average_rating']}")

        elif choice == "4":
            report = analytics.training_report()
            print("\n== Training Report ==")
            print(f"  Total Programs: {report['total_programs']}")
            if report.get("programs_by_status"):
                print("  Programs by Status:")
                for status, count in sorted(report["programs_by_status"].items()):
                    print(f"    {status}: {count}")
            print(f"  Total Enrollments: {report['total_enrollments']}")
            print(f"  Completed: {report['completed_enrollments']}")
            if report.get("average_score"):
                print(f"  Average Score: {report['average_score']}")

        elif choice == "5":
            report = analytics.performance_report()
            print("\n== Performance Report ==")
            print(f"  Total Reviews: {report['total_reviews']}")
            print(f"  Finalized: {report['finalized_reviews']}")
            if report.get("average_rating"):
                print(f"  Average Rating: {report['average_rating']}")
            if report.get("rating_distribution"):
                print("  Rating Distribution:")
                rating_labels = {
                    1: "Unsatisfactory",
                    2: "Needs Improvement",
                    3: "Meets Expectations",
                    4: "Exceeds Expectations",
                    5: "Exceptional",
                }
                for rating, count in sorted(report["rating_distribution"].items()):
                    label = rating_labels.get(int(rating), str(rating))
                    print(f"    {label}: {count}")

        elif choice == "6":
            print("\n========== HR DASHBOARD ==========")
            hc = analytics.headcount_report()
            comp = analytics.compensation_report()
            recruit = analytics.recruitment_report()
            train = analytics.training_report()
            perf = analytics.performance_report()

            print(f"\n  Headcount: {hc['active']} active / {hc['total']} total")
            if comp["count"] > 0:
                print(f"  Avg Salary: ${comp['average_salary']:,.2f} | Payroll: ${comp['total_payroll']:,.2f}")
            print(f"  Candidates: {recruit['total_candidates']}")
            print(f"  Training Programs: {train['total_programs']} | Enrollments: {train['total_enrollments']}")
            print(f"  Performance Reviews: {perf['total_reviews']} ({perf['finalized_reviews']} finalized)")
            print("==================================")

        elif choice == "7":
            break
