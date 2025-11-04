# main.py
# Console entry point for CheckMyGrade. Provides menu-driven CRUD for
# Students, Courses, Professors, Grades, Login, plus reporting.

from Models.Students import Student, StudentLinkedList
from Models.Courses import Course, CourseLinkedList
from Models.Professors import Professor, ProfessorLinkedList
from Models.Grades import Grade, GradeLinkedList
from Models.Login import LoginLinkedList
from Services.reports import (
    report_course_wise,
    report_professor_wise,
    report_student,
)

# ======== Load data (singletons) ========
# Load once so all menus operate over the same in-memory linked lists.
STUDENTS = StudentLinkedList.load_all()
COURSES  = CourseLinkedList.load_all()
PROFS    = ProfessorLinkedList.load_all()
GRADES   = GradeLinkedList.load_all()
LOGINS   = LoginLinkedList.load_all()


# ======== Helper Functions ========
def get_non_empty_input(prompt):
    """
    Keep asking until the user enters a non-blank value.
    Returns the trimmed string.
    """
    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("Input cannot be empty. Please try again.")

def get_int_input(prompt, min_val=None, max_val=None, allow_blank=False, default=None):
    """
    Prompt for an integer with optional [min_val, max_val] constraints.
    If allow_blank is True and user presses Enter, returns `default`.
    """
    while True:
        val = input(prompt).strip()
        if allow_blank and val == "":
            return default
        try:
            intval = int(val)
            if (min_val is not None and intval < min_val) or (max_val is not None and intval > max_val):
                low = f"{min_val}" if min_val is not None else "-∞"
                high = f"{max_val}" if max_val is not None else "+∞"
                print(f"Input must be between {low} and {high}.")
                continue
            return intval
        except ValueError:
            print("Invalid input, please enter a number.")

def confirm_prompt(prompt):
    """Simple yes/no confirmation. Returns True for 'y', False otherwise."""
    choice = input(prompt + " (y/n): ").strip().lower()
    return choice == 'y'


# ======== STUDENT MENU ========
def student_menu():
    """CRUD + search/sort UI for students."""
    while True:
        print("\n**** STUDENT MANAGEMENT MENU ****")
        print("1. View all students")
        print("2. Add a new student")
        print("3. Search for a student")
        print("4. Update a student")
        print("5. Delete a student")
        print("6. Sort students")
        print("7. Back to Main Menu")

        choice = input("Enter your choice (1-7): ").strip()

        if choice == '1':
            # Pretty table of all students
            STUDENTS.print_table()

        elif choice == '2':
            # Gather fields and append
            sid = get_non_empty_input("Student ID: ")
            first = get_non_empty_input("First name: ")
            last = get_non_empty_input("Last name: ")
            email = get_non_empty_input("Email: ")
            course = get_non_empty_input("Course ID: ")
            grade = input("Grade (optional): ").strip().upper()
            marks = get_int_input("Marks (0-100): ", 0, 100)
            try:
                new_student = Student(sid, first, last, email, course, grade, marks)
                if STUDENTS.append(new_student):
                    STUDENTS.save_all()
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == '3':
            # Search by id or email (exact match)
            by = input("Search by ID or Email? (id/email): ").strip().lower()
            if by in ('id', 'email'):
                key = get_non_empty_input("Enter the search key: ")
                result = STUDENTS.search(by, key)
                if result:
                    print("\nMatch found:")
                    print(f"ID: {result.student_id}  Name: {result.first_name} {result.last_name}")
                    print(f"Email: {result.email}  Course: {result.course_id}  "
                          f"Grade: {result.grade or '-'}  Marks: {result.marks}\n")
                else:
                    print("No matching student found.")
            else:
                print("Invalid search type. Please use 'id' or 'email'.")

        elif choice == '4':
            # Update existing record (blank input keeps old value)
            sid = get_non_empty_input("Enter ID of student to update: ")
            existing = STUDENTS.search("id", sid)
            if existing:
                print("Enter new details (leave blank to keep current value):")
                first = input(f"First name [{existing.first_name}]: ").strip() or existing.first_name
                last = input(f"Last name [{existing.last_name}]: ").strip() or existing.last_name
                email = input(f"Email [{existing.email}]: ").strip() or existing.email
                course = input(f"Course ID [{existing.course_id}]: ").strip() or existing.course_id
                grade = input(f"Grade [{existing.grade or '-'}]: ").strip().upper() or existing.grade
                # Marks input with safe fallback
                marks_str = input(f"Marks [{existing.marks}]: ").strip()
                if marks_str:
                    try:
                        marks = int(marks_str)
                        if not (0 <= marks <= 100):
                            print("Marks must be between 0 and 100. Keeping old value.")
                            marks = existing.marks
                    except ValueError:
                        print("Invalid marks; keeping old value.")
                        marks = existing.marks
                else:
                    marks = existing.marks
                try:
                    updated_student = Student(sid, first, last, email, course, grade, marks)
                    if STUDENTS.update(updated_student):
                        STUDENTS.save_all()
                except ValueError as e:
                    print(f"Error: {e}")
            else:
                print("Student not found.")

        elif choice == '5':
            # Delete record after confirmation
            sid = get_non_empty_input("Enter ID of student to delete: ")
            if confirm_prompt(f"Are you sure you want to delete {sid}?"):
                if STUDENTS.delete(sid):
                    STUDENTS.save_all()
            else:
                print("Delete cancelled.")

        elif choice == '6':
            # Sort on chosen key and print a snapshot
            by = input("Sort by 'name', 'marks', or 'id': ").strip().lower()
            if by in ('name', 'marks', 'id'):
                order = input("Order Ascending or Descending? (a/d): ").strip().lower()
                reverse = (order == 'd')
                sorted_students = STUDENTS.sort(by, reverse)
                STUDENTS.print_table(sorted_students)
            else:
                print("Invalid sort key. Use 'name', 'marks', or 'id'.")

        elif choice == '7':
            print("Returning to main menu...")
            break

        else:
            print("Invalid option, please try again.")


