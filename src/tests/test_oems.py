"""Automated test cases for the Online Examination Management System.

Run from the src folder:   python -m unittest discover -s tests -v
Each test name starts with its test-case ID (see report/test-cases.md).
"""
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as oems  # noqa: E402


class OemsTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        oems.DATABASE = os.path.join(self.tmp.name, "test.db")
        oems.app.config["TESTING"] = True
        oems.init_db()

    def tearDown(self):
        self.tmp.cleanup()

    # ------------------------------------------------------------ helpers
    def query(self, sql, params=()):
        """Run a SELECT and return all rows; the connection is always closed
        (Windows cannot delete a database file that is still open)."""
        conn = sqlite3.connect(oems.DATABASE)
        try:
            return conn.execute(sql, params).fetchall()
        finally:
            conn.close()

    def execute(self, sql, params=()):
        conn = sqlite3.connect(oems.DATABASE)
        try:
            conn.execute(sql, params)
            conn.commit()
        finally:
            conn.close()

    def user_id(self, email):
        return self.query("SELECT id FROM users WHERE email = ?", (email,))[0][0]

    def new_client(self, email, role, password="secret1", login=True):
        c = oems.app.test_client()
        c.post("/register", data=dict(name=email.split("@")[0], email=email,
                                      password=password, role=role))
        if login:
            c.post("/login", data=dict(email=email, password=password))
        return c

    def make_exam(self, examiner, pass_marks=3):
        """Exam with 3 questions: Q1 (2 marks, B), Q2 (1 mark, A), Q3 (1 mark, D)."""
        examiner.post("/examiner/exams/new", data=dict(
            title="Quiz", duration_minutes="30", pass_marks=str(pass_marks)))
        for text, correct, marks in [("Q1", "B", 2), ("Q2", "A", 1), ("Q3", "D", 1)]:
            examiner.post("/examiner/exams/1/questions", data=dict(
                text=text, option_a="a", option_b="b", option_c="c", option_d="d",
                correct_option=correct, marks=str(marks)))

    def attempt(self, student, answers):
        student.post("/student/exams/1/start")
        student.post("/student/exams/1/submit", data=answers)

    def result_of(self, email):
        return self.query(
            "SELECT r.score, r.total, r.percentage, r.status FROM results r "
            "JOIN attempts a ON a.id = r.attempt_id WHERE a.student_id = ?",
            (self.user_id(email),))[0]

    def set_start(self, email, ago):
        self.execute("UPDATE attempts SET start_time = ? WHERE student_id = ?",
                     ((oems.now_utc() - ago).isoformat(), self.user_id(email)))


class TestAccounts(OemsTestCase):
    def test_TC01_register_valid_user(self):
        c = oems.app.test_client()
        r = c.post("/register", data=dict(name="A", email="a@x.com", password="secret1", role="student"))
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_TC02_duplicate_email_rejected(self):
        self.new_client("a@x.com", "student", login=False)
        c = oems.app.test_client()
        r = c.post("/register", data=dict(name="B", email="a@x.com", password="secret1", role="student"))
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"already registered", r.data)

    def test_TC03_short_password_rejected(self):
        c = oems.app.test_client()
        r = c.post("/register", data=dict(name="A", email="a@x.com", password="123", role="student"))
        self.assertIn(b"at least 6 characters", r.data)

    def test_TC04_login_redirects_by_role(self):
        e = self.new_client("e@x.com", "examiner")
        s = self.new_client("s@x.com", "student")
        self.assertIn("/examiner", e.get("/dashboard").headers["Location"])
        self.assertIn("/student", s.get("/dashboard").headers["Location"])

    def test_TC05_wrong_password_rejected(self):
        self.new_client("s@x.com", "student", login=False)
        c = oems.app.test_client()
        r = c.post("/login", data=dict(email="s@x.com", password="wrong"))
        self.assertIn(b"Invalid email or password", r.data)

    def test_TC06_role_based_access_control(self):
        e = self.new_client("e@x.com", "examiner")
        s = self.new_client("s@x.com", "student")
        self.assertEqual(s.get("/examiner").status_code, 403)
        self.assertEqual(e.get("/student").status_code, 403)
        anon = oems.app.test_client()
        self.assertEqual(anon.get("/student").status_code, 302)

    def test_TC07_passwords_are_hashed(self):
        self.new_client("s@x.com", "student", password="secret1", login=False)
        stored = self.query("SELECT password_hash FROM users")[0][0]
        self.assertNotIn("secret1", stored)


class TestExamManagement(OemsTestCase):
    def test_TC08_examiner_creates_exam(self):
        e = self.new_client("e@x.com", "examiner")
        r = e.post("/examiner/exams/new", data=dict(title="Quiz", duration_minutes="30", pass_marks="2"))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.query("SELECT COUNT(*) FROM exams")[0][0], 1)

    def test_TC09_invalid_duration_rejected(self):
        e = self.new_client("e@x.com", "examiner")
        r = e.post("/examiner/exams/new", data=dict(title="Quiz", duration_minutes="abc", pass_marks="2"))
        self.assertIn(b"Duration must be", r.data)

    def test_TC10_question_validation(self):
        e = self.new_client("e@x.com", "examiner")
        self.make_exam(e)
        bad = dict(text="Q", option_a="a", option_b="b", option_c="c", option_d="d",
                   correct_option="Z", marks="1")
        r = e.post("/examiner/exams/1/questions", data=bad, follow_redirects=True)
        self.assertIn(b"Choose the correct option", r.data)
        self.assertEqual(self.query("SELECT COUNT(*) FROM questions")[0][0], 3)

    def test_TC11_examiner_cannot_touch_others_exam(self):
        e1 = self.new_client("e1@x.com", "examiner")
        e2 = self.new_client("e2@x.com", "examiner")
        self.make_exam(e1)
        self.assertEqual(e2.get("/examiner/exams/1").status_code, 403)
        self.assertEqual(e2.post("/examiner/exams/1/delete").status_code, 403)
        self.assertEqual(e2.get("/examiner/exams/1/results").status_code, 403)


