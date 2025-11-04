import csv
import os
from time import perf_counter

# --- File path and CSV headers for professors ---
FILE_PROFESSORS = "data/professors.csv"
HEADERS = ["professor_id", "professor_name", "rank", "course_id"]


# =========================
#  PROFESSOR CLASS
# =========================
class Professor:
    """
    Represents a single professor record.

    Per spec:
      - professor_id must be non-null (uniqueness enforced by the list).
      - Stores professor_name, rank, and the associated course_id.
    """
    def __init__(self, professor_id, professor_name, rank, course_id):
        # Validation: non-empty professor_id
        if not str(professor_id).strip():
            raise ValueError("professor_id cannot be empty")

        # Initialize fields
        self.professor_id = str(professor_id).strip()
        self.professor_name = (professor_name or "").strip()
        self.rank = (rank or "").strip()
        self.course_id = (course_id or "").strip()


# =========================
#  LINKED LIST NODE
# =========================
class ProfessorNode:
    """Node wrapper for a singly linked list of professors."""
    def __init__(self, professor: Professor):
        self.professor = professor
        self.next = None


# =========================
#  PROFESSOR LINKED LIST
# =========================
class ProfessorLinkedList:
    """
    Singly linked list to manage Professor records.

    Provides:
      - append/delete/update (add/delete/modify)
      - search with timing (by id or exact name)
      - sort (by id/name/rank)
      - print_table() to display records
      - CSV persistence (ensure_csv, load_all, save_all)
      - show_course_details_by_professor() (joins to courses)
    """
    def __init__(self):
        self.head = None  # pointer to first node

    # ------------------------
    # ADD / DELETE / UPDATE
    # ------------------------
    def append(self, professor: Professor):
        """
        Add a new professor if the ID is unique.
        Returns True on success, False if duplicate id.
        """
        if not self.head:
            self.head = ProfessorNode(professor)
            return True

        curr = self.head
        # Traverse to end; check for duplicates
        while curr.next:
            if curr.professor.professor_id == professor.professor_id:
                print("Duplicate professor_id found.")
                return False
            curr = curr.next

        # Final node duplicate check
        if curr.professor.professor_id == professor.professor_id:
            print("Duplicate professor_id found.")
            return False

        curr.next = ProfessorNode(professor)
        return True

    def delete(self, professor_id):
        """
        Delete a professor by ID.
        Returns True if deleted, False if not found.
        """
        curr = self.head
        prev = None
        while curr:
            if curr.professor.professor_id == professor_id:
                # Relink to remove node
                if prev:
                    prev.next = curr.next
                else:
                    self.head = curr.next
                print("Professor deleted.")
                return True
            prev = curr
            curr = curr.next
        print("Professor not found.")
        return False

    def update(self, professor: Professor):
        """
        Update an existing professor (matched by id).
        Returns True if updated, False if not found.
        """
        curr = self.head
        while curr:
            if curr.professor.professor_id == professor.professor_id:
                curr.professor = professor
                print("Professor details updated.")
                return True
            curr = curr.next
        print("Professor not found.")
        return False

    # ------------------------
    # SEARCH / SORT
    # ------------------------
    def search(self, by=None, key=None, partial: bool = False):
        """
        Search for a professor by 'id' or 'name'.
        Accepts either:
          - search("id", "P001")
          - search("P001")  # auto-tries id and name
        Prints elapsed time and returns the Professor or None.
        """
        t0 = perf_counter()

        # Support single-argument form: search("P001")
        if key is None and by is not None:
            key = by
            by = None

        if not key:
            print(f"Search took {(perf_counter() - t0) * 1000:.2f} ms")
            return None

        by = (by or "").strip().lower()
        target = key.strip().casefold()

        curr = self.head
        while curr:
            pid = curr.professor.professor_id.strip().casefold()
            pname = curr.professor.professor_name.strip().casefold()

            if by == "id":
                match = (pid == target) or (partial and target in pid)
            elif by == "name":
                match = (pname == target) or (partial and target in pname)
            else:
                # Fallback: try both
                match = (pid == target or pname == target) or (
                        partial and (target in pid or target in pname)
                )

            if match:
                print(f"Search took {(perf_counter() - t0) * 1000:.2f} ms")
                return curr.professor

            curr = curr.next

        print(f"Search took {(perf_counter() - t0) * 1000:.2f} ms")
        return None

    def to_list(self):
        """Convert the linked list to a Python list of Professor objects."""
        professors = []
        curr = self.head
        while curr:
            professors.append(curr.professor)
            curr = curr.next
        return professors

    def sort(self, by="id", reverse=False):
        """Return professors sorted by id, name, or rank (ID as tiebreaker)."""
        items = self.to_list()
        t0 = perf_counter()
        if by == "id":
            items.sort(key=lambda p: p.professor_id, reverse=reverse)
        elif by == "name":
            items.sort(key=lambda p: (p.professor_name.lower(), p.professor_id), reverse=reverse)
        elif by == "rank":
            items.sort(key=lambda p: (p.rank.lower(), p.professor_id), reverse=reverse)
        else:
            print("Invalid sort key. Use 'id', 'name', or 'rank'.")
            return []
        print(f"Sort took {(perf_counter() - t0) * 1000:.2f} ms")
        return items

    def print_table(self, snapshot=None):
        """
        Pretty-print with dynamic column widths so long names/ranks don't collide.
        If 'snapshot' is provided (list[Professor]), print that; else print all.
        """
        items = snapshot if snapshot is not None else self.to_list()
        if not items:
            print("(No professors found)\n")
            return

        id_w = max(10, max(len(p.professor_id) for p in items))
        name_w = max(26, max(len(p.professor_name) for p in items))
        rank_w = max(22, max(len(p.rank) for p in items))
        course_w = max(10, max(len(p.course_id) for p in items))

        total_w = id_w + name_w + rank_w + course_w
        line = "-" * total_w

        print(line)
        print(f"{'ID':<{id_w}}{'Name':<{name_w}}{'Rank':<{rank_w}}{'Course ID':<{course_w}}")
        print(line)
        for p in items:
            print(f"{p.professor_id:<{id_w}}{p.professor_name:<{name_w}}{p.rank:<{rank_w}}{p.course_id:<{course_w}}")
        print(line)
        print(f"Total professors: {len(items)}\n")

    # ------------------------
    # FILE I/O
    # ------------------------
    @staticmethod
    def ensure_csv():
        """Ensure the data folder and professors.csv exist with headers."""
        os.makedirs(os.path.dirname(FILE_PROFESSORS), exist_ok=True)
        if not os.path.exists(FILE_PROFESSORS):
            with open(FILE_PROFESSORS, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(HEADERS)

    @classmethod
    def load_all(cls):
        """
        Load all professors from CSV into a ProfessorLinkedList.
        Skips empty/bad rows but continues processing others.
        """
        cls.ensure_csv()
        insta = cls()
        with open(FILE_PROFESSORS, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row or not any((v or "").strip() for v in row.values()):
                    continue  # skip empty lines
                try:
                    prof = Professor(
                        (row["professor_id"] or "").strip(),
                        (row["professor_name"] or "").strip(),
                        (row["rank"] or "").strip(),
                        (row["course_id"] or "").strip()
                    )
                    insta.append(prof)
                except (KeyError, ValueError):
                    # Ignore malformed rows and continue
                    continue
        return insta

    def save_all(self):
        """Write all current professors from the linked list to CSV."""
        with open(FILE_PROFESSORS, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=HEADERS)
            writer.writeheader()
            for p in self.to_list():
                writer.writerow({
                    "professor_id": p.professor_id,
                    "professor_name": p.professor_name,
                    "rank": p.rank,
                    "course_id": p.course_id
                })

    # ------------------------
    # JOINED REPORT (Professor -> Course)
    # ------------------------
    def show_course_details_by_professor(self, professor_id, course_linked_list):
        """
        Print course details for a given professor by looking up the professor's course_id
        in the provided CourseLinkedList.
        """
        curr = self.head
        while curr:
            if curr.professor.professor_id == professor_id:
                print(f"\nProfessor: {curr.professor.professor_name} ({curr.professor.rank})")
                print(f"Course ID: {curr.professor.course_id}")
                # FIX: CourseLinkedList.search takes a single key (id or name), not ('id', key)
                course = course_linked_list.search(curr.professor.course_id)
                if course:
                    print(f"Course Name: {course.course_name}")
                    print(f"Credits: {course.credits}")
                    print(f"Description: {course.description}\n")
                else:
                    print("Course details not found in courses.csv.\n")
                return
            curr = curr.next
        print(f"No professor found with ID {professor_id}")



if __name__ == "__main__":
    professors = ProfessorLinkedList.load_all()

