import json

DATA_FILE = "students_data.json"
students = {}

def load_data():
    global students
    students = {}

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
                    "English": 50
                }
            }
        },
        "S1004": {
            "name": "Akash",
            "batch": "2024",
            "attendance": {
                "total_days": 200,
                "present_days": 190
            },
            "terms": {
                "Term 1": {
                    "Math": 95,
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
        if student_id in students:
            students[student_id].update(data)
        else:
            students[student_id] = data
    save_data()
    return {"status": "success", "message": "Sample data initialized/updated."}

def register_student(student_id, name, batch):
    if student_id in students:
        return {"status": "error", "message": "Student ID already exists."}
    students[student_id] = {
        "name": name,
        "batch": batch,
        "attendance": {"total_days": 0, "present_days": 0},
        "terms": {}
    }
    save_data()
    return {"status": "success", "message": f"Student {name} ({student_id}) registered."}

def add_term_result(student_id, term_name, subject_marks_dict):
    if student_id not in students:
        return {"status": "error", "message": "Student ID not found."}
    if term_name in students[student_id]["terms"]:
        return {"status": "error", "message": f"Term {term_name} already exists for {student_id}."}
    students[student_id]["terms"][term_name] = subject_marks_dict
    save_data()
    return {"status": "success", "message": f"Term {term_name} results added for {student_id}."}

def update_subject_mark(student_id, term, subject, new_mark):
    if student_id not in students:
        return {"status": "error", "message": "Student ID not found."}
    if term not in students[student_id]["terms"]:
        return {"status": "error", "message": f"Term {term} not found for {student_id}."}
    if subject not in students[student_id]["terms"][term]:
        return {"status": "error", "message": f"Subject {subject} not found in {term} for {student_id}."}
    students[student_id]["terms"][term][subject] = new_mark
    save_data()
    return {"status": "success", "message": f"Mark for {subject} in {term} updated to {new_mark} for {student_id}."}

def record_attendance(student_id, present_days, total_days):
    if student_id not in students:
        return {"status": "error", "message": "Student ID not found."}
    students[student_id]["attendance"]["present_days"] += present_days
    students[student_id]["attendance"]["total_days"] += total_days
    save_data()
    return {"status": "success", "message": f"Attendance recorded for {student_id}."}

def calculate_average(student_id):
    if student_id not in students:
        return {"status": "error", "message": "Student ID not found."}
    total_marks = 0
    total_subjects = 0
    for term_data in students[student_id]["terms"].values():
        for mark in term_data.values():
            total_marks += mark
            total_subjects += 1
    return total_marks / total_subjects if total_subjects > 0 else 0

def calculate_attendance_percentage(student_id):
    if student_id not in students:
        return {"status": "error", "message": "Student ID not found."}
    attendance = students[student_id]["attendance"]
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
            if isinstance(avg, dict) and avg.get("status") == "error": 
                continue
            batch_students[student_id] = avg
    
    ranked_students = sorted(batch_students.items(), key=lambda item: item[1], reverse=True)
    return ranked_students

def generate_student_report(student_id):
    if student_id not in students:
        return {"status": "error", "message": "Student ID not found."}

    student_data = students[student_id]
    name = student_data['name']
    batch = student_data['batch']
    attendance_percentage = calculate_attendance_percentage(student_id)

    report_lines = [
        f"Student Report: {name} ({student_id})",
        f"Batch: {batch}",
        f"Attendance: {attendance_percentage:.1f}%" if attendance_percentage else "Attendance: N/A"
    ]

    overall_total = 0
    subject_count = 0
    term_averages = {}

    for term_name, marks in student_data['terms'].items():
        if not marks:
            continue
        term_avg = sum(marks.values()) / len(marks)
        term_averages[term_name] = term_avg
        overall_total += sum(marks.values())
        subject_count += len(marks)
        report_lines.append(f"{term_name} Average: {term_avg:.1f}")

    overall_avg = overall_total / subject_count if subject_count else 0
    report_lines.append(f"Overall Average: {overall_avg:.2f}")

    top_term = None
    top_student_id = None
    top_avg = -1

    for term_name in student_data['terms'].keys():
        topper = get_topper_by_term(term_name)
        if topper and topper.get('average', 0) > top_avg:
            top_avg = topper['average']
            top_student_id = topper['student_id']
            top_term = term_name

    if top_term and top_student_id:
        top_name = students[top_student_id]['name']
        report_lines.append(f"Top Performer: {top_name} in {top_term} with {top_avg:.1f} average")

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
    load_data() 
    while True:
        command = input("Enter command (register, add_term, update_mark, record_att, calc_avg, calc_att_perc, get_topper, rank_students, gen_report, export, import, exit, init_sample): ").strip()

        if command == "register":
            student_id = input("Student ID: ").strip()
            name = input("Student Name: ").strip()
            batch = input("Student Batch: ").strip()
            result = register_student(student_id, name, batch)
            print(json.dumps(result))

        elif command == "add_term":
            student_id = input("Student ID: ").strip()
            term_name = input("Term Name: ").strip()
            subject_marks_str = input("Marks (e.g., {\"Math\": 90, \"Physics\": 85}): ").strip()
            try:
                subject_marks_dict = json.loads(subject_marks_str)
                result = add_term_result(student_id, term_name, subject_marks_dict)
                print(json.dumps(result))
            except json.JSONDecodeError:
                print(json.dumps({"status": "error", "message": "Invalid subject marks dictionary format."}))

        elif command == "update_mark":
            student_id = input("Student ID: ").strip()
            term = input("Term: ").strip()
            subject = input("Subject: ").strip()
            try:
                new_mark = int(input("New Mark: ").strip())
                result = update_subject_mark(student_id, term, subject, new_mark)
                print(json.dumps(result))
            except ValueError:
                print(json.dumps({"status": "error", "message": "New Mark must be an integer."}))

        elif command == "record_att":
            student_id = input("Student ID: ").strip()
            try:
                present_days = int(input("Present Days: ").strip())
                total_days = int(input("Total Days: ").strip())
                result = record_attendance(student_id, present_days, total_days)
                print(json.dumps(result))
            except ValueError:
                print(json.dumps({"status": "error", "message": "Present Days and Total Days must be integers."}))

        elif command == "calc_avg":
            student_id = input("Student ID: ").strip()
            result = calculate_average(student_id)
            if isinstance(result, dict) and result.get("status") == "error":
                print(json.dumps(result))
            else:
                print(json.dumps({"status": "success", "average": result}))

        elif command == "calc_att_perc":
            student_id = input("Student ID: ").strip()
            result = calculate_attendance_percentage(student_id)
            if isinstance(result, dict) and result.get("status") == "error":
                print(json.dumps(result))
            else:
                print(json.dumps({"status": "success", "attendance_percentage": result}))

        elif command == "get_topper":
            term_name = input("Term Name: ").strip()
            result = get_topper_by_term(term_name)
            print(json.dumps(result))

        elif command == "rank_students":
            batch = input("Batch: ").strip()
            result = rank_students_by_overall_average(batch)
            print(json.dumps(result))

        elif command == "gen_report":
            student_id = input("Student ID: ").strip()
            result = generate_student_report(student_id)
            if result["status"] == "success":
                print(result["report"]) 
            else:
                print(json.dumps(result))

        elif command == "export":
            filename = input("Filename (e.g., data.json): ").strip()
            result = export_data_to_json(filename)
            print(json.dumps(result))

        elif command == "import":
            filename = input("Filename (e.g., data.json): ").strip()
            result = import_data_from_json(filename)
            print(json.dumps(result))

        elif command == "init_sample":
            result = initialize_sample_data()
            print(json.dumps(result))

        elif command == "exit":
            break
        else:
            print(json.dumps({"status": "error", "message": "Unknown command."}))