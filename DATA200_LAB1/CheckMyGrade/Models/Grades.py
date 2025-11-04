import csv
import os
from time import perf_counter

# --- File path and CSV headers for grades ---
FILE_GRADES = "data/grades.csv"
HEADERS = ["grade_id", "grade", "min_mark", "max_mark"]


# =========================
#  GRADE CLASS
# =========================
class Grade:
    """
    Represents a single grade rule with an ID, letter grade, and inclusive marks range.

    Per spec:
      - grade_id must be non-null (uniqueness is enforced in the linked list).
      - grade is a letter like A/B/C...
      - min_mark/max_mark define the inclusive range for this grade and must be 0..100.
    """
    def __init__(self, grade_id, grade, min_mark, max_mark):
        # Validation: non-empty ID
        if not str(grade_id).strip():
            raise ValueError("grade_id cannot be empty")

        # Initialize fields
        self.grade_id = str(grade_id).strip()
        self.grade = (grade or "").strip().upper()
        self.min_mark = int(min_mark)
        self.max_mark = int(max_mark)

        # Range validations
        if not (0 <= self.min_mark <= 100 and 0 <= self.max_mark <= 100):
            raise ValueError("Marks must be 0 to 100")
        if self.min_mark > self.max_mark:
            raise ValueError("min_mark cannot be greater than max_mark")


# =========================
#  LINKED LIST NODE
# =========================
class GradeNode:
    """Node wrapper to store a Grade in a singly linked list."""
    def __init__(self, grade: Grade):
        self.grade = grade
        self.next = None


# =========================
#  GRADE LINKED LIST
# =========================
class GradeLinkedList:
    """
    Singly linked list to manage Grade rules.

    Provides:
      - append/delete/update (add/delete/modify)
      - search by grade_id
      - find_by_marks(mark) → matching Grade by range
      - print_table() to display all grade rules
      - CSV persistence (ensure_csv, load_all, save_all)
      - display_grade_report() wrapper for printing
    """
    def __init__(self):
        self.head = None  # pointer to first node

    # ------------------------
    # ADD / DELETE / UPDATE
    # ------------------------
    def append(self, grade: Grade):
        """
        Add a new grade rule if the grade_id is unique.
        Returns True on success, False if duplicate id.
        """
        if not self.head:
            self.head = GradeNode(grade)
            return True

        curr = self.head
        # Traverse to end; check for duplicates on the way
        while curr.next:
            if curr.grade.grade_id == grade.grade_id:
                print("Duplicate grade_id found.")
                return False
            curr = curr.next

        # Final node duplicate check
        if curr.grade.grade_id == grade.grade_id:
            print("Duplicate grade_id found.")
            return False

        curr.next = GradeNode(grade)
        return True

    def delete(self, grade_id):
        """
        Delete a grade rule by grade_id.
        Returns True if deleted, False if not found.
        """
        curr = self.head
        prev = None
        while curr:
            if curr.grade.grade_id == grade_id:
                if prev:
                    prev.next = curr.next
                else:
                    self.head = curr.next
                print("Grade deleted.")
                return True
            prev = curr
            curr = curr.next
        print("Grade not found.")
        return False

    def update(self, grade: Grade):
        """
        Update an existing grade rule matched by grade_id.
        Returns True if updated, False if not found.
        """
        curr = self.head
        while curr:
            if curr.grade.grade_id == grade.grade_id:
                curr.grade = grade
                print("Grade updated.")
                return True
            curr = curr.next
        print("Grade not found.")
        return False

    # ------------------------
    # LOOKUPS
    # ------------------------
    def search(self, grade_id):
        """Return a Grade by grade_id, or None if not found."""
        curr = self.head
        while curr:
            if curr.grade.grade_id == grade_id:
                return curr.grade
            curr = curr.next
        return None

    def find_by_marks(self, mark):
        """
        Return the Grade whose [min_mark, max_mark] includes 'mark',
        or None if no matching range exists.
        """
        curr = self.head
        while curr:
            if curr.grade.min_mark <= mark <= curr.grade.max_mark:
                return curr.grade
            curr = curr.next
        return None

    # ------------------------
    # DISPLAY
    # ------------------------
    def to_list(self):
        """Convert the linked list to a Python list of Grade objects."""
        grades = []
        curr = self.head
        while curr:
            grades.append(curr.grade)
            curr = curr.next
        return grades

    def print_table(self, snapshot=None):
        items = snapshot if snapshot is not None else self.to_list()
        if not items:
            print("(No grades set up)\n")
            return

        id_w = max(8, max(len(g.grade_id) for g in items))
        gr_w = max(8, max(len(g.grade) for g in items))
        min_w = max(6, max(len(str(g.min_mark)) for g in items))
        max_w = max(6, max(len(str(g.max_mark)) for g in items))

        line = "-" * (id_w + gr_w + min_w + max_w)
        print(line)
        print(f"{'ID':<{id_w}}{'Grade':<{gr_w}}{'Min':<{min_w}}{'Max':<{max_w}}")
        print(line)
        for g in items:
            print(f"{g.grade_id:<{id_w}}{g.grade:<{gr_w}}{g.min_mark:<{min_w}}{g.max_mark:<{max_w}}")
        print(line)
        print(f"Total: {len(items)}\n")

    def display_grade_report(self):
        """
        Load-to-display wrapper (kept minimal).
        Prints quick timing for loading current in-memory list,
        then prints the table of grade ranges.
        """
        t0 = perf_counter()
        grades = self.to_list()
        dt = (perf_counter() - t0) * 1000
        print(f"(Loaded {len(grades)} grade ranges in {dt:.2f} ms)")
        self.print_table()

    # ------------------------
    # FILE I/O
    # ------------------------
    @staticmethod
    def ensure_csv():
        """Ensure the data folder and grades.csv exist with headers."""
        os.makedirs(os.path.dirname(FILE_GRADES), exist_ok=True)
        if not os.path.exists(FILE_GRADES):
            with open(FILE_GRADES, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(HEADERS)

    @classmethod
    def load_all(cls):
        """
        Load all grade rules from CSV into a GradeLinkedList.
        Skips empty/malformed rows but continues processing others.
        """
        cls.ensure_csv()
        insta = cls()
        with open(FILE_GRADES, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row or not any((v or "").strip() for v in row.values()):
                    continue  # skip empty lines
                try:
                    grade = Grade(
                        (row["grade_id"] or "").strip(),
                        (row["grade"] or "").strip(),
                        int((row["min_mark"] or "0").strip()),
                        int((row["max_mark"] or "0").strip())
                    )
                    insta.append(grade)
                except Exception:
                    # Ignore malformed rows and continue
                    continue
        return insta

    def save_all(self):
        """Write all current grade rules from the linked list to CSV."""
        with open(FILE_GRADES, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=HEADERS)
            writer.writeheader()
            for g in self.to_list():
                writer.writerow({
                    "grade_id": g.grade_id,
                    "grade": g.grade,
                    "min_mark": g.min_mark,
                    "max_mark": g.max_mark
                })


if __name__ == "__main__":
    grades = GradeLinkedList.load_all()

