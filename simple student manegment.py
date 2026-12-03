import sqlite3
import hashlib
import getpass
import os
import sys

# ================= DATABASE =================
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart_students.db")
db = sqlite3.connect(DB_PATH)
cur = db.cursor()

cur.execute("""CREATE TABLE IF NOT EXISTS students (
    roll TEXT PRIMARY KEY, name TEXT, branch TEXT, year TEXT,
    semester INTEGER, credits REAL, sgpa REAL, cgpa REAL)""")
cur.execute("CREATE TABLE IF NOT EXISTS admin (username TEXT PRIMARY KEY, password TEXT)")
db.commit()


# ================= LOGIN =================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def ask_password(prompt):
    """Shows * for each key typed on Windows; uses getpass elsewhere."""
    if os.name == "nt":
        import msvcrt
        print(prompt, end="", flush=True)
        chars = []
        while True:
            ch = msvcrt.getwch()
            if ch in ("\r", "\n"):
                print()
                return "".join(chars)
            if ch == "\x03":
                raise KeyboardInterrupt
            if ch == "\b":
                if chars:
                    chars.pop()
                    print("\b \b", end="", flush=True)
            else:
                chars.append(ch)
                print("*", end="", flush=True)
    return getpass.getpass(prompt)


def login():
    admin = cur.execute("SELECT * FROM admin").fetchone()

    if admin is None:
        print("=== First Setup: Create Admin Login ===")
        username = input("Create Username: ").strip()
        password = ask_password("Create Password: ")
        if not username or not password:
            print("Username and password cannot be empty.")
            sys.exit()
        cur.execute("INSERT INTO admin VALUES (?, ?)", (username, hash_password(password)))
        db.commit()
        admin = (username, hash_password(password))

    print("\n=== Login ===")
    for attempt in range(3):
        username = input("Username: ").strip()
        password = ask_password("Password: ")
        if username == admin[0] and hash_password(password) == admin[1]:
            print("Login successful.\n")
            return
        print(f"Wrong username or password. {2 - attempt} attempt(s) left.\n")

    print("Too many failed attempts.")
    sys.exit()


# ================= HELPERS =================
def print_records(records):
    if not records:
        print("No records found.")
        return
    line = "-" * 90
    print(line)
    print(f"{'Roll':<10}{'Name':<20}{'Branch':<12}{'Year':<8}"
          f"{'Sem':<6}{'Credits':<9}{'SGPA':<8}{'CGPA':<8}")
    print(line)
    for r in records:
        print(f"{r[0]:<10}{r[1]:<20}{r[2]:<12}{r[3]:<8}"
              f"{r[4]:<6}{r[5]:<9}{r[6]:<8}{r[7]:<8}")
    print(line)


def get_details():
    """Ask for all fields except roll. Returns None if numbers are invalid."""
    name = input("Name: ").strip()
    branch = input("Branch: ").strip()
    year = input("Year: ").strip()
    try:
        semester = int(input("Semester: "))
        credits = float(input("Credits: "))
        sgpa = float(input("SGPA: "))
        cgpa = float(input("CGPA: "))
    except ValueError:
        print("Error: Enter valid numeric values.")
        return None
    return name, branch, year, semester, credits, sgpa, cgpa


def find_student(roll):
    return cur.execute("SELECT * FROM students WHERE roll=?", (roll,)).fetchone()


# ================= FUNCTIONS =================
def add_student():
    roll = input("Roll No: ").strip()
    if not roll:
        print("Roll No is required.")
        return
    if find_student(roll):
        print("Error: Roll No already exists.")
        return
    details = get_details()
    if details is None:
        return
    if not details[0]:
        print("Name is required.")
        return
    cur.execute("INSERT INTO students VALUES (?,?,?,?,?,?,?,?)", (roll,) + details)
    db.commit()
    print("Student added successfully.")


def update_student():
    roll = input("Roll No to update: ").strip()
    record = find_student(roll)
    if not record:
        print("Student not found.")
        return
    print_records([record])
    print("Enter new details:")
    details = get_details()
    if details is None:
        return
    cur.execute("""UPDATE students SET name=?, branch=?, year=?, semester=?,
                   credits=?, sgpa=?, cgpa=? WHERE roll=?""", details + (roll,))
    db.commit()
    print("Student updated.")


def delete_student():
    roll = input("Roll No to delete: ").strip()
    if not find_student(roll):
        print("Student not found.")
        return
    if input("Are you sure? (y/n): ").strip().lower() == "y":
        cur.execute("DELETE FROM students WHERE roll=?", (roll,))
        db.commit()
        print("Student deleted.")


def search_student():
    record = find_student(input("Roll No to search: ").strip())
    print_records([record] if record else [])


def show_all():
    print_records(cur.execute("SELECT * FROM students").fetchall())


# ================= MAIN MENU =================
def main():
    login()

    actions = {
        "1": add_student,
        "2": update_student,
        "3": delete_student,
        "4": search_student,
        "5": show_all,
    }

    while True:
        print("\n===== SMART STUDENT MANAGEMENT SYSTEM =====")
        print("1. Add Student")
        print("2. Update Student")
        print("3. Delete Student")
        print("4. Search Student")
        print("5. Show All Students")
        print("0. Exit")

        choice = input("Enter your choice: ").strip()
        if choice == "0":
            db.close()
            print("Goodbye!")
            break
        if choice in actions:
            print()
            actions[choice]()
        else:
            print("Invalid choice.")


main()