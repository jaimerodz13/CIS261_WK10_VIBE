#Jaime Rodriguez
#CIS261
#WK10 VIBE Coding

import os
import sys

STUDENT_FILE = "student_grades.txt"


def calculate_average(test1, test2, test3):
    return (test1 + test2 + test3) / 3


def calculate_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def load_students(filename=STUDENT_FILE):
    students = []

    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue

                name, student_id, test1, test2, test3, _, _ = fields
                try:
                    scores = [float(test1), float(test2), float(test3)]
                    if not all(0 <= score <= 100 for score in scores):
                        raise ValueError
                except ValueError:
                    print(f"Skipping invalid scores on line {line_number}.")
                    continue

                average = calculate_average(*scores)
                students.append(
                    {
                        "name": name,
                        "id": student_id,
                        "test1": scores[0],
                        "test2": scores[1],
                        "test3": scores[2],
                        "average": average,
                        "grade": calculate_grade(average),
                    }
                )
    except FileNotFoundError:
        print(f"No saved records found. A new {filename} file will be created.")
    except (OSError, UnicodeError) as error:
        print(f"Unable to load student records from {filename}: {error}")

    return students


def save_students(students, filename=STUDENT_FILE):
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|"
                    f"{student['test1']:.2f}|{student['test2']:.2f}|"
                    f"{student['test3']:.2f}|{student['average']:.2f}|"
                    f"{student['grade']}\n"
                )
    except (OSError, UnicodeError) as error:
        print(f"Unable to save student records to {filename}: {error}")
        return False

    return True


def get_required_text(prompt):
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be blank.")
        elif "|" in value:
            print("The | character cannot be used in this field.")
        else:
            return value


def get_test_score(test_number):
    while True:
        entry = input(f"Enter Test {test_number} score (0-100): ").strip()
        try:
            score = float(entry)
        except ValueError:
            print("Please enter a valid number.")
            continue

        if 0 <= score <= 100:
            return score
        print("Scores must be between 0 and 100.")


def add_student(students):
    print("\nAdd Student")
    name = get_required_text("Student name: ")
    student_id = get_required_text("Student ID: ")
    scores = [get_test_score(number) for number in range(1, 4)]
    average = calculate_average(*scores)
    student = {
        "name": name,
        "id": student_id,
        "test1": scores[0],
        "test2": scores[1],
        "test3": scores[2],
        "average": average,
        "grade": calculate_grade(average),
    }
    students.append(student)
    print(
        f"Added {name}: average {average:.2f}, "
        f"grade {student['grade']}."
    )


def display_students(students):
    if not students:
        print("\nThere are no student records to display.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    name_width = max(len(headers[0]), *(len(student["name"]) for student in students))
    id_width = max(len(headers[1]), *(len(student["id"]) for student in students))
    row_format = (
        f"{{:<{name_width}}}  {{:<{id_width}}}  "
        "{:>7}  {:>7}  {:>7}  {:>7}  {:>5}"
    )

    print()
    print(row_format.format(*headers))
    print("-" * (name_width + id_width + 42))
    for student in students:
        print(
            row_format.format(
                student["name"],
                student["id"],
                f"{student['test1']:.2f}",
                f"{student['test2']:.2f}",
                f"{student['test3']:.2f}",
                f"{student['average']:.2f}",
                student["grade"],
            )
        )


def display_statistics(students):
    if not students:
        print("\nClass statistics are unavailable because there are no records.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)

    print("\nClass Statistics")
    print(f"Highest average: {highest['average']:.2f} ({highest['name']})")
    print(f"Lowest average:  {lowest['average']:.2f} ({lowest['name']})")
    print(f"Class average:   {class_average:.2f}")


def search_student(students):
    if not students:
        print("\nThere are no student records to search.")
        return

    search_name = input("\nEnter a student name to search for: ").strip().casefold()
    if not search_name:
        print("Please enter a name to search for.")
        return
    matches = [
        student for student in students if search_name in student["name"].casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No students found matching '{search_name}'.")


def read_menu_choice():
    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
    elif sys.stdin.isatty():
        import termios
        import tty

        terminal_settings = termios.tcgetattr(sys.stdin.fileno())
        try:
            tty.setraw(sys.stdin.fileno())
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(
                sys.stdin.fileno(), termios.TCSADRAIN, terminal_settings
            )
    else:
        choice = input("Choose an option (or type ESC to exit): ").strip()
        if choice.casefold() == "esc":
            return "\x1b"

    print()
    return choice


def main():
    students = load_students()

    try:
        while True:
            print("\nStudent Grade Calculator")
            print("[A] Add student  [D] Display students")
            print("[S] Class statistics  [F] Find student")
            print("[ESC] Save and exit")
            print("Choose an option: ", end="", flush=True)

            choice = read_menu_choice()
            if choice == "\x1b":
                save_students(students)
                print("Student records saved. Goodbye!")
                break
            if choice.upper() == "A":
                add_student(students)
                save_students(students)
            elif choice.upper() == "D":
                display_students(students)
            elif choice.upper() == "S":
                display_statistics(students)
            elif choice.upper() == "F":
                search_student(students)
            else:
                print("Invalid option. Choose A, D, S, F, or press ESC.")
    except (EOFError, KeyboardInterrupt):
        print("\nExiting the program.")
        save_students(students)


if __name__ == "__main__":
    main()

