import csv
import os
from time import perf_counter

# --- File path and constants ---
FILE_STUDENTS = "data/students.csv"
HEADERS = ["student_id", "first_name", "last_name", "email", "course_id", "grade", "marks"]
GRADE_SCALE = [(90, "A"), (80, "B"), (70, "C"), (60, "D"), (0, "F")]  # grade thresholds


# ---------- helpers ----------
def _grade_from_marks(m: int) -> str:
    """Map numeric marks to a letter grade using GRADE_SCALE."""
    for cutoff, letter in GRADE_SCALE:
        if m >= cutoff:
            return letter
    return "F"


# =========================
#  STUDENT CLASS
# =========================
class Student:
    """Represents a student record with details like ID, name, email, course, grade, and marks."""

    def __init__(self, student_id, first_name, last_name, email, course_id, grade, marks):
        # --- Validation: student_id must be unique and not null ---
        if not str(student_id).strip():
            raise ValueError("student_id cannot be empty")

        # --- Initialize student attributes ---
        self.student_id = str(student_id).strip()
        self.first_name = first_name.strip()
        self.last_name  = last_name.strip()
        self.email      = email.strip()
        self.course_id  = course_id.strip()
        self.grade      = (grade or "").strip().upper()
        self.marks      = int(marks)

    def check_my_grades(self):
        """Compute and display grade if missing, based on marks."""
        if not self.grade:
            self.grade = _grade_from_marks(self.marks)
        print(f"{self.first_name} {self.last_name} → Grade: {self.grade}")
        return self.grade

    def check_my_marks(self):
        """Display and return marks."""
        print(f"{self.first_name} {self.last_name} → Marks: {self.marks}")
        return self.marks


# =========================
#  LINKED LIST NODES
# =========================
class StudentNode:
    """Node for linked list; stores a single Student object."""
    def __init__(self, student: Student):
        self.student = student
        self.next = None


