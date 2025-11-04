# Services/reports.py
from collections import Counter, defaultdict
import statistics as stats
from time import perf_counter

# Import the LINKED LIST classes (not the record classes)
from Models.Students import StudentLinkedList
from Models.Courses import CourseLinkedList
from Models.Professors import ProfessorLinkedList
from Models.Grades import GradeLinkedList

# ---------- small helpers ----------

def _letter_for_mark(mark: int, grade_rows):
    """Map numeric mark (0..100) to a letter using grades.csv; fallback to A/B/C/D/F."""
    if grade_rows:
        for g in grade_rows:
            if g.min_mark <= mark <= g.max_mark:
                return g.grade
    # fallback bands
    if mark >= 90: return "A"
    if mark >= 80: return "B"
    if mark >= 70: return "C"
    if mark >= 60: return "D"
    return "F"

def _median_value(nums):
    """Safe median with empty-list handling."""
    return float(stats.median(nums)) if nums else 0.0

def _load_indices():
    """
    Build quick lookups for joins:
      courses_by_id: {course_id -> Course}
      prof_by_course: {course_id -> Professor}
      grade_rows: [Grade, ...]
    """
    courses_ll = CourseLinkedList.load_all()
    profs_ll   = ProfessorLinkedList.load_all()
    grades_ll  = GradeLinkedList.load_all()
    courses_by_id = {c.course_id: c for c in courses_ll.to_list()}
    prof_by_course = {p.course_id: p for p in profs_ll.to_list()}
    grade_rows = grades_ll.to_list()
    return courses_by_id, prof_by_course, grade_rows

def _rule(n=100):
    print("-" * n)

# ---------- course-wise report ----------

def report_course_wise(target_course_id: str | None = None):
    """
    Print a course-wise summary.
    If target_course_id is None, prints all courses that have at least one student.
    Returns list of dict rows.
    """
    t0 = perf_counter()
    students_ll = StudentLinkedList.load_all()
    students    = students_ll.to_list()
    courses_by_id, prof_by_course, grades = _load_indices()

    groups = defaultdict(list)
    for s in students:
        if target_course_id and s.course_id != target_course_id:
            continue
        groups[s.course_id].append(s)

    rows = []
    for cid, lst in sorted(groups.items()):
        marks = [int(s.marks) for s in lst]
        dist = Counter(_letter_for_mark(m, grades) for m in marks)
        avg = round(sum(marks) / len(marks), 2) if lst else 0.0
        med = _median_value(marks)
        course_name = courses_by_id.get(cid).course_name if cid in courses_by_id else ""
        prof_name = prof_by_course.get(cid).professor_name if cid in prof_by_course else ""
        rows.append({
            "course_id": cid,
            "course_name": course_name,
            "professor": prof_name,
            "count": len(lst),
            "avg": avg,
            "median": med,
            "A": dist.get("A", 0),
            "B": dist.get("B", 0),
            "C": dist.get("C", 0),
            "D": dist.get("D", 0),
            "F": dist.get("F", 0),
        })

    dt = (perf_counter() - t0) * 1000
    print(f"(Course-wise report for {'ALL' if not target_course_id else target_course_id} in {dt:.2f} ms)")
    if not rows:
        print("No students found for that selection.\n")
        return []

    _rule(120)
    print(f"{'Course':<10} {'Name':<28} {'Professor':<24} {'Cnt':>4} {'Avg':>6} {'Med':>6}   A  B  C  D  F")
    _rule(120)
    for r in rows:
        print(f"{r['course_id']:<10} {r['course_name']:<28} {r['professor']:<24} "
              f"{r['count']:>4} {r['avg']:>6.2f} {r['median']:>6.2f}   "
              f"{r['A']:>2} {r['B']:>2} {r['C']:>2} {r['D']:>2} {r['F']:>2}")
    _rule(120)
    print(f"Total courses shown: {len(rows)}\n")
    return rows

# ---------- professor-wise report ----------

def report_professor_wise(target_prof_id: str | None = None):
    """
    Print a professor-wise summary. Each professor is tied to a course_id,
    so stats are computed over students in that course.
    """
    t0 = perf_counter()
    students_ll = StudentLinkedList.load_all()
    students    = students_ll.to_list()
    courses_by_id, prof_by_course, grades = _load_indices()

    studs_by_course = defaultdict(list)
    for s in students:
        studs_by_course[s.course_id].append(s)

    rows = []
    # sort by professor name for stable output
    for cid, prof in sorted(prof_by_course.items(), key=lambda kv: kv[1].professor_name.lower()):
        if target_prof_id and prof.professor_id != target_prof_id:
            continue
        lst = studs_by_course.get(cid, [])
        marks = [int(s.marks) for s in lst]
        dist = Counter(_letter_for_mark(m, grades) for m in marks)
        avg = round(sum(marks) / len(marks), 2) if lst else 0.0
        med = _median_value(marks)
        course_name = courses_by_id.get(cid).course_name if cid in courses_by_id else ""
        rows.append({
            "professor_id": prof.professor_id,
            "professor": prof.professor_name,
            "course_id": cid,
            "course_name": course_name,
            "count": len(lst),
            "avg": avg,
            "median": med,
            "A": dist.get("A", 0),
            "B": dist.get("B", 0),
            "C": dist.get("C", 0),
            "D": dist.get("D", 0),
            "F": dist.get("F", 0),
        })

    dt = (perf_counter() - t0) * 1000
    print(f"(Professor-wise report for {'ALL' if not target_prof_id else target_prof_id} in {dt:.2f} ms)")
    if not rows:
        print("No professors/courses found for that selection.\n")
        return []

    _rule(130)
    print(f"{'Prof ID':<8} {'Professor':<26} {'Course':<10} {'Course Name':<28} {'Cnt':>4} {'Avg':>6} {'Med':>6}   A  B  C  D  F")
    _rule(130)
    for r in rows:
        print(f"{r['professor_id']:<8} {r['professor']:<26} {r['course_id']:<10} {r['course_name']:<28} "
              f"{r['count']:>4} {r['avg']:>6.2f} {r['median']:>6.2f}   "
              f"{r['A']:>2} {r['B']:>2} {r['C']:>2} {r['D']:>2} {r['F']:>2}")
    _rule(130)
    print(f"Total professors shown: {len(rows)}\n")
    return rows

# ---------- student-wise report ----------

def report_student(student_key: str):
    """
    Print one student’s grade report.
    student_key can be a student_id or an email (try id first, then email).
    """
    courses_by_id, prof_by_course, grades = _load_indices()

    # load students and search
    students_ll = StudentLinkedList.load_all()
    s = students_ll.search("id", student_key) or students_ll.search("email", student_key)
    if not s:
        print("No such student.\n")
        return None

    letter = (s.grade or "").strip().upper() or _letter_for_mark(int(s.marks), grades)
    course = courses_by_id.get(s.course_id)
    prof = prof_by_course.get(s.course_id)

    _rule(100)
    print("STUDENT GRADE REPORT")
    _rule(100)
    print(f"ID        : {s.student_id}")
    print(f"Name      : {s.first_name} {s.last_name}")
    print(f"Email     : {s.email}")
    print(f"Course    : {s.course_id} - {(course.course_name if course else '')}")
    print(f"Instructor: {(prof.professor_name if prof else '')}")
    print(f"Marks     : {s.marks}")
    print(f"Grade     : {letter}")
    _rule(100)
    print()
    return s
