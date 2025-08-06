import json

DATA_FILE = "students_data.json"
students = {}

def load_data():
    global students
    with open(DATA_FILE, "r") as f:
        students = json.load(f)

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(students, f, indent=4)

def initialize_sample_data():
    global students
    sample_students = {
        "S1001": {
            "name": "Alice",
            "batch": "2024",
            "attendance": {
                "total_days": 200,
                "present_days": 185
            },
            "terms": {
                "Term 1": {
                    "Math": 88,
                    "Physics": 92,
                    "English": 81
                },
                "Term 2": {
                    "Math": 91,
                    "Physics": 94,
                    "English": 89
                }
            }
        },
        "S1002": {
            "name": "Bob",
            "batch": "2024",
            "attendance": {
                "total_days": 200,
                "present_days": 190
            },
            "terms": {
                "Term 1": {
                    "Math": 85,
                    "Physics": 88,
                    "English": 92
                },
                "Term 2": {
                    "Math": 90,
                    "Physics": 95,
                    "English": 94
                }
            }
        }
    }

    for student_id, data in sample_students.items():
        student_id_upper = student_id.upper()
        if student_id_upper in students:
            students[student_id_upper].update(data)
        else:
            students[student_id_upper] = data
    save_data()
    return {"status": "success", "message": "Sample data initialized/updated."}

def register_student(student_id, name, batch):
    student_id_upper = student_id.upper()
    if student_id_upper in students:
        return {"status": "error", "message": "Student ID already exists (case-insensitive)."}
    students[student_id_upper] = {
        "name": name,
        "batch": batch,
        "attendance": {"total_days": 0, "present_days": 0},
        "terms": {}
    }
    save_data()
    return {"status": "success", "message": f"Student {name} ({student_id_upper}) registered."}

def add_term_result(student_id, term_name, subject_marks_dict):
    student_id_upper = student_id.upper()
    if student_id_upper not in students:
        return {"status": "error", "message": "Student ID not found."}
    if term_name in students[student_id_upper]["terms"]:
        return {"status": "error", "message": f"Term {term_name} already exists for {student_id_upper}."}
    students[student_id_upper]["terms"][term_name] = subject_marks_dict
    save_data()
    return {"status": "success", "message": f"Term {term_name} results added for {student_id_upper}."}

def update_subject_mark(student_id, term, subject, new_mark):
    student_id_upper = student_id.upper()
    if student_id_upper not in students:
        return {"status": "error", "message": "Student ID not found."}
    if term not in students[student_id_upper]["terms"]:
        return {"status": "error", "message": f"Term {term} not found for {student_id_upper}."}
    if subject not in students[student_id_upper]["terms"][term]:
        return {"status": "error", "message": f"Subject {subject} not found in {term} for {student_id_upper}."}
    students[student_id_upper]["terms"][term][subject] = new_mark
    save_data()
    return {"status": "success", "message": f"Mark for {subject} in {term} updated to {new_mark} for {student_id_upper}."}

def record_attendance(student_id, present_days, total_days):
    student_id_upper = student_id.upper()
    if student_id_upper not in students:
        return {"status": "error", "message": "Student ID not found."}
    students[student_id_upper]["attendance"]["present_days"] += present_days
    students[student_id_upper]["attendance"]["total_days"] += total_days
    save_data()
    return {"status": "success", "message": f"Attendance recorded for {student_id_upper}."}

def calculate_average(student_id):
    student_id_upper = student_id.upper()
    if student_id_upper not in students:
        return {"status": "error", "message": "Student ID not found."}
    total_marks = 0
    total_subjects = 0
    for term_data in students[student_id_upper]["terms"].values():
        for mark in term_data.values():
            total_marks += mark
            total_subjects += 1
    return total_marks / total_subjects if total_subjects > 0 else 0

def calculate_attendance_percentage(student_id):
    student_id_upper = student_id.upper()
    if student_id_upper not in students:
        return {"status": "error", "message": "Student ID not found."}
    attendance = students[student_id_upper]["attendance"]
    if attendance["total_days"] == 0:
        return 0
    return (attendance["present_days"] / attendance["total_days"]) * 100