# ======== COURSES MENU ========
def courses_menu():
    """CRUD + search/sort UI for courses."""
    while True:
        print("\n**** COURSES MANAGEMENT MENU ****")
        print("1. View all courses")
        print("2. Add a new course")
        print("3. Search for a course")
        print("4. Update a course")
        print("5. Delete a course")
        print("6. Sort courses")
        print("7. Back to Main Menu")

        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            COURSES.print_table()

        elif choice == "2":
            # Create and append a course
            cid = get_non_empty_input("Course ID: ")
            name = get_non_empty_input("Course name: ")
            credits = get_int_input("Credits (integer >= 0): ", min_val=0)
            desc = input("Description (optional): ").strip()
            try:
                c = Course(cid, name, credits, desc)
                if COURSES.append(c):
                    COURSES.save_all()
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "3":
            # Search by id or exact name (CourseLinkedList.search does both)
            key = get_non_empty_input("Search by Course ID or exact Course Name: ")
            res = COURSES.search(key)
            if res:
                print(f"\nID: {res.course_id}  Name: {res.course_name}  Credits: {res.credits}\nDesc: {res.description}\n")
            else:
                print("No matching course found.")

        elif choice == "4":
            # Update existing course
            cid = get_non_empty_input("Enter Course ID to update: ")
            existing = COURSES.search(cid)
            if not existing:
                print("Course not found.")
                continue

            print("Enter new details (leave blank to keep current value):")
            name_in = input(f"Course name [{existing.course_name}]: ").strip()
            name = name_in or existing.course_name

            # Credits with validation
            cred_in = input(f"Credits [{existing.credits}]: ").strip()
            if cred_in:
                try:
                    credits = int(cred_in)
                    if credits < 0:
                        print("Credits must be >= 0. Keeping old value.")
                        credits = existing.credits
                except ValueError:
                    print("Invalid credits; keeping old value.")
                    credits = existing.credits
            else:
                credits = existing.credits

            desc = input(f"Description [{existing.description}]: ").strip() or existing.description
            try:
                updated = Course(cid, name, credits, desc)
                if COURSES.update(updated):
                    COURSES.save_all()
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "5":
            # Delete course with confirmation
            cid = get_non_empty_input("Enter Course ID to delete: ")
            if confirm_prompt(f"Are you sure you want to delete {cid}?"):
                if COURSES.delete(cid):
                    COURSES.save_all()
            else:
                print("Delete cancelled.")

        elif choice == "6":
            # Sort and print snapshot
            by = input("Sort by 'id', 'name', or 'credits': ").strip().lower()
            if by not in ("id", "name", "credits"):
                print("Invalid sort key. Use 'id', 'name', or 'credits'.")
                continue
            order = input("Order Ascending or Descending? (a/d): ").strip().lower()
            reverse = (order == "d")
            sorted_courses = COURSES.sort(by, reverse)
            if sorted_courses:
                print("-" * 90)
                print(f"{'ID':<12}{'Name':<40}{'Credits':<10}{'Description'}")
                print("-" * 90)
                for c in sorted_courses:
                    print(f"{c.course_id:<12}{c.course_name:<40}{c.credits:<10}{c.description}")
                print("-" * 90)
                print(f"Total courses: {len(sorted_courses)}\n")
            else:
                print("(No courses)")

        elif choice == "7":
            print("Returning to main menu...")
            break

        else:
            print("Invalid option, please try again.")


