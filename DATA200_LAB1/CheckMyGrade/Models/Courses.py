import csv
import os
from time import perf_counter

# --- File path and CSV headers for courses ---
FILE_COURSES = "data/courses.csv"
HEADERS = ["course_id", "course_name", "credits", "description"]


# =========================
#  COURSE CLASS
# =========================
class Course:
    """
    Represents a single course record.

    Required per spec:
      - course_id must be non-null and unique (uniqueness enforced in the list).
      - course_name and credits are stored; description is optional.
    """
    def __init__(self, course_id, course_name, credits, description=""):
        # Validation: non-empty course_id
        if not str(course_id).strip():
            raise ValueError("course_id cannot be empty")

        # Initialize fields
        self.course_id = str(course_id).strip()
        self.course_name = (course_name or "").strip()

        # Normalize and validate credits
        c = int(credits)
        if c < 0:
            raise ValueError("credits must be >= 0")
        self.credits = c

        # Optional description
        self.description = (description or "").strip()


# =========================
#  LINKED LIST NODE
# =========================
class CourseNode:
    """Node wrapper to store a Course in a singly linked list."""
    def __init__(self, course: Course):
        self.course = course
        self.next = None


# =========================
#  COURSE LINKED LIST
# =========================
class CourseLinkedList:
    """
    Singly linked list to manage Course records.

    Provides:
      - append/delete/update (add/delete/modify)
      - search with timing (by id or exact name)
      - sort (by id/name/credits)
      - print_table() to display records
      - CSV persistence (ensure_csv, load_all, save_all)
    """
    def __init__(self):
        self.head = None  # pointer to first node

    # ------------------------
    # ADD / DELETE / UPDATE
    # ------------------------
    def append(self, course: Course):
        """
        Add a new course if the ID is unique.
        Returns True on success, False if duplicate id.
        """
        if not self.head:
            self.head = CourseNode(course)
            return True

        curr = self.head
        # Traverse to end; check for duplicates along the way
        while curr.next:
            if curr.course.course_id == course.course_id:
                print("Duplicate course_id found.")
                return False
            curr = curr.next

        # Final node duplicate check
        if curr.course.course_id == course.course_id:
            print("Duplicate course_id found.")
            return False

        curr.next = CourseNode(course)
        return True

    def delete(self, course_id):
        """
        Delete a course by ID.
        Returns True if deleted, False if not found.
        """
        curr = self.head
        prev = None
        while curr:
            if curr.course.course_id == course_id:
                # Relink to remove node
                if prev:
                    prev.next = curr.next
                else:
                    self.head = curr.next
                print("Course deleted successfully.")
                return True
            prev = curr
            curr = curr.next
        print("Course not found.")
        return False

    def update(self, course: Course):
        """
        Update an existing course (matched by id).
        Returns True if updated, False if not found.
        """
        curr = self.head
        while curr:
            if curr.course.course_id == course.course_id:
                curr.course = course
                print("Course updated successfully.")
                return True
            curr = curr.next
        print("Course not found.")
        return False

    # ------------------------
    # SEARCH / SORT
    # ------------------------
    def search(self, key):
        """
        Search for a course by id OR by exact course_name.
        Prints the time taken and returns the Course if found, else None.
        """
        t0 = perf_counter()
        curr = self.head
        key_l = key.lower()
        while curr:
            if (curr.course.course_id.lower() == key_l or
                curr.course.course_name.lower() == key_l):
                print(f"Search took {(perf_counter() - t0) * 1000:.2f} ms")
                return curr.course
            curr = curr.next
        print(f"Search took {(perf_counter() - t0) * 1000:.2f} ms")
        return None

    def to_list(self):
        """Convert the linked list to a Python list of Course objects."""
        courses = []
        curr = self.head
        while curr:
            courses.append(curr.course)
            curr = curr.next
        return courses

    def sort(self, by="id", reverse=False):
        """
        Return a NEW list of Course objects sorted by:
          - 'id' (default), 'name', or 'credits'
        """
        courses = self.to_list()
        t0 = perf_counter()
        if by == "id":
            key_func = lambda c: c.course_id
        elif by == "name":
            key_func = lambda c: c.course_name.lower()
        elif by == "credits":
            key_func = lambda c: c.credits
        else:
            key_func = lambda c: c.course_id
        sorted_list = sorted(courses, key=key_func, reverse=reverse)
        print(f"Sort took {(perf_counter() - t0) * 1000:.2f} ms")
        return sorted_list

    def print_table(self, snapshot=None):
        items = snapshot if snapshot is not None else self.to_list()
        if not items:
            print("(No courses found)\n")
            return

        id_w = max(10, max(len(c.course_id) for c in items))
        name_w = max(28, max(len(c.course_name) for c in items))
        cred_w = 8
        desc_w = max(24, max(len(c.description) for c in items))

        line = "-" * (id_w + name_w + cred_w + desc_w)
        print(line)
        print(f"{'ID':<{id_w}}{'Name':<{name_w}}{'Credits':<{cred_w}}{'Description':<{desc_w}}")
        print(line)
        for c in items:
            print(f"{c.course_id:<{id_w}}{c.course_name:<{name_w}}{str(c.credits):<{cred_w}}{c.description:<{desc_w}}")
        print(line)
        print(f"Total courses: {len(items)}\n")

    # ------------------------
    # FILE I/O
    # ------------------------
    @staticmethod
    def ensure_csv():
        """Ensure the data folder and courses.csv exist with headers."""
        os.makedirs(os.path.dirname(FILE_COURSES), exist_ok=True)
        if not os.path.exists(FILE_COURSES):
            with open(FILE_COURSES, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(HEADERS)

    @classmethod
    def load_all(cls):
        """
        Load all courses from CSV into a CourseLinkedList.
        Skips empty/bad rows but continues processing others.
        """
        cls.ensure_csv()
        insta = cls()
        with open(FILE_COURSES, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row or not any((v or "").strip() for v in row.values()):
                    continue  # skip empty lines
                try:
                    course = Course(
                        (row["course_id"] or "").strip(),
                        (row["course_name"] or "").strip(),
                        int((row["credits"] or "0").strip()),
                        (row.get("description") or "").strip()
                    )
                    insta.append(course)
                except (KeyError, ValueError):
                    # Ignore malformed rows and continue
                    continue
        return insta

    def save_all(self):
        """Write all current courses from the linked list to CSV."""
        with open(FILE_COURSES, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=HEADERS)
            writer.writeheader()
            for c in self.to_list():
                writer.writerow({
                    "course_id": c.course_id,
                    "course_name": c.course_name,
                    "credits": c.credits,
                    "description": c.description
                })



if __name__ == "__main__":
    courses = CourseLinkedList.load_all()