def get_topper_by_term(term_name):
    topper = None
    highest_avg = -1
    for student_id, data in students.items():
        if term_name in data["terms"]:
            term_marks = data["terms"][term_name]
            current_avg = sum(term_marks.values()) / len(term_marks) if len(term_marks) > 0 else 0
            if current_avg > highest_avg:
                highest_avg = current_avg
                topper = student_id
    return {"student_id": topper, "average": highest_avg} if topper else {"status": "error", "message": "No topper found for this term."}

def rank_students_by_overall_average(batch):
    batch_students = {}
    for student_id, data in students.items():
        if data["batch"] == batch:
            avg = calculate_average(student_id)
            if isinstance(avg, dict) and avg.get("status") == "error": # Handle error from calculate_average
                continue
            batch_students[student_id] = avg
    
    ranked_students = sorted(batch_students.items(), key=lambda item: item[1], reverse=True)
    return ranked_students

def generate_student_report(student_id):
    student_id_upper = student_id.upper()
    if student_id_upper not in students:
        return {"status": "error", "message": "Student ID not found."}
    
    student_data = students[student_id_upper]
    report = f"Student Report: {student_data['name']} ({student_id_upper})\n"
    report += f"Batch: {student_data['batch']}\n"
    
    attendance_percentage = calculate_attendance_percentage(student_id_upper)
    if isinstance(attendance_percentage, dict) and attendance_percentage.get("status") == "error":
        report += f"Attendance: Error calculating attendance.\n"
    else:
        report += f"Attendance: {attendance_percentage:.2f}%\n"

    term_averages = {}
    overall_total_marks = 0
    overall_total_subjects = 0

    for term_name, term_data in student_data["terms"].items():
        term_sum = sum(term_data.values())
        term_count = len(term_data)
        if term_count > 0:
            term_avg = term_sum / term_count
            term_averages[term_name] = term_avg
            report += f"Term {term_name} Average: {term_avg:.2f}\n"
            overall_total_marks += term_sum
            overall_total_subjects += term_count

    overall_average = overall_total_marks / overall_total_subjects if overall_total_subjects > 0 else 0
    report += f"Overall Average: {overall_average:.2f}\n"

    # Find topper for each term and add to report
    for term_name in student_data["terms"].keys():
        topper_info = get_topper_by_term(term_name)
        if topper_info and topper_info.get("student_id"):
            topper_name = students[topper_info['student_id']]['name']
            topper_avg = topper_info['average']
            report += f"Top Performer in {term_name}: {topper_name} with {topper_avg:.2f} average\n"

    return {"status": "success", "report": report}

def get_term_status(student_id, term_name, pass_mark=35):
    student_id_upper = student_id.upper()
    if student_id_upper not in students:
        return "N/A"
    if term_name not in students[student_id_upper]["terms"]:
        return "N/A"
    
    term_marks = students[student_id_upper]["terms"][term_name]
    if not term_marks:
        return "N/A"
    
    for mark in term_marks.values():
        if mark < pass_mark:
            return "Fail"
    return "Pass"

def generate_overall_report(pass_mark=35):
    report_lines = ["ID      Name     Batch    Term 1  Term 2  FinalResult"]
    
    for student_id, data in students.items():
        term1_status = get_term_status(student_id, "Term 1", pass_mark)
        term2_status = get_term_status(student_id, "Term 2", pass_mark)
        
        final_result = "Pass"
        if term1_status == "Fail" or term2_status == "Fail":
            final_result = "Fail"
        elif term1_status == "N/A" and term2_status == "N/A":
            final_result = "N/A"

        report_lines.append(f"{student_id:<8}{data['name']:<9}{data['batch']:<9}{term1_status:<8}{term2_status:<8}{final_result:<12}")

    return {"status": "success", "report": "\n".join(report_lines)}

def export_data_to_json(filename):
    with open(filename, "w") as f:
        json.dump(students, f, indent=4)
    return {"status": "success", "message": f"Data exported to {filename}."}