# ======== PROFESSORS MENU ========
def professor_menu():
    """CRUD + search/sort UI for professors."""
    while True:
        print("\n**** PROFESSOR MANAGEMENT MENU ****")
        print("1. View all professors")
        print("2. Add a new professor")
        print("3. Search for a professor")
        print("4. Update a professor")
        print("5. Delete a professor")
        print("6. Sort professors")
        print("7. Back to Main Menu")

        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            PROFS.print_table()

        elif choice == "2":
            # Create and append a professor record
            pid = get_non_empty_input("Professor ID: ")
            pname = get_non_empty_input("Professor Name: ")
            rank = get_non_empty_input("Rank (e.g., Assistant, Associate, Professor): ")
            course_id = get_non_empty_input("Course ID: ")
            try:
                prof = Professor(pid, pname, rank, course_id)
                if PROFS.append(prof):
                    PROFS.save_all()
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "3":
            # Search with optional partial matching
            by = input("Search by 'id' or 'name': ").strip().lower()
            if by not in ("id", "name"):
                print("Invalid search type. Use 'id' or 'name'.")
                continue
            key = get_non_empty_input("Enter search key: ")
            prof = PROFS.search(by, key, partial=True)  # partial=True enables substring matches
            if prof:
                print(f"\nID: {prof.professor_id}  Name: {prof.professor_name}  Rank: {prof.rank}  Course: {prof.course_id}\n")
            else:
                print("No matching professor found.")

        elif choice == "4":
            # Update existing professor
            pid = get_non_empty_input("Enter Professor ID to update: ")
            existing = PROFS.search("id", pid)
            if not existing:
                print("Professor not found.")
                continue

            print("Leave field blank to keep current value.")
            pname = input(f"Professor Name [{existing.professor_name}]: ").strip() or existing.professor_name
            rank = input(f"Rank [{existing.rank}]: ").strip() or existing.rank
            course_id = input(f"Course ID [{existing.course_id}]: ").strip() or existing.course_id
            try:
                updated_prof = Professor(pid, pname, rank, course_id)
                if PROFS.update(updated_prof):
                    PROFS.save_all()
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "5":
            # Delete professor with confirmation
            pid = get_non_empty_input("Enter Professor ID to delete: ")
            if confirm_prompt(f"Are you sure you want to delete {pid}?"):
                if PROFS.delete(pid):
                    PROFS.save_all()
            else:
                print("Delete cancelled.")

        elif choice == "6":
            # Sort and print snapshot
            by = input("Sort by 'id', 'name', or 'rank': ").strip().lower()
            if by not in ("id", "name", "rank"):
                print("Invalid sort key. Use 'id', 'name', or 'rank'.")
                continue
            order = input("Order Ascending or Descending? (a/d): ").strip().lower()
            reverse = (order == "d")

            # Reload to show a fresh snapshot, then sort and print
            prof_list = ProfessorLinkedList.load_all()
            sorted_profs = prof_list.sort(by=by, reverse=reverse)
            prof_list.print_table(sorted_profs)

        elif choice == "7":
            print("Returning to main menu...")
            break
        else:
            print("Invalid option, please try again.")


# ======== GRADES MENU ========
def grades_menu():
    """CRUD + lookup UI for grade bands (A–F)."""
    while True:
        print("\n**** GRADES MANAGEMENT MENU ****")
        print("1. View grade ranges")
        print("2. Add a grade range")
        print("3. Modify a grade range")
        print("4. Delete a grade range")
        print("5. Find grade by mark")
        print("6. Back to Main Menu")

        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            GRADES.display_grade_report()

        elif choice == "2":
            # Add a grade band with validation
            gid   = get_non_empty_input("Grade ID (e.g., G1): ")
            gname = get_non_empty_input("Grade letter (A/B/C/D/F): ").upper()
            mn    = get_int_input("Min mark (0-100): ", 0, 100)
            mx    = get_int_input("Max mark (0-100): ", 0, 100)
            if mn > mx:
                print("min_mark cannot be greater than max_mark.")
                continue
            try:
                g = Grade(gid, gname, mn, mx)
                if GRADES.append(g):
                    GRADES.save_all()
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "3":
            # Update an existing band (blank keeps old)
            gid = get_non_empty_input("Enter Grade ID to modify: ")
            current = GRADES.search(gid)
            if not current:
                print("Grade ID not found.")
                continue
            print(f"Current -> Grade:{current.grade}, Range:{current.min_mark}-{current.max_mark}")
            gname = input(f"New grade letter [{current.grade}]: ").strip().upper() or current.grade
            mn_in = input(f"New min mark [{current.min_mark}]: ").strip()
            mx_in = input(f"New max mark [{current.max_mark}]: ").strip()
            try:
                mn = current.min_mark if mn_in == "" else int(mn_in)
                mx = current.max_mark if mx_in == "" else int(mx_in)
            except ValueError:
                print("Marks must be integers.")
                continue
            if mn < 0 or mn > 100 or mx < 0 or mx > 100:
                print("Marks must be 0–100.")
                continue
            if mn > mx:
                print("min_mark cannot be greater than max_mark.")
                continue
            try:
                g = Grade(gid, gname, mn, mx)
                if GRADES.update(g):
                    GRADES.save_all()
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "4":
            # Delete band after confirmation
            gid = get_non_empty_input("Enter Grade ID to delete: ")
            if not confirm_prompt(f"Delete grade {gid}?"):
                print("Delete cancelled.")
                continue
            if GRADES.delete(gid):
                GRADES.save_all()

        elif choice == "5":
            # Quick lookup: map a numeric mark to a grade band
            mark = get_int_input("Enter mark (0-100): ", 0, 100)
            g = GRADES.find_by_marks(mark)
            if g:
                print(f"Mark {mark} => Grade {g.grade} (range {g.min_mark}-{g.max_mark})")
            else:
                print("No grade range covers that mark. Check your grade table.")

        elif choice == "6":
            print("Returning to main menu...")
            break
        else:
            print("Invalid option, please try again.")


