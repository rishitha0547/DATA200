import os
import csv
import unittest
from time import perf_counter
from Models import Courses as C  # Import your Courses module


# -----------------------------
#   TEST FILE CONFIG
# -----------------------------
TEST_DIR = "data_test"  # test folder to isolate test data
TEST_COURSES_CSV = os.path.join(TEST_DIR, "courses.csv")


class TestCourses(unittest.TestCase):
    """Unit tests for Course and CourseLinkedList classes."""

    @classmethod
    def setUpClass(cls):
        """Executed once before all tests: sets up test CSV and seeds course data."""

        # Redirect course file path to test CSV
        C.FILE_COURSES = TEST_COURSES_CSV

        # Ensure test folder exists
        os.makedirs(TEST_DIR, exist_ok=True)

        # Initialize CSV with headers
        with open(TEST_COURSES_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(C.HEADERS)

        # Seed 10 example courses for testing
        print("\n[SETUP] Seeding courses for testing...")
        ll = C.CourseLinkedList()
        for i in range(10):
            cid = f"DATA{300+i}"  # course IDs: DATA300 .. DATA309
            name = f"Course {i}"
            credits = 3 + (i % 2)  # alternate between 3 and 4 credits
            desc = f"Desc {i}"
            ll.append(C.Course(cid, name, credits, desc))

        # Save test data to CSV
        ll.save_all()
        print("[SETUP] Courses seeded.\n")

    def setUp(self):
        """Reloads course list before each test (fresh start)."""
        self.ll = C.CourseLinkedList.load_all()

    # -------------------------------------------------------------
    #  TEST CASE 1 — Add, Update, Delete course
    # -------------------------------------------------------------
    def test_add_update_delete_course(self):
        print("---- Testing Course Add / Update / Delete ----")

        # ---- Add ----
        new_course = C.Course("DATA999", "Special", 4, "New course")
        self.assertTrue(self.ll.append(new_course))  # should return True
        self.ll.save_all()
        print(" Added course DATA999")

        # ---- Update ----
        ll2 = C.CourseLinkedList.load_all()
        updated = C.Course("DATA999", "Special v2", 3, "Updated")
        self.assertTrue(ll2.update(updated))
        ll2.save_all()
        print(" Updated course DATA999")

        # ---- Delete ----
        ll3 = C.CourseLinkedList.load_all()
        self.assertTrue(ll3.delete("DATA999"))
        ll3.save_all()
        print(" Deleted course DATA999")

    # -------------------------------------------------------------
    #  TEST CASE 2 — Search & Sort timing
    # -------------------------------------------------------------
    def test_search_and_sort_timing(self):
        print("---- Testing Course Search & Sort Timing ----")

        # ---- Search timing ----
        key = "DATA305"  # pick an existing course
        t0 = perf_counter()
        res = self.ll.search(key)  # should return a Course object
        search_ms = (perf_counter() - t0) * 1000
        self.assertIsNotNone(res)
        print(f" Search('{key}') took {search_ms:.2f} ms")

        # ---- Sort timing (by id, name, credits) ----
        for by in ("id", "name", "credits"):
            t1 = perf_counter()
            sorted_list = self.ll.sort(by, reverse=False)
            sort_ms = (perf_counter() - t1) * 1000
            self.assertGreaterEqual(len(sorted_list), 1)
            print(f" Sort by {by} ASC took {sort_ms:.2f} ms")


# Entry point to run this file directly
if __name__ == "__main__":
    unittest.main()
