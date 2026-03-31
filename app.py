print("App file is running")

from flask import Flask, render_template, request, redirect, url_for, session
from model.student_model import check_student_login, register_student
from model.staff_model import register_staff, check_staff_login
from model.admin_model import insert_admin_login
from model.scholarship_model import add_scholarship, get_all_scholarships
from model.application_model import get_student_applications, get_all_applications, update_application_status
from model.db import get_connection
from model.admin_model import insert_admin

app = Flask(__name__,
            template_folder="view/templates",
            static_folder="view/static")

app.secret_key = "secret123"

# ---------------- HOME ----------------
@app.route("/homepage")
def homepage():
    return render_template("homepage.html")


# ---------------- STUDENT LOGIN ----------------
@app.route("/student_login")
def student_login():
    return render_template("studentlogin.html")

@app.route("/studentlogin",methods=["POST"])
def studentlogin():
    name = request.form["username"]
    password = request.form["password"]

    student = check_student_login(name, password)

    if student:
        session['student_id'] = student[0]
        session['student_name'] = student[1]
        return redirect(url_for('student_page'))
    else:
        return "Invalid Credentials"


@app.route("/register_student", methods=["GET", "POST"])
def register_student_page():

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        gender = request.form["gender"]
        caste = request.form["caste"]
        dob = request.form["dob"]
        phone = request.form["phone"]
        address = request.form["address"]
        institution = request.form["institution"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]


        if password != confirm_password:
            return "Passwords do not match"

        register_student(
            name, email, password, gender,
            caste, dob, phone, address, institution
        )

        return redirect(url_for("student_login"))

    return render_template("studentRegisterPage.html")

# ---------------- STAFF LOGIN ----------------
@app.route("/staff_login")
def staff_login():
    return render_template("stafflogin.html")

@app.route("/stafflogin", methods=["POST"])
def stafflogin():
    staff_id = request.form["staff_id"].strip()
    password = request.form["password"].strip()

    staff = check_staff_login(staff_id, password)

    if staff:
        return redirect(url_for("staff_page"))
    else:
        return "Invalid Staff ID or Password"

# ---------------- ADMIN LOGIN ----------------
@app.route("/admin_login")
def admin():
    return render_template("adminlogin.html")


# ---------------- DASHBOARDS ----------------
@app.route("/student_page")
def student_page():
    return render_template("studentpage.html")

@app.route("/staff_page")
def staff_page():
    return render_template("staffpage.html")

@app.route("/admin_page")
def admin_page():
    return render_template("adminpage.html")

# ---------------- APPLY SCHOLARSHIP ----------------
from datetime import datetime

@app.route("/apply/<int:id>", methods=["GET", "POST"])
def apply_Scholarship(id):

    db = get_connection()
    cursor = db.cursor()

    # GET SCHOLARSHIP WITH DEADLINE
    cursor.execute("""
        SELECT title, amount, deadline 
        FROM scholarships 
        WHERE id=%s
    """, (id,))
    
    scholarship = cursor.fetchone()

    if not scholarship:
        return "Invalid Scholarship ID"

    title, amount, deadline = scholarship

    # ✅ CHECK DEADLINE
    today = datetime.today().date()

    if today > deadline:
        cursor.close()
        db.close()
        return "Application Closed! Deadline Passed ❌"

    # 👉 Continue only if valid
    # 
    # # ---------------- STUDENT STATUS ----------------
@app.route("/Student_application_status")
def studApplicationStatus():
    student_id = session.get('student_id')

    application = get_student_applications(student_id)

    return render_template("studentAplctnStatus.html", application=application)

@app.route("/student/scholarships")

def student_scholarships():

    scholarships = get_all_scholarships()

    return render_template("student_scholarships.html", scholarships=scholarships)

# ---------------- ADMIN APPLICATIONS ----------------
@app.route('/admin/application')
def admin_applications():
    application = get_all_applications()
    return render_template("adminApplication.html", application=application)

@app.route('/admin/approve/<int:id>')
def approve_application(id):
    update_application_status(id, "Approved")
    return redirect(url_for('admin_applications'))

@app.route('/admin/reject/<int:id>')
def reject_application(id):
    update_application_status(id, "Rejected")
    return redirect(url_for('admin_applications'))


@app.route("/admin/add_scholarship", methods=["GET", "POST"])
def add_scholarship_page():

    if request.method == "POST":
        title = request.form.get("title")
        amount = request.form.get("amount")
        deadline = request.form.get("deadline")
        max_applications = request.form.get("max_applications")

         # ✅ CHECK DATE
        today = datetime.today().date()
        deadline_date = datetime.strptime(deadline, "%Y-%m-%d").date()

        if deadline_date < today:
            return "Deadline cannot be in the past ❌"


        add_scholarship(title, amount, deadline, max_applications)

        return redirect(url_for("admin_scholarships"))

    return render_template("createScholarshipPage.html")