# ======== LOGIN MENU ========
def login_menu():
    """Register, login, change password, logout, and list users."""
    while True:
        print("\n**** LOGIN MENU ****")
        print("1. Register user")
        print("2. Login")
        print("3. Change password")
        print("4. Logout")
        print("5. List users (admin view)")
        print("6. Back to Main Menu")

        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            # Create a user with encrypted password
            email = get_non_empty_input("Email: ").lower()
            pwd   = get_non_empty_input("Password: ")
            role  = input("Role (student/professor/admin) [student]: ").strip().lower() or "student"
            LOGINS.register(email, pwd, role)

        elif choice == "2":
            # Verify credentials (decrypts stored password)
            email = get_non_empty_input("Email: ").lower()
            pwd   = get_non_empty_input("Password: ")
            LOGINS.login(email, pwd)

        elif choice == "3":
            # Change password after verifying old one
            email = get_non_empty_input("Email: ").lower()
            oldp  = get_non_empty_input("Old password: ")
            newp  = get_non_empty_input("New password: ")
            LOGINS.change_password(email, oldp, newp)

        elif choice == "4":
            # Simple logout message
            email = get_non_empty_input("Email: ").lower()
            LOGINS.logout(email)

        elif choice == "5":
            # Admin-style listing (passwords shown encrypted & truncated)
            LOGINS.print_table()

        elif choice == "6":
            print("Returning to main menu...")
            break
        else:
            print("Invalid option, please try again.")


# ======== REPORTS MENU ========
def reports_menu():
    """Entry points into Services.reports to print summaries."""
    while True:
        print("\n**** REPORTS MENU ****")
        print("1. Course-wise report (all)")
        print("2. Course-wise report (one course)")
        print("3. Professor-wise report (all)")
        print("4. Professor-wise report (one professor)")
        print("5. Student-wise report (by ID or email)")
        print("6. Back")

        ch = input("Enter choice (1-6): ").strip()
        if ch == "1":
            report_course_wise(None)
        elif ch == "2":
            cid = input("Enter course_id (e.g., DATA201): ").strip()
            report_course_wise(cid)
        elif ch == "3":
            report_professor_wise(None)
        elif ch == "4":
            pid = input("Enter professor_id (e.g., P1001): ").strip()
            report_professor_wise(pid)
        elif ch == "5":
            key = input("Enter student_id or email: ").strip()
            report_student(key)
        elif ch == "6":
            break
        else:
            print("Invalid choice.")


# ======== ROOT MENU ========
def root_menu():
    """
    Top-level navigation loop.
    Routes to Students/Courses/Professors/Grades/Login/Reports menus.
    """
    while True:
        print("\n**** CHECKMYGRADE MAIN MENU ****")
        print("1. Students menu")
        print("2. Courses menu")
        print("3. Professors menu")
        print("4. Grades menu")
        print("5. Login menu")
        print("6. Reports menu")
        print("7. Exit")

        ch = input("Choose: ").strip()
        if ch == "1":
            student_menu()
        elif ch == "2":
            courses_menu()
        elif ch == "3":
            professor_menu()
        elif ch == "4":
            grades_menu()
        elif ch == "5":
            login_menu()
        elif ch == "6":
            reports_menu()
        elif ch == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid option, please try again.")


# Entry point
if __name__ == "__main__":
    # Launch the interactive console UI
    root_menu()
