from flask import Flask, render_template, request, redirect, session, send_from_directory
from flask_jwt_extended import JWTManager, create_access_token
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from models import db, User, Course
import os

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
jwt = JWTManager(app)

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ---------------- LANDING ----------------
@app.route("/")
def landing():
    return render_template("landing.html")

# ---------------- REGISTER (JWT) ----------------
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":

        token = create_access_token(identity=request.form["email"])

        user = User(
            name=request.form["name"],
            email=request.form["email"],
            password=generate_password_hash(request.form["password"]),
            role=request.form["role"]
        )

        db.session.add(user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":
        user = User.query.filter_by(email=request.form["email"]).first()

        if user and check_password_hash(user.password, request.form["password"]):

            session["user_id"] = user.id
            session["role"] = user.role

            if user.role == "teacher":
                return redirect("/teacher")

            return redirect("/student")

    return render_template("login.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- TEACHER DASHBOARD ----------------
@app.route("/teacher")
def teacher_dashboard():
    students = User.query.filter_by(role="student").all()
    courses = Course.query.all()
    return render_template("teacher.html",
                           students=students,
                           courses=courses)

# ---------------- ADD COURSE ----------------
@app.route("/add_course", methods=["GET","POST"])
def add_course():

    if request.method == "POST":

        file = request.files["pdf"]
        filename = file.filename
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        course = Course(
            title=request.form["title"],
            description=request.form["description"],
            pdf=filename,
            teacher_id=session["user_id"]
        )

        db.session.add(course)
        db.session.commit()

        return redirect("/teacher")

    return render_template("add_course.html")

# ---------------- STUDENT DASHBOARD ----------------
@app.route("/student")
def student_dashboard():
    courses = Course.query.all()
    return render_template("student.html", courses=courses)

# ---------------- DOWNLOAD PDF ----------------
@app.route("/download/<filename>")
def download(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

# ---------------- PROFILE ----------------
@app.route("/profile", methods=["GET","POST"])
def profile():

    user = User.query.get(session["user_id"])

    if request.method == "POST":
        user.name = request.form["name"]
        db.session.commit()

    return render_template("profile.html", user=user)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
