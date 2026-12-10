"""Online Examination Management System (OEMS) - Flask application."""
import hmac
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "oems.db")

app = Flask(__name__)
# Never ship a predictable development secret. Set OEMS_SECRET_KEY in deployments.
app.config.update(
    SECRET_KEY=os.environ.get("OEMS_SECRET_KEY") or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("OEMS_HTTPS", "0").lower() in ("1", "true", "yes"),
)

# Extra seconds allowed after the timer ends (network delay on auto-submit).
SUBMIT_GRACE_SECONDS = 30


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
    conn = sqlite3.connect(DATABASE)
    try:
        with open(os.path.join(BASE_DIR, "schema.sql"), encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
    finally:
        conn.close()


# -------------------------------------------------------------------- auth
def generate_csrf_token():
    """Return a session-bound CSRF token for HTML forms."""
    token = session.get("csrf_token")
    if token is None:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


@app.before_request
def protect_state_changing_requests():
    """Reject cross-site form submissions before executing state changes."""
    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        expected = session.get("csrf_token", "")
        supplied = request.form.get("csrf_token", "")
        if not expected or not supplied or not hmac.compare_digest(expected, supplied):
            abort(400, description="Invalid or missing CSRF token.")


@app.after_request
def add_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Cache-Control", "no-store")
    return response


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
    return {"current_user": g.get("user"), "csrf_token": generate_csrf_token}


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


@app.route("/logout", methods=["POST"])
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


@app.route("/examiner/exams/<int:exam_id>/results")
@role_required("examiner")
def exam_results(exam_id):
    exam = get_owned_exam(exam_id)
    rows = get_db().execute(
        "SELECT u.name, u.email, a.submit_time, r.score, r.total, r.percentage, r.status "
        "FROM attempts a JOIN users u ON u.id = a.student_id "
        "LEFT JOIN results r ON r.attempt_id = a.id "
        "WHERE a.exam_id = ? AND a.status != 'in_progress' "
        "ORDER BY r.score DESC, u.name", (exam_id,),
    ).fetchall()
    in_progress = get_db().execute(
        "SELECT COUNT(*) FROM attempts WHERE exam_id = ? AND status = 'in_progress'",
        (exam_id,),
    ).fetchone()[0]
    attempted = len(rows)
    passed = sum(1 for r in rows if r["status"] == "pass")
    average = round(sum(r["percentage"] for r in rows) / attempted, 2) if attempted else 0
    return render_template("exam_results.html", exam=exam, rows=rows,
                           in_progress=in_progress, attempted=attempted,
                           passed=passed, average=average)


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


# ------------------------------------------------------------------ student
def now_utc():
    return datetime.now(timezone.utc)


def get_exam_for_student(exam_id):
    """Fetch an exam that has at least one question (404 otherwise)."""
    exam = get_db().execute(
        "SELECT * FROM exams e WHERE e.id = ? AND "
        "EXISTS (SELECT 1 FROM questions q WHERE q.exam_id = e.id)",
        (exam_id,),
    ).fetchone()
    if exam is None:
        abort(404)
    return exam


def get_attempt(exam_id):
    return get_db().execute(
        "SELECT * FROM attempts WHERE exam_id = ? AND student_id = ?",
        (exam_id, g.user["id"]),
    ).fetchone()


def seconds_left(attempt, exam):
    """Seconds remaining, measured on the server (the server is the clock)."""
    started = datetime.fromisoformat(attempt["start_time"])
    elapsed = (now_utc() - started).total_seconds()
    return int(exam["duration_minutes"] * 60 - elapsed)


def evaluate_attempt(attempt_id, exam_id):
    """Auto-evaluate an attempt: compare each answer with the answer key,
    store score / percentage / pass-fail in `results`, mark attempt evaluated."""
    db = get_db()
    rows = db.execute(
        "SELECT q.marks, q.correct_option, a.selected_option "
        "FROM questions q LEFT JOIN answers a "
        "ON a.question_id = q.id AND a.attempt_id = ? WHERE q.exam_id = ?",
        (attempt_id, exam_id),
    ).fetchall()
    score = sum(r["marks"] for r in rows if r["selected_option"] == r["correct_option"])
    total = sum(r["marks"] for r in rows)
    percentage = round(score * 100 / total, 2) if total else 0.0
    pass_marks = db.execute(
        "SELECT pass_marks FROM exams WHERE id = ?", (exam_id,)
    ).fetchone()["pass_marks"]
    status = "pass" if score >= pass_marks else "fail"
    db.execute(
        "INSERT OR REPLACE INTO results (attempt_id, score, total, percentage, status) "
        "VALUES (?, ?, ?, ?, ?)",
        (attempt_id, score, total, percentage, status),
    )
    db.execute("UPDATE attempts SET status = 'evaluated' WHERE id = ?", (attempt_id,))


def attempt_breakdown(attempt_id, exam_id):
    """Counts of correct / wrong / unanswered questions (no answer key exposed)."""
    rows = get_db().execute(
        "SELECT q.correct_option, a.selected_option FROM questions q "
        "LEFT JOIN answers a ON a.question_id = q.id AND a.attempt_id = ? "
        "WHERE q.exam_id = ?", (attempt_id, exam_id),
    ).fetchall()
    correct = sum(1 for r in rows if r["selected_option"] == r["correct_option"])
    unanswered = sum(1 for r in rows if r["selected_option"] is None)
    return {"correct": correct, "wrong": len(rows) - correct - unanswered,
            "unanswered": unanswered}


def finalize_attempt(attempt, exam_id, selected):
    """Store the student's answers (one row per question) and mark the
    attempt as submitted. `selected` maps question_id -> 'A'..'D'."""
    db = get_db()
    question_ids = [r["id"] for r in db.execute(
        "SELECT id FROM questions WHERE exam_id = ?", (exam_id,))]
    for qid in question_ids:
        db.execute(
            "INSERT OR REPLACE INTO answers (attempt_id, question_id, selected_option) "
            "VALUES (?, ?, ?)",
            (attempt["id"], qid, selected.get(qid)),
        )
    db.execute(
        "UPDATE attempts SET status = 'submitted', submit_time = ? WHERE id = ?",
        (now_utc().isoformat(), attempt["id"]),
    )
    evaluate_attempt(attempt["id"], exam_id)
    db.commit()


@app.route("/student")
@role_required("student")
def student_home():
    exams = get_db().execute(
        "SELECT e.id, e.title, e.duration_minutes, "
        "(SELECT COUNT(*) FROM questions q WHERE q.exam_id = e.id) AS question_count, "
        "(SELECT COALESCE(SUM(marks), 0) FROM questions q WHERE q.exam_id = e.id) AS total_marks, "
        "a.status AS attempt_status, r.score AS score, r.total AS result_total "
        "FROM exams e LEFT JOIN attempts a ON a.exam_id = e.id AND a.student_id = ? "
        "LEFT JOIN results r ON r.attempt_id = a.id "
        "WHERE EXISTS (SELECT 1 FROM questions q WHERE q.exam_id = e.id) "
        "ORDER BY e.id DESC",
        (g.user["id"],),
    ).fetchall()
    return render_template("student_home.html", exams=exams)


@app.route("/student/exams/<int:exam_id>/start", methods=["POST"])
@role_required("student")
def start_exam(exam_id):
    exam = get_exam_for_student(exam_id)
    attempt = get_attempt(exam_id)
    if attempt is None:
        get_db().execute(
            "INSERT INTO attempts (exam_id, student_id, start_time, status) "
            "VALUES (?, ?, ?, 'in_progress')",
            (exam["id"], g.user["id"], now_utc().isoformat()),
        )
        get_db().commit()
        return redirect(url_for("take_exam", exam_id=exam_id))
    if attempt["status"] == "in_progress":
        return redirect(url_for("take_exam", exam_id=exam_id))
    flash("You have already attempted this exam.", "error")
    return redirect(url_for("exam_submitted", exam_id=exam_id))


@app.route("/student/exams/<int:exam_id>/take")
@role_required("student")
def take_exam(exam_id):
    exam = get_exam_for_student(exam_id)
    attempt = get_attempt(exam_id)
    if attempt is None:
        return redirect(url_for("student_home"))
    if attempt["status"] != "in_progress":
        return redirect(url_for("exam_submitted", exam_id=exam_id))

    left = seconds_left(attempt, exam)
    if left <= -SUBMIT_GRACE_SECONDS:
        # Time ran out while the student was away: close the attempt unanswered.
        finalize_attempt(attempt, exam_id, {})
        flash("Time expired. Your exam was submitted automatically.", "error")
        return redirect(url_for("exam_submitted", exam_id=exam_id))

    # The correct answers are never sent to the student's browser.
    questions = get_db().execute(
        "SELECT id, text, option_a, option_b, option_c, option_d, marks "
        "FROM questions WHERE exam_id = ? ORDER BY id", (exam_id,)
    ).fetchall()
    return render_template("take_exam.html", exam=exam, questions=questions,
                           seconds_left=max(left, 0))


@app.route("/student/exams/<int:exam_id>/submit", methods=["POST"])
@role_required("student")
def submit_exam(exam_id):
    exam = get_exam_for_student(exam_id)
    attempt = get_attempt(exam_id)
    if attempt is None:
        return redirect(url_for("student_home"))
    if attempt["status"] != "in_progress":
        return redirect(url_for("exam_submitted", exam_id=exam_id))

    if seconds_left(attempt, exam) < -SUBMIT_GRACE_SECONDS:
        # Submitted too late: the server does not accept the answers.
        finalize_attempt(attempt, exam_id, {})
        flash("Time expired before your answers arrived, so they were not accepted.", "error")
    else:
        selected = {}
        for key, value in request.form.items():
            if key.startswith("q_") and key[2:].isdigit() and value in ("A", "B", "C", "D"):
                selected[int(key[2:])] = value
        finalize_attempt(attempt, exam_id, selected)
        flash("Exam submitted successfully.", "success")
    return redirect(url_for("exam_submitted", exam_id=exam_id))


@app.route("/student/exams/<int:exam_id>/submitted")
@role_required("student")
def exam_submitted(exam_id):
    exam = get_exam_for_student(exam_id)
    attempt = get_attempt(exam_id)
    if attempt is None:
        return redirect(url_for("student_home"))
    if attempt["status"] == "in_progress":
        return redirect(url_for("take_exam", exam_id=exam_id))
    result = get_db().execute(
        "SELECT * FROM results WHERE attempt_id = ?", (attempt["id"],)
    ).fetchone()
    breakdown = attempt_breakdown(attempt["id"], exam_id) if result else None
    return render_template("exam_submitted.html", exam=exam, attempt=attempt,
                           result=result, breakdown=breakdown)


@app.errorhandler(404)
def not_found(_e):
    return render_template("404.html"), 404


@app.errorhandler(403)
def forbidden(_e):
    return render_template("403.html"), 403


if __name__ == "__main__":
    init_db()
    debug = os.environ.get("OEMS_DEBUG", "0").lower() in ("1", "true", "yes")
    app.run(debug=debug)
