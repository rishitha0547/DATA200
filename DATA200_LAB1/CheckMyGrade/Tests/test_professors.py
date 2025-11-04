import os
import csv
import unittest
from time import perf_counter
from Models import Professors as P  # import your Professors.py module


# -----------------------------
#   TEST FILE CONFIG
# -----------------------------
TEST_DIR = "data_test"  # test folder for safe data isolation
TEST_PROF_CSV = os.path.join(TEST_DIR, "professors.csv")  # path to test CSV


class TestProfessors(unittest.TestCase):
    """Unit tests for Professor and ProfessorLinkedList classes."""

    # -------------------------------------------------------------
    #  CLASS SETUP — runs once before all tests
    # -------------------------------------------------------------
    @classmethod
    def setUpClass(cls):
        # Redirect the CSV path used in the Professors module to our test CSV
        P.FILE_PROFESSORS = TEST_PROF_CSV

        # Ensure the test directory exists
        os.makedirs(TEST_DIR, exist_ok=True)

        # Create a new CSV file with headers only
        with open(TEST_PROF_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(P.HEADERS)

        # ---- Seed test data ----
        print("\n[SETUP] Seeding professors for testing...")
        ll = P.ProfessorLinkedList()

        for i in range(10):
            pid = f"P{i+1:04d}"  # e.g., P0001, P0002, ...
            name = f"Prof{i} Last{i}"  # professor names
            # Rotate ranks: Assistant / Associate / Professor
            rank = ["Assistant Professor", "Associate Professor", "Professor"][i % 3]
            cid = f"DATA{400+i}"  # sample course IDs
            # Append to linked list
            ll.append(P.Professor(pid, name, rank, cid))

        # Save seeded data to CSV file
        ll.save_all()
        print("[SETUP] Professors seeded.\n")

    # -------------------------------------------------------------
    #  PER-TEST SETUP — runs before each test
    # -------------------------------------------------------------
    def setUp(self):
        """Reload professor list from CSV before each test."""
        self.ll = P.ProfessorLinkedList.load_all()

    # -------------------------------------------------------------
    #  TEST CASE 1 — Add, Update, Delete
    # -------------------------------------------------------------
    def test_add_update_delete_professor(self):
        print("---- Testing Professor Add / Update / Delete ----")

        # ---- Add ----
        new_prof = P.Professor("P9999", "Alan Turing", "Professor", "DATA401")
        self.assertTrue(self.ll.append(new_prof))  # should return True if ID is unique
        self.ll.save_all()
        print(" Added professor P9999")

        # ---- Update ----
        ll2 = P.ProfessorLinkedList.load_all()  # reload to simulate persistence
        updated = P.Professor("P9999", "Alan Turing", "Associate Professor", "DATA402")
        self.assertTrue(ll2.update(updated))
        ll2.save_all()
        print(" Updated professor P9999")

        # ---- Delete ----
        ll3 = P.ProfessorLinkedList.load_all()
        self.assertTrue(ll3.delete("P9999"))
        ll3.save_all()
        print(" Deleted professor P9999")

    # -------------------------------------------------------------
    #  TEST CASE 2 — Search & Sort Timing
    # -------------------------------------------------------------
    def test_search_and_sort_timing(self):
        print("---- Testing Professor Search & Sort Timing ----")

        # ---- Search timing ----
        key = "P0005"  # search for a known professor ID
        t0 = perf_counter()  # start timing
        res = self.ll.search("id", key)  # search by ID
        search_ms = (perf_counter() - t0) * 1000  # measure elapsed time in ms
        self.assertIsNotNone(res)  # ensure result found
        print(f"Search('{key}') took {search_ms:.2f} ms")

        # ---- Sort timing ----
        for by in ("id", "name", "rank"):  # test all sort options
            t1 = perf_counter()  # start timing
            sorted_list = self.ll.sort(by, reverse=False)
            sort_ms = (perf_counter() - t1) * 1000  # elapsed time in ms
            self.assertGreaterEqual(len(sorted_list), 1)  # ensure not empty
            print(f"Sort by {by} ASC took {sort_ms:.2f} ms")


# Entry point to allow running directly with `python test_professors.py`
if __name__ == "__main__":
    unittest.main()