def import_data_from_json(filename):
    global students
    try:
        with open(filename, "r") as f:
            students = json.load(f)
        return {"status": "success", "message": f"Data imported from {filename}."}
    except FileNotFoundError:
        return {"status": "error", "message": "File not found."}
    except json.JSONDecodeError:
        return {"status": "error", "message": "Invalid JSON format."}


if __name__ == "__main__":
    load_data() # Load data at startup
    while True:
        command = input("Enter command (register, add_term, update_mark, record_att, calc_avg, calc_att_perc, get_topper, rank_students, gen_report, generate_overall_report, export, import, exit, init_sample): ").strip()

        if command == "register":
            student_id = input("Student ID: ").strip()
            name = input("Student Name: ").strip()
            batch = input("Student Batch: ").strip()
            result = register_student(student_id, name, batch)
            print(result["message"])
        elif command == "add_term":
            student_id = input("Student ID: ").strip()
            term_name = input("Term Name: ").strip()
            subject_marks_str = input("Marks (e.g., {\"Math\": 90, \"Physics\": 85}): ").strip()
            try:
                subject_marks_dict = json.loads(subject_marks_str)
                result = add_term_result(student_id, term_name, subject_marks_dict)
                print(result["message"])
            except json.JSONDecodeError:
                print("Invalid subject marks dictionary format.")
        elif command == "update_mark":
            student_id = input("Student ID: ").strip()
            term = input("Term: ").strip()
            subject = input("Subject: ").strip()
            try:
                new_mark = int(input("New Mark: ").strip())
                result = update_subject_mark(student_id, term, subject, new_mark)
                print(result["message"])
            except ValueError:
                print("New Mark must be an integer.")
        elif command == "record_att":
            student_id = input("Student ID: ").strip()
            try:
                present_days = int(input("Present Days: ").strip())
                total_days = int(input("Total Days: ").strip())
                result = record_attendance(student_id, present_days, total_days)
                print(result["message"])
            except ValueError:
                print("Present Days and Total Days must be integers.")
        elif command == "calc_avg":
            student_id = input("Student ID: ").strip()
            result = calculate_average(student_id)
            if isinstance(result, dict) and result.get("status") == "error":
                print(result["message"])
            else:
                print(f"Average for {student_id}: {result:.2f}")
        elif command == "calc_att_perc":
            student_id = input("Student ID: ").strip()
            result = calculate_attendance_percentage(student_id)
            if isinstance(result, dict) and result.get("status") == "error":
                print(result["message"])
            else:
                print(f"Attendance percentage for {student_id}: {result:.2f}%")
        elif command == "get_topper":
            term_name = input("Term Name: ").strip()
            result = get_topper_by_term(term_name)
            if result.get("student_id"):
                topper_name = students[result["student_id"]]["name"]
                topper_avg = result["average"]
                print(f"Topper in {term_name}: {topper_name} with average {topper_avg:.2f}")
            else:
                print(result["message"])
        elif command == "rank_students":
            batch = input("Batch: ").strip()
            result = rank_students_by_overall_average(batch)
            if result:
                print(f"Ranked students in batch {batch}:")
                for student_id, avg in result:
                    student_name = students[student_id]["name"]
                    print(f"  {student_name} ({student_id}): {avg:.2f}")
            else:
                print(f"No students found in batch {batch} or no average calculated.")
        elif command == "gen_report":
            student_id = input("Student ID: ").strip()
            result = generate_student_report(student_id)
            print(result["report"] if result["status"] == "success" else result["message"])
        elif command == "generate_overall_report":
            result = generate_overall_report()
            print(result["report"] if result["status"] == "success" else result["message"])
        elif command == "export":
            filename = input("Filename (e.g., data.json): ").strip()
            result = export_data_to_json(filename)
            print(result["message"])
        elif command == "import":
            filename = input("Filename (e.g., data.json): ").strip()
            result = import_data_from_json(filename)
            print(result["message"])
        elif command == "init_sample":
            result = initialize_sample_data()
            print(result["message"])
        elif command == "exit":
            break
        else:
            print("Unknown command.")