class TestExamTaking(OemsTestCase):
    def test_TC12_student_starts_exam_without_answer_key(self):
        e = self.new_client("e@x.com", "examiner"); self.make_exam(e)
        s = self.new_client("s@x.com", "student")
        s.post("/student/exams/1/start")
        page = s.get("/student/exams/1/take")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"Time left", page.data)
        self.assertNotIn(b"correct", page.data.lower())

    def test_TC13_second_attempt_blocked(self):
        e = self.new_client("e@x.com", "examiner"); self.make_exam(e)
        s = self.new_client("s@x.com", "student")
        self.attempt(s, {"q_1": "B"})
        r = s.post("/student/exams/1/start")
        self.assertIn("/submitted", r.headers["Location"])
        self.assertEqual(self.query("SELECT COUNT(*) FROM attempts")[0][0], 1)

    def test_TC14_exam_without_questions_not_available(self):
        e = self.new_client("e@x.com", "examiner")
        e.post("/examiner/exams/new", data=dict(title="Empty", duration_minutes="10", pass_marks="0"))
        s = self.new_client("s@x.com", "student")
        self.assertEqual(s.post("/student/exams/1/start").status_code, 404)


class TestEvaluation(OemsTestCase):
    def test_TC15_correct_answers_pass(self):
        e = self.new_client("e@x.com", "examiner"); self.make_exam(e, pass_marks=3)
        s = self.new_client("s@x.com", "student")
        self.attempt(s, {"q_1": "B", "q_2": "A", "q_3": "A"})
        self.assertEqual(self.result_of("s@x.com"), (3, 4, 75.0, "pass"))

    def test_TC16_below_pass_marks_fails(self):
        e = self.new_client("e@x.com", "examiner"); self.make_exam(e, pass_marks=3)
        s = self.new_client("s@x.com", "student")
        self.attempt(s, {"q_1": "A", "q_2": "A", "q_3": "D"})
        self.assertEqual(self.result_of("s@x.com"), (2, 4, 50.0, "fail"))

    def test_TC17_unanswered_scores_zero(self):
        e = self.new_client("e@x.com", "examiner"); self.make_exam(e)
        s = self.new_client("s@x.com", "student")
        self.attempt(s, {})
        self.assertEqual(self.result_of("s@x.com"), (0, 4, 0.0, "fail"))

    def test_TC18_full_marks(self):
        e = self.new_client("e@x.com", "examiner"); self.make_exam(e)
        s = self.new_client("s@x.com", "student")
        self.attempt(s, {"q_1": "B", "q_2": "A", "q_3": "D"})
        self.assertEqual(self.result_of("s@x.com"), (4, 4, 100.0, "pass"))


class TestTimer(OemsTestCase):
    def test_TC19_late_submission_rejected(self):
        e = self.new_client("e@x.com", "examiner"); self.make_exam(e)
        s = self.new_client("s@x.com", "student")
        s.post("/student/exams/1/start")
        self.set_start("s@x.com", timedelta(minutes=31))     # past duration + grace
        s.post("/student/exams/1/submit", data={"q_1": "B", "q_2": "A", "q_3": "D"})
        self.assertEqual(self.result_of("s@x.com")[0], 0)

    def test_TC20_submit_within_grace_accepted(self):
        e = self.new_client("e@x.com", "examiner"); self.make_exam(e)
        s = self.new_client("s@x.com", "student")
        s.post("/student/exams/1/start")
        self.set_start("s@x.com", timedelta(minutes=30, seconds=10))
        s.post("/student/exams/1/submit", data={"q_1": "B"})
        self.assertEqual(self.result_of("s@x.com")[0], 2)

    def test_TC21_expired_attempt_auto_closed(self):
        e = self.new_client("e@x.com", "examiner"); self.make_exam(e)
        s = self.new_client("s@x.com", "student")
        s.post("/student/exams/1/start")
        self.set_start("s@x.com", timedelta(minutes=50))
        s.get("/student/exams/1/take")
        self.assertEqual(self.result_of("s@x.com"), (0, 4, 0.0, "fail"))


class TestResults(OemsTestCase):
    def test_TC22_examiner_sees_all_results(self):
        e = self.new_client("e@x.com", "examiner"); self.make_exam(e)
        for i, ans in enumerate([{"q_1": "B", "q_2": "A", "q_3": "D"}, {"q_1": "A"}]):
            self.attempt(self.new_client(f"s{i}@x.com", "student"), ans)
        page = e.get("/examiner/exams/1/results")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"s0", page.data)
        self.assertIn(b"s1", page.data)
        self.assertIn(b"Attempted: <strong>2</strong>", page.data)

    def test_TC23_student_sees_own_result(self):
        e = self.new_client("e@x.com", "examiner"); self.make_exam(e)
        s = self.new_client("s@x.com", "student")
        self.attempt(s, {"q_1": "B", "q_2": "A", "q_3": "A"})
        page = s.get("/student/exams/1/submitted").data
        self.assertIn(b"3 / 4", page)
        self.assertIn(b"PASS", page)


if __name__ == "__main__":
    unittest.main()
