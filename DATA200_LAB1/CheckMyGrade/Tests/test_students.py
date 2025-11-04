import os
import csv
import unittest
from time import perf_counter

# Import the Students module (your Students.py)
from Models import Students as S

# -----------------------------
#   TEST FILE CONFIG
# -----------------------------
TEST_DIR = "data_test"  # Separate folder for testing data (keeps prod data safe)
TEST_STUDENTS_CSV = os.path.join(TEST_DIR, "students.csv")


class TestStudents(unittest.TestCase):
    """
    Unit tests for the Student and StudentLinkedList classes.
    Covers: add, update, delete, search, sort, and timing.
    """

    @classmethod
    def setUpClass(cls):
        """Executed once before all tests. Seeds a test CSV with 1000 student records."""

        # Redirect the Students module's CSV path to our test file
        S.FILE_STUDENTS = TEST_STUDENTS_CSV

        # Ensure directory exists
        os.makedirs(TEST_DIR, exist_ok=True)

        # Create a new CSV file with headers only
        with open(TEST_STUDENTS_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(S.HEADERS)

        # Seed 1000 student records for testing
        print("\n[SETUP] Seeding 1000 student records for testing...")
        ll = S.StudentLinkedList()

        for i in range(1000):
            sid = f"S{i+1:05d}"  # e.g., S00001, S00002, ...
            first = f"First{i}"
            last = f"Last{i}"
            email = f"{first.lower()}.{last.lower()}@example.edu"
            course = f"DATA{201 + (i % 5)}"  # cycle through 5 courses
            marks = 50 + (i % 51)  # range: 50–100
            grade = ""  # leave blank; system can auto-assign if needed

            # Append each new Student to the linked list
            ll.append(S.Student(sid, first, last, email, course, grade, marks))

        # Save the entire list to the test CSV
        ll.save_all()
        print("[SETUP] Students seeded.\n")

    def setUp(self):
        """Executed before each test. Reloads the list fresh from CSV."""
        self.ll = S.StudentLinkedList.load_all()

    # -------------------------------------------------------------
    #  TEST CASE 1 — Add / Update / Delete a single student record
    # -------------------------------------------------------------
    def test_add_update_delete_student(self):
        print("---- Testing Student Add / Update / Delete ----")

        # ---- Add new student ----
        s = S.Student("S99999", "Ada", "Lovelace", "ada@example.edu", "DATA201", "", 97)
        self.assertTrue(self.ll.append(s))  # should return True (unique ID)
        self.ll.save_all()
        print(" Added student S99999")

        # ---- Update the student ----
        ll2 = S.StudentLinkedList.load_all()  # reload to ensure persistence
        updated = S.Student("S99999", "Ada", "Lovelace", "ada@new.edu", "DATA202", "A", 99)
        self.assertTrue(ll2.update(updated))  # ensure update returns True
        ll2.save_all()
        print(" Updated student S99999")

        # ---- Verify updated data ----
        ll3 = S.StudentLinkedList.load_all()
        got = ll3.search("id", "S99999")
        self.assertIsNotNone(got)
        self.assertEqual(got.email, "ada@new.edu")
        self.assertEqual(got.course_id, "DATA202")

        # ---- Delete the student ----
        self.assertTrue(ll3.delete("S99999"))  # deletion should succeed
        ll3.save_all()
        print(" Deleted student S99999")

        # ---- Confirm deletion ----
        ll4 = S.StudentLinkedList.load_all()
        self.assertIsNone(ll4.search("id", "S99999"))  # student should not exist

    # -------------------------------------------------------------
    #  TEST CASE 2 — Load & Search Timing
    # -------------------------------------------------------------
    def test_load_and_search_timing(self):
        print("---- Testing Load & Search Timing ----")

        # Measure how long it takes to load all students
        t0 = perf_counter()
        ll = S.StudentLinkedList.load_all()
        load_ms = (perf_counter() - t0) * 1000

        # Search for a student near the end of the list (worst case)
        key = "S01000"
        t1 = perf_counter()
        res = ll.search("id", key)
        search_ms = (perf_counter() - t1) * 1000

        # Verify the record exists and print timing results
        self.assertIsNotNone(res)
        print(f" Load time: {load_ms:.2f} ms | Search('{key}') time: {search_ms:.2f} ms")

    # -------------------------------------------------------------
    #  TEST CASE 3 — Sorting functionality
    # -------------------------------------------------------------
    def test_sort_by_marks_and_email(self):
        print("---- Testing Sort by Marks and Email ----")

        # ---- Sort by marks (ascending) ----
        t0 = perf_counter()
        asc_marks = self.ll.sort("marks", reverse=False)
        ms1 = (perf_counter() - t0) * 1000

        # ---- Sort by marks (descending) ----
        t1 = perf_counter()
        desc_marks = self.ll.sort("marks", reverse=True)
        ms2 = (perf_counter() - t1) * 1000

        # Ensure both lists have at least one record
        self.assertGreaterEqual(len(asc_marks), 1)
        self.assertGreaterEqual(len(desc_marks), 1)

        # ---- Sort by email (for comparison / performance) ----
        items = self.ll.to_list()
        t2 = perf_counter()
        asc_email = sorted(items, key=lambda s: (s.email.lower(), s.student_id))
        ms3 = (perf_counter() - t2) * 1000

        # Confirm list is not empty
        self.assertGreaterEqual(len(asc_email), 1)

        # Print summary of sorting timings
        print(f" Sort marks ASC: {ms1:.2f} ms | marks DESC: {ms2:.2f} ms | email ASC: {ms3:.2f} ms")


# -------------------------------------------------------------
# Optional cleanup: remove test data after all tests complete
# -------------------------------------------------------------
    @classmethod
    def tearDownClass(cls):
        """Delete test data directory after tests to keep workspace clean."""
        if os.path.exists(TEST_DIR):
            for file in os.listdir(TEST_DIR):
                os.remove(os.path.join(TEST_DIR, file))
            os.rmdir(TEST_DIR)
            print("[CLEANUP] Removed test data directory.\n")


# Entry point: allows running tests directly via `python test_students.py`
if __name__ == "__main__":
    unittest.main()