@app.route("/admin/eligible_students")
def eligiblestudent():

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("""
        SELECT student_id, student_name, cgpa, income, status
        FROM application_new
        WHERE status='Approved'
    """)
    students = cursor.fetchall()
    cursor.close()
    db.close()

    return render_template("eligible_students.html", students=students)

# ---------------- PROCESS STUDENTS ----------------
@app.route('/admin/process/<int:id>')
def process_students(id):

    db = get_connection()
    cursor = db.cursor()

    # GET LIMIT
    cursor.execute("SELECT max_applications FROM scholarships WHERE id=%s", (id,))
    result = cursor.fetchone()

    if not result:
        return "Scholarship not found"

    limit = result[0]

    # GET STUDENTS
    cursor.execute("""
        SELECT id, student_name, cgpa, applied_date, income 
        FROM application_new
        WHERE scholarship_id=%s AND status='Pending'
    """, (id,))

    students = cursor.fetchall()

    # SORT
    students = sorted(students, key=lambda x: (-x[2], x[3]))

    approved_ids = [s[0] for s in students[:limit]]

    for sid in approved_ids:
        cursor.execute("UPDATE application_new SET status='Approved' WHERE id=%s", (sid,))

    # REJECT REST
    cursor.execute("""
        UPDATE application_new
        SET status='Rejected'
        WHERE scholarship_id=%s AND status='Pending'
    """, (id,))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for('admin_applications'))


# ---------------- VIEW SCHOLARSHIPS ----------------
@app.route('/admin/scholarships')
def admin_scholarships():

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("SELECT id, title, amount FROM scholarships")
    scholarships = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("admin_scholarships.html", scholarships=scholarships)


# ---------------- VIEW DETAILS ----------------
@app.route('/admin/scholarship/<int:id>')
def view_all_applications(id):

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("select title from scholarships where id=%s",(id,))
    title=cursor.fetchone()[0]

    cursor.execute("""
        SELECT id, student_name, cgpa, income, department, year, status
        FROM application_new
        WHERE scholarship_id=%s
        """, (id,))

    applications = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "view_applications.html",
        applications=applications,
        scholarship_id=id,
        title=title
    )

@app.route('/admin/select_eligible/<int:id>')
def select_eligible_students(id):

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("""
        SELECT id, student_name, cgpa, income, department, year
        FROM application_new
        WHERE scholarship_id=%s
    """, (id,))

    students = cursor.fetchall()

    # 🔥 SORT → HIGH CGPA, LOW INCOME
    students = sorted(students, key=lambda x: (-x[2], x[3]))

    selected = []
    used = set()  # to track dept + year

    for s in students:
        key = (s[4], s[5])  # (department, year)

        if key not in used:
            selected.append(s)
            used.add(key)

 # ✅ GET SELECTED IDS
    selected_ids = [s[0] for s in selected]

    # ✅ UPDATE APPROVED
    for sid in selected_ids:
        cursor.execute("""
            UPDATE application_new 
            SET status='Approved' 
            WHERE id=%s
        """, (sid,))

    # ✅ UPDATE REJECTED (OTHERS)
    cursor.execute("""
        UPDATE application_new
        SET status='Rejected'
        WHERE scholarship_id=%s AND id NOT IN %s
    """, (id, tuple(selected_ids)))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for('view_all_applications', id=id))

@app.route("/announcement")
def announcement():
    return render_template("announceStudent.html")

@app.route("/select_scholarship")
def selectScholarshipPage():

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("SELECT id, title, description, amount ,deadline  FROM scholarships")
    scholarships = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("selectScholarshippage.html",scholarships=scholarships)

@app.route("/payment_status")
def checkPaymentStatus():
    return render_template("paymentStatusPage.html")

@app.route("/student/profile")
def studProfile():
    return render_template("studentProfilePage.html")

from model.admin_model import check_admin_login

@app.route("/adminlogin", methods=["POST"])
def adminlogin():
    username = request.form.get('username')
    password = request.form.get('password')

    admin = check_admin_login(username, password)

    if admin:
        session['admin_id'] = admin[0]
        session['admin_name'] = admin[1]
        return redirect(url_for('admin_page'))
    else:
        return "Invalid Username or Password"
    
@app.route("/register_admin", methods=["GET", "POST"])
def register_admin():

    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]


        if password != confirm_password:
            return "Passwords do not match"

        insert_admin(username, email, password)
            

        return redirect(url_for("admin"))

    return render_template("admin_registration.html")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)