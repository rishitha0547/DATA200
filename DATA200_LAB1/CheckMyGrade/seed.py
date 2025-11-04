# seed_data.py
# Utility script to (optionally) wipe the /data folder and seed demo data
# for the CheckMyGrade console app. Creates courses, grades, professors,
# students, and login users with encrypted passwords.

import os
import glob

from Models.Courses import Course, CourseLinkedList
from Models.Grades import Grade, GradeLinkedList
from Models.Professors import Professor, ProfessorLinkedList
from Models.Students import Student, StudentLinkedList
from Models.Login import LoginLinkedList

# ---- Config ----
DATA_DIR = "data"
RESET_FILES = True  # Set False to keep any existing CSVs and append/merge data


def clear_data_folder():
    """
    Delete every file inside DATA_DIR.
    Ensures a clean slate before writing fresh CSVs.
    """
    os.makedirs(DATA_DIR, exist_ok=True)
    for path in glob.glob(os.path.join(DATA_DIR, "*")):
        try:
            os.remove(path)
            print(f"Deleted: {path}")
        except Exception as e:
            # Non-fatal: keep going even if one file can’t be removed
            print(f"Could not delete {path}: {e}")
    print("Old data cleared.\n")


# ---------- Seed helpers with your exact style of data ----------

def seed_courses():
    """
    Create 20 Course rows: DATA201..DATA220 with alternating 3/4 credits.
    Writes to courses.csv via CourseLinkedList.save_all().
    """
    names = [
        "Intro to data", "Python for DS", "Statistics I", "Statistics II", "Databases",
        "data Warehousing", "ML Basics", "ML Intermediate", "Deep Learning", "NLP",
        "Computer Vision", "Big data", "data Visualization", "Cloud data", "MLOps",
        "Time Series", "Recommenders", "Optimization", "A/B Testing", "Ethics in AI"
    ]
    ll = CourseLinkedList()
    for i, name in enumerate(names):
        cid = f"DATA{201+i}"                 # DATA201 ... DATA220
        credits = 3 if i % 2 == 0 else 4     # simple variety
        desc = f"{name} ({cid})"
        ll.append(Course(cid, name, credits, desc))
    ll.save_all()
    print("Seeded courses.csv (20 rows)")
    return ll


def seed_grades():
    """
    Create 5 grade-band rules A–F with inclusive numeric ranges.
    Writes to grades.csv.
    """
    ll = GradeLinkedList()
    rows = [
        Grade("G1", "A", 90, 100),
        Grade("G2", "B", 80, 89),
        Grade("G3", "C", 70, 79),
        Grade("G4", "D", 60, 69),
        Grade("G5", "F", 0, 59),
    ]
    for g in rows:
        ll.append(g)
    ll.save_all()
    print("Seeded grades.csv (5 rows)")
    return ll


def seed_professors():
    """
    Create 20 Professors P1001..P1020, each mapped 1:1 to DATA201..DATA220.
    Rotates through ranks: Assistant, Associate, Professor.
    Writes to professors.csv.
    """
    firsts = ["Alex","Sam","Taylor","Jordan","Casey","Riley","Morgan","Avery","Bailey","Cameron",
              "Drew","Elliot","Harper","Jamie","Kai","Logan","Parker","Quinn","Reese","Sydney"]
    lasts  = ["Lee","Patel","Kim","Brown","Garcia","Nguyen","Singh","Lopez","Davis","Martinez",
              "Hernandez","Wilson","Anderson","Thomas","Jackson","White","Harris","Lewis","Walker","Young"]
    ranks  = ["Assistant Professor","Associate Professor","Professor"]

    ll = ProfessorLinkedList()
    for i in range(20):
        pid = f"P{1001+i}"                   # P1001 ... P1020
        name = f"{firsts[i]} {lasts[i]}"
        rank = ranks[i % len(ranks)]
        cid = f"DATA{201+i}"                 # match course
        ll.append(Professor(pid, name, rank, cid))
    ll.save_all()
    print("Seeded professors.csv (20 rows)")
    return ll


def seed_students():
    """
    Create 20 Students S1001..S1020, each tied to DATA201..DATA220.
    Grades are left blank (can be computed later from marks/grade bands).
    Writes to students.csv.
    """
    firsts = ["Ava","Liam","Olivia","Noah","Emma","Elijah","Sophia","Mateo","Isabella","Lucas",
              "Mia","Mason","Amelia","Leo","Harper","James","Evelyn","Benjamin","Luna","Ethan"]
    lasts  = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Rodriguez","Martinez",
              "Hernandez","Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin"]
    # A spread of marks to produce different grades
    marks  = [95,91,88,84,79,76,73,69,65,98,92,86,81,77,74,71,67,63,90,83]

    ll = StudentLinkedList()
    for i in range(20):
        sid = f"S{1001+i}"                   # S1001 ... S1020
        first, last = firsts[i], lasts[i]
        email = f"{first.lower()}.{last.lower()}@student.example.edu"
        course_id = f"DATA{201+i}"
        grade = ""                           # computed later if needed
        m = marks[i]
        ll.append(Student(sid, first, last, email, course_id, grade, m))
    ll.save_all()
    print("Seeded students.csv (20 rows)")
    return ll


def seed_login():
    """
    Create login users for:
      - every student (role=student; email=student email)
      - every professor (role=professor; email='first.last@faculty.example.edu')
      - one admin account (admin@example.edu; role=admin)
    All users get default password 'Welcome123' (encrypted by LoginLinkedList).
    Writes to login.csv as register() is called.
    """
    default_password = "Welcome123"
    logins = LoginLinkedList()  # fresh list; register() persists entries
    created = 0

    # Students -> use their student emails
    students = StudentLinkedList.load_all().to_list()
    for s in students:
        if logins.register(s.email, default_password, "student"):
            created += 1

    # Professors -> synthesize emails from names
    profs = ProfessorLinkedList.load_all().to_list()
    for p in profs:
        email = f"{p.professor_name.lower().replace(' ', '.')}@faculty.example.edu"
        if logins.register(email, default_password, "professor"):
            created += 1

    # Admin user
    if logins.register("admin@example.edu", default_password, "admin"):
        created += 1

    print(f"Seeded login.csv ({created} users) with encrypted passwords and roles")


def main():
    """
    Orchestrate seeding in dependency order:
      1) grades  2) courses  3) professors  4) students  5) login users
    Optionally purge old CSVs first if RESET_FILES is True.
    """
    if RESET_FILES:
        clear_data_folder()

    # Seed in an order that keeps foreign keys consistent
    seed_grades()
    seed_courses()
    seed_professors()
    seed_students()
    seed_login()

    # Final summary
    print("\nSeeding complete.")
    print("→ 20 Courses, 20 Professors, 20 Students written.")
    print("→ 5 Grade ranges (A–F).")
    print("→ Login users for all students & professors + admin (role set).")
    print("→ Default password for all accounts: Welcome123")


if __name__ == "__main__":
    # Run from CLI: python seed_data.py
    main()