# =========================
#  STUDENT LINKED LIST
# =========================
class StudentLinkedList:
    """Linked list to manage multiple student records."""

    def __init__(self):
        self.head = None  # pointer to first node

    # ------------------------
    # ADD / DELETE / UPDATE
    # ------------------------
    def append(self, student: Student):
        """Add a new student record if ID is unique."""
        if not self.head:
            self.head = StudentNode(student)
            return True
        curr = self.head
        # Traverse to end; check for duplicates
        while curr.next:
            if curr.student.student_id == student.student_id:
                print("Duplicate student_id found.")
                return False
            curr = curr.next
        if curr.student.student_id == student.student_id:
            print("Duplicate student_id found.")
            return False
        curr.next = StudentNode(student)
        return True

    def delete(self, student_id):
        """Delete a student record by ID."""
        curr = self.head
        prev = None
        while curr:
            if curr.student.student_id == student_id:
                # Adjust links to remove node
                if prev:
                    prev.next = curr.next
                else:
                    self.head = curr.next
                print("Student deleted successfully.")
                return True
            prev = curr
            curr = curr.next
        print("Student not found.")
        return False

    def update(self, student: Student):
        """Update a student record matching the same ID."""
        curr = self.head
        while curr:
            if curr.student.student_id == student.student_id:
                curr.student = student
                print("Student updated successfully.")
                return True
            curr = curr.next
        print("Student not found.")
        return False

    # ------------------------
    # SEARCH / SORT
    # ------------------------
    def search(self, by, key):
        """Search a student by ID or email and print timing."""
        t0 = perf_counter()
        curr = self.head
        while curr:
            if by == "id" and curr.student.student_id == key:
                print(f"Search took {(perf_counter() - t0) * 1000:.2f} ms")
                return curr.student
            if by == "email" and curr.student.email.lower() == key.lower():
                print(f"Search took {(perf_counter() - t0) * 1000:.2f} ms")
                return curr.student
            curr = curr.next
        print(f"Search took {(perf_counter() - t0) * 1000:.2f} ms")
        return None

    def sort(self, by, reverse=False):
        """Return sorted list of students by name, marks, or id."""
        students = self.to_list()
        t0 = perf_counter()

        if by == "name":
            # Sort by last, then first name, then ID as tie-breaker
            students.sort(key=lambda s: (s.last_name.lower(), s.first_name.lower(), s.student_id), reverse=reverse)
        elif by == "marks":
            # Sort by marks, then ID as tie-breaker
            students.sort(key=lambda s: (s.marks, s.student_id), reverse=reverse)
        elif by == "id":
            # Direct ID sort if needed
            students.sort(key=lambda s: s.student_id, reverse=reverse)
        else:
            print("Invalid sort key. Use 'name', 'marks', or 'id'.")
            return []

        print(f"Sort took {(perf_counter() - t0) * 1000:.2f} ms")
        return students

    # ------------------------
    # UTILITIES
    # ------------------------
    def to_list(self):
        """Convert linked list to a Python list of Student objects."""
        result = []
        curr = self.head
        while curr:
            result.append(curr.student)
            curr = curr.next
        return result

    def __len__(self):
        """Return number of students in the list."""
        return len(self.to_list())

    def fill_missing_grades(self, persist: bool = False):
        """
        Assign grade letters for any students with blank grade fields,
        using their marks and GRADE_SCALE. Optionally persist to CSV.
        """
        changed = False
        curr = self.head
        while curr:
            if not curr.student.grade:
                curr.student.grade = _grade_from_marks(curr.student.marks)
                changed = True
            curr = curr.next
        if changed and persist:
            self.save_all()
        return changed

    def print_table(self, snapshot=None):
        """
        Pretty-print students with dynamic column widths.
        If 'snapshot' is provided (list[Student]), print that list; else print all.
        Auto-fills blank grades for display.
        """
        items = snapshot if snapshot is not None else self.to_list()
        if not items:
            print("(No students found)\n")
            return

        # Ensure a grade is shown for each row
        for s in items:
            if not s.grade:
                s.grade = _grade_from_marks(s.marks)

        # Dynamic widths (emails can be long)
        name_w   = max(26, max(len(f"{s.first_name} {s.last_name}") for s in items))
        email_w  = max(40, max(len(s.email) for s in items))
        course_w = max(10, max(len(s.course_id) for s in items))

        line = "-" * (10 + name_w + email_w + course_w + 8 + 8)
        print(line)
        print(f"{'ID':<10}{'Name':<{name_w}}{'Email':<{email_w}}{'Course':<{course_w}}{'Grade':<8}{'Marks':<8}")
        print(line)
        for s in items:
            full_name = f"{s.first_name} {s.last_name}"
            print(f"{s.student_id:<10}{full_name:<{name_w}}{s.email:<{email_w}}{s.course_id:<{course_w}}{(s.grade or '-'): <8}{s.marks:<8}")
        print(line)
        avg = sum(s.marks for s in items) / len(items)
        print(f"Total: {len(items)}   Average Marks: {avg:.2f}\n")

    # ------------------------
    # FILE I/O
    # ------------------------
    @staticmethod
    def ensure_csv():
        """Ensure data folder and CSV file exist."""
        os.makedirs(os.path.dirname(FILE_STUDENTS), exist_ok=True)
        if not os.path.exists(FILE_STUDENTS):
            with open(FILE_STUDENTS, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(HEADERS)

    @classmethod
    def load_all(cls):
        """Load all student records from CSV into a linked list."""
        cls.ensure_csv()
        insta = cls()
        with open(FILE_STUDENTS, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row or not any((v or "").strip() for v in row.values()):
                    continue  # skip empty lines
                stu = Student(
                    row["student_id"],
                    row["first_name"],
                    row["last_name"],
                    row["email"],
                    row["course_id"],
                    row.get("grade") or "",
                    int((row["marks"] or "0").strip()),
                )
                insta.append(stu)
        return insta

    def save_all(self):
        """Save all student records from linked list to CSV."""
        with open(FILE_STUDENTS, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=HEADERS)
            writer.writeheader()
            for s in self.to_list():
                writer.writerow({
                    "student_id": s.student_id,
                    "first_name": s.first_name,
                    "last_name": s.last_name,
                    "email": s.email,
                    "course_id": s.course_id,
                    "grade": s.grade,
                    "marks": s.marks,
                })


if __name__ == "__main__":
    students = StudentLinkedList.load_all()
    # Optional quick demo:
    students.fill_missing_grades(persist=True)

