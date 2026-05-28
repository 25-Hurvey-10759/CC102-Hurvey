from flask import Flask, render_template, request, redirect
import json

DATA_FILE = "data.json"

def load_data():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/students')
def students_page():
    data = load_data()
    grade_map = {g["id"]: g for g in data["grades"]}

    return render_template(
        'students.html',
        students=data["students"],
        grades_map=grade_map
    )

@app.route('/manage')
def manage():
    data = load_data()
    return render_template(
        'manage.html',
        students=data["students"],
        edit_id=request.args.get('edit')
    )

@app.route('/add_student', methods=['POST'])
def add_student():
    data = load_data()

    student_id = request.form['student_id']

    for s in data["students"]:
        if s["id"] == student_id:
            return redirect('/manage')

    data["students"].append({
        "name": request.form['name'],
        "id": student_id,
        "course": request.form['course']
    })

    data["grades"].append({
        "id": student_id,
        "scores": {},
        "avg": 0,
        "remarks": "Not graded"
    })

    save_data(data)
    return redirect('/manage')

@app.route('/update_student/<student_id>', methods=['POST'])
def update_student(student_id):
    data = load_data()

    new_name = request.form['name']
    new_id = request.form['student_id']
    new_course = request.form['course']

    for s in data["students"]:
        if s["id"] == student_id:
            old_id = s["id"]

            s["name"] = new_name
            s["id"] = new_id
            s["course"] = new_course

            for g in data["grades"]:
                if g["id"] == old_id:
                    g["id"] = new_id

            break

    save_data(data)
    return redirect('/manage')

@app.route('/delete/<student_id>')
def delete(student_id):
    data = load_data()

    data["students"] = [s for s in data["students"] if s["id"] != student_id]
    data["grades"] = [g for g in data["grades"] if g["id"] != student_id]

    save_data(data)
    return redirect('/manage')

@app.route('/grades')
def grades():
    data = load_data()

    grade_map = {g["id"]: g for g in data["grades"]}

    for s in data["students"]:
        if s["id"] not in grade_map:
            grade_map[s["id"]] = {
                "id": s["id"],
                "scores": {},
                "avg": 0,
                "remarks": "Not graded"
            }
            data["grades"].append(grade_map[s["id"]])

    save_data(data)

    return render_template(
        'grades.html',
        students=data["students"],
        grades=data["grades"],
        subjects=data["subjects"],
        grades_map=grade_map
    )

@app.route('/update_grade', methods=['POST'])
def update_grade():
    data = load_data()

    student_id = request.form.get('id')

    for g in data["grades"]:
        if g["id"] == student_id:

            if "scores" not in g:
                g["scores"] = {}

            scores = {}
            total = 0
            count = 0

            for sub in data["subjects"]:
                value = request.form.get(sub)

                try:
                    value = int(value) if value not in (None, "") else 0
                except:
                    value = 0

                scores[sub] = value
                total += value
                count += 1

            g["scores"] = scores
            g["avg"] = round(total / count, 2) if count > 0 else 0
            g["remarks"] = "Passed" if g["avg"] >= 75 else "Failed"

            break

    save_data(data)
    return redirect('/grades')

@app.route('/subjects')
def subjects_page():
    data = load_data()
    edit_index = request.args.get('edit')

    if edit_index is not None:
        edit_index = int(edit_index)

    return render_template(
        'subjects.html',
        subjects=data["subjects"],
        edit_index=edit_index
    )

@app.route('/add_subject', methods=['POST'])
def add_subject():
    data = load_data()

    subject = request.form['subject_name'].strip().title()

    if subject not in data["subjects"]:
        data["subjects"].append(subject)

    for g in data["grades"]:
        if "scores" not in g:
            g["scores"] = {}

        if subject not in g["scores"]:
            g["scores"][subject] = 0

    save_data(data)
    return redirect('/subjects')

@app.route('/delete_subject/<int:index>')
def delete_subject(index):
    data = load_data()

    if 0 <= index < len(data["subjects"]):
        removed = data["subjects"].pop(index)

        for g in data["grades"]:
            if "scores" in g and removed in g["scores"]:
                g["scores"].pop(removed)

    save_data(data)
    return redirect('/subjects')

@app.route('/update_subject/<int:index>', methods=['POST'])
def update_subject(index):
    data = load_data()

    new_name = request.form['new_name'].strip().title()

    if 0 <= index < len(data["subjects"]):
        old_name = data["subjects"][index]
        data["subjects"][index] = new_name

        for g in data["grades"]:
            if "scores" in g and old_name in g["scores"]:
                g["scores"][new_name] = g["scores"].pop(old_name)

    save_data(data)
    return redirect('/subjects')

if __name__ == '__main__':
    app.run(debug=True)