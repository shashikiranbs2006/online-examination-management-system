"""Online Examination Management System (OEMS) - Flask application."""
import os
import sqlite3
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "oems.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("OEMS_SECRET_KEY", "dev-change-me")


# ---------------------------------------------------------------- database
def get_db():
    """Return a per-request SQLite connection."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create all tables from schema.sql (safe to run repeatedly)."""
    with sqlite3.connect(DATABASE) as conn:
        with open(os.path.join(BASE_DIR, "schema.sql"), encoding="utf-8") as f:
            conn.executescript(f.read())


# -------------------------------------------------------------------- auth
@app.before_request
def load_current_user():
    """Make the logged-in user available as g.user on every request."""
    user_id = session.get("user_id")
    g.user = None
    if user_id is not None:
        g.user = get_db().execute(
            "SELECT id, name, email, role FROM users WHERE id = ?", (user_id,)
        ).fetchone()


@app.context_processor
def inject_user():
    return {"current_user": g.get("user")}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please log in first.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def role_required(role):
    """Only allow users with the given role ('student' or 'examiner')."""
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if g.user["role"] != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


# ------------------------------------------------------------------ routes
@app.route("/")
def index():
    if g.user:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "")

        error = None
        if not name or not email or not password:
            error = "All fields are required."
        elif "@" not in email:
            error = "Enter a valid email address."
        elif len(password) < 6:
            error = "Password must be at least 6 characters."
        elif role not in ("student", "examiner"):
            error = "Choose a valid role."

        if error is None:
            try:
                get_db().execute(
                    "INSERT INTO users (name, email, password_hash, role) "
                    "VALUES (?, ?, ?, ?)",
                    (name, email, generate_password_hash(password), role),
                )
                get_db().commit()
            except sqlite3.IntegrityError:
                error = "That email is already registered."
            else:
                flash("Account created. Please log in.", "success")
                return redirect(url_for("login"))
        flash(error, "error")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password.", "error")
        else:
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    """Send each user to the home page of their role."""
    if g.user["role"] == "examiner":
        return redirect(url_for("examiner_home"))
    return redirect(url_for("student_home"))


# ---------------------------------------------------------------- examiner
def get_owned_exam(exam_id):
    """Fetch an exam that belongs to the logged-in examiner (404/403 otherwise)."""
    exam = get_db().execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
    if exam is None:
        abort(404)
    if exam["created_by"] != g.user["id"]:
        abort(403)
    return exam


def parse_question_form(form):
    """Validate the question form. Returns (data, error)."""
    text = form.get("text", "").strip()
    options = {k: form.get(f"option_{k}", "").strip() for k in "abcd"}
    correct = form.get("correct_option", "")
    try:
        marks = int(form.get("marks", "1"))
    except ValueError:
        marks = 0

    if not text:
        return None, "Question text is required."
    if not all(options.values()):
        return None, "All four options are required."
    if correct not in ("A", "B", "C", "D"):
        return None, "Choose the correct option."
    if marks < 1:
        return None, "Marks must be a whole number of at least 1."
    data = (text, options["a"], options["b"], options["c"], options["d"], correct, marks)
    return data, None


@app.route("/examiner")
@role_required("examiner")
def examiner_home():
    exams = get_db().execute(
        "SELECT e.*, COUNT(q.id) AS question_count, "
        "COALESCE(SUM(q.marks), 0) AS total_marks "
        "FROM exams e LEFT JOIN questions q ON q.exam_id = e.id "
        "WHERE e.created_by = ? GROUP BY e.id ORDER BY e.id DESC",
        (g.user["id"],),
    ).fetchall()
    return render_template("examiner_home.html", exams=exams)


@app.route("/examiner/exams/new", methods=["GET", "POST"])
@role_required("examiner")
def new_exam():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        try:
            duration = int(request.form.get("duration_minutes", ""))
            pass_marks = int(request.form.get("pass_marks", "0"))
        except ValueError:
            duration, pass_marks = 0, -1

        if not title:
            flash("Exam title is required.", "error")
        elif duration < 1:
            flash("Duration must be a whole number of minutes (at least 1).", "error")
        elif pass_marks < 0:
            flash("Pass marks must be 0 or more.", "error")
        else:
            cur = get_db().execute(
                "INSERT INTO exams (title, duration_minutes, pass_marks, created_by) "
                "VALUES (?, ?, ?, ?)",
                (title, duration, pass_marks, g.user["id"]),
            )
            get_db().commit()
            flash("Exam created. Now add questions.", "success")
            return redirect(url_for("manage_exam", exam_id=cur.lastrowid))
    return render_template("exam_form.html")


@app.route("/examiner/exams/<int:exam_id>")
@role_required("examiner")
def manage_exam(exam_id):
    exam = get_owned_exam(exam_id)
    questions = get_db().execute(
        "SELECT * FROM questions WHERE exam_id = ? ORDER BY id", (exam_id,)
    ).fetchall()
    total = sum(q["marks"] for q in questions)
    return render_template("exam_manage.html", exam=exam, questions=questions, total=total)


@app.route("/examiner/exams/<int:exam_id>/questions", methods=["POST"])
@role_required("examiner")
def add_question(exam_id):
    get_owned_exam(exam_id)
    data, error = parse_question_form(request.form)
    if error:
        flash(error, "error")
    else:
        get_db().execute(
            "INSERT INTO questions (exam_id, text, option_a, option_b, option_c, "
            "option_d, correct_option, marks) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (exam_id,) + data,
        )
        get_db().commit()
        flash("Question added.", "success")
    return redirect(url_for("manage_exam", exam_id=exam_id))


def get_owned_question(question_id):
    q = get_db().execute("SELECT * FROM questions WHERE id = ?", (question_id,)).fetchone()
    if q is None:
        abort(404)
    exam = get_owned_exam(q["exam_id"])
    return q, exam


@app.route("/examiner/questions/<int:question_id>/edit", methods=["GET", "POST"])
@role_required("examiner")
def edit_question(question_id):
    q, exam = get_owned_question(question_id)
    if request.method == "POST":
        data, error = parse_question_form(request.form)
        if error:
            flash(error, "error")
        else:
            get_db().execute(
                "UPDATE questions SET text=?, option_a=?, option_b=?, option_c=?, "
                "option_d=?, correct_option=?, marks=? WHERE id=?",
                data + (question_id,),
            )
            get_db().commit()
            flash("Question updated.", "success")
            return redirect(url_for("manage_exam", exam_id=exam["id"]))
    return render_template("question_edit.html", q=q, exam=exam)


@app.route("/examiner/questions/<int:question_id>/delete", methods=["POST"])
@role_required("examiner")
def delete_question(question_id):
    _q, exam = get_owned_question(question_id)
    get_db().execute("DELETE FROM questions WHERE id = ?", (question_id,))
    get_db().commit()
    flash("Question deleted.", "success")
    return redirect(url_for("manage_exam", exam_id=exam["id"]))


@app.route("/examiner/exams/<int:exam_id>/delete", methods=["POST"])
@role_required("examiner")
def delete_exam(exam_id):
    get_owned_exam(exam_id)
    get_db().execute("DELETE FROM exams WHERE id = ?", (exam_id,))
    get_db().commit()
    flash("Exam deleted.", "success")
    return redirect(url_for("examiner_home"))


@app.route("/student")
@role_required("student")
def student_home():
    return render_template("student_home.html")


@app.errorhandler(404)
def not_found(_e):
    return render_template("404.html"), 404


@app.errorhandler(403)
def forbidden(_e):
    return render_template("403.html"), 403


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
