

from flask import Flask, render_template, redirect, url_for, request, flash
from config import Config
from models import db, User
from flask_login import LoginManager, login_user, logout_user, login_required, current_user


app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
import os
UPLOAD_FOLDER = "static/resumes"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])

def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        user = User.query.filter_by(email=email, password = password).first()
        if user:
            if user.blacklisted:
                flash("Your account is blacklisted. Contact admin.", "danger")
                return redirect("/login")
            if user.role == "company" and not user.approved:
                flash("Your company account is pending approval. Contact admin.", "danger")
                return redirect("/login")
            login_user(user)
            if user.role == "admin":
                return redirect("/admin")
            elif user.role == "company":
                return redirect("/company")
            else:
                return redirect("/student")
        flash("Invalid credentials", "danger")
        return redirect("/login")
    return render_template("login.html")

@app.route("/register", methods = ["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]
        approved = True if role == "student" else False

        user = User(name = name, email = email, password = password, role = role, approved = approved)
        db.session.add(user)
        db.session.commit()
        flash("Registration successful. Please login.", "success")
        return redirect("/login")
    return render_template("register.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect("/login")

@app.route("/admin")
@login_required
def admin_dash():
    if current_user.role != "admin":
        return "Access denied"
    total_students = User.query.filter_by(role="student").count()
    total_companies = User.query.filter_by(role="company").count()

    from models import Drive, Application
    total_drives = Drive.query.count()
    total_apps = Application.query.count()

    return render_template("admin/dashboard.html", students=total_students, companies=total_companies, drives=total_drives, apps=total_apps)


@app.route("/admin/companies")
@login_required
def admin_companies():
    if current_user.role != "admin":
        return "Access denied"
    pending = User.query.filter_by(role="company", approved=False).all()
    approved = User.query.filter_by(role="company", approved=True).all()
    return render_template("admin/companies.html", pending=pending, approved=approved)

@app.route("/student")
@login_required
def student_dash():
    if current_user.role != "student":
        return "Unauthorized"
    from models import Drive, Application
    drives = Drive.query.filter_by(status="approved").all()
    my_apps = Application.query.filter_by(student_id=current_user.id).all()
    applied_drive_ids = [app.drive_id for app in my_apps]
    return render_template("student/dashboard.html", drives=drives, applied_ids=applied_drive_ids, apps = my_apps)

@app.route("/student/apply/<int:drive_id>")
@login_required
def apply_drive(drive_id):
    if current_user.role != "student":
        return "Unauthorized"

    from models import Application

    existing = Application.query.filter_by(
        student_id=current_user.id,
        drive_id=drive_id
    ).first()

    if existing:
        return "Already applied"

    app_entry = Application(
        student_id=current_user.id,
        drive_id=drive_id,
        status="applied"
    )

    db.session.add(app_entry)
    db.session.commit()

    return redirect("/student")

@app.route("/company/update/<int:app_id>/<status>")
@login_required
def update_status(app_id, status):
    if current_user.role != "company":
        return "Unauthorized"

    from models import Application

    app_obj = Application.query.get(app_id)
    app_obj.status = status
    db.session.commit()

    return redirect(request.referrer)


@app.route("/admin/approve_company/<int:user_id>")
@login_required
def approve_company(user_id):
    if current_user.role != "admin":
        return "Unauthorized"

    user = User.query.get(user_id)
    user.approved = True
    db.session.commit()

    return redirect("/admin/companies")

@app.route("/admin/students")
@login_required
def admin_students():
    if current_user.role != "admin":
        return "Unauthorized"

    students = User.query.filter_by(role="student").all()
    return render_template("admin/students.html", students=students)

@app.route("/admin/blacklist/<int:user_id>")
@login_required
def blacklist(user_id):
    if current_user.role != "admin":
        return "Unauthorized"

    user = User.query.get(user_id)
    user.blacklisted = True
    db.session.commit()

    return redirect(request.referrer)

@app.route("/admin/search_student")
@login_required
def search_student():
    if current_user.role != "admin":
        return "Unauthorized"

    query = request.args.get("q")

    students = User.query.filter(
        User.role == "student",
        User.name.contains(query)
    ).all()

    return render_template("admin/students.html", students=students)

@app.route("/company")
@login_required
def company_dash():
    if current_user.role != "company":
        return "Unauthorized"

    from models import Drive

    drives = Drive.query.filter_by(company_id=current_user.id).all()

    return render_template("company/dashboard.html", drives=drives)

@app.route("/company/create_drive", methods=["GET", "POST"])
@login_required
def create_drive():
    if current_user.role != "company":
        return "Unauthorized"

    from models import Drive

    if request.method == "POST":
        title = request.form["title"]
        desc = request.form["desc"]
        eligibility = request.form["eligibility"]
        deadline = request.form["deadline"]

        drive = Drive(
            company_id=current_user.id,
            job_title=title,
            job_description=desc,
            eligibility=eligibility,
            deadline=deadline,
            status="pending"
        )

        db.session.add(drive)
        db.session.commit()

        return redirect("/company")

    return render_template("company/create_drive.html")

@app.route("/company/applications/<int:drive_id>")
@login_required
def view_applications(drive_id):
    if current_user.role != "company":
        return "Unauthorized"

    from models import Application

    apps = Application.query.filter_by(drive_id=drive_id).all()

    return render_template("company/applications.html", apps=apps, drive_id=drive_id)


@app.route("/admin/drives")
@login_required
def admin_drives():
    if current_user.role != "admin":
        return "Unauthorized"

    from models import Drive

    pending = Drive.query.filter_by(status="pending").all()
    approved = Drive.query.filter_by(status="approved").all()

    return render_template("admin/drives.html", pending=pending, approved=approved)

@app.route("/admin/approve_drive/<int:drive_id>")
@login_required
def approve_drive(drive_id):
    if current_user.role != "admin":
        return "Unauthorized"

    from models import Drive

    drive = Drive.query.get(drive_id)
    drive.status = "approved"
    db.session.commit()

    return redirect("/admin/drives")

@app.route("/student/profile", methods=["GET", "POST"])
@login_required
def student_profile():
    if current_user.role != "student":
        return "Unauthorized"

    from models import Student

    student = Student.query.filter_by(user_id=current_user.id).first()

    if not student:
        student = Student(user_id=current_user.id)
        db.session.add(student)
        db.session.commit()

    if request.method == "POST":
        file = request.files["resume"]

        if file:
            path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(path)
            student.resume = file.filename
            db.session.commit()
            flash("Resume uploaded successfully", "success")
    return render_template("student/profile.html", student=student)

if __name__ == '__main__':
    app.run(debug = True)