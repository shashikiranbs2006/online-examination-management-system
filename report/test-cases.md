# Test Cases: Online Examination Management System

Automated tests: `src/tests/test_oems.py`. Run from the `src` folder:

```
python -m unittest discover -s tests -v
```

Result of the last automated run: **23 tests, all passed.**

| ID | Area | Test case | Expected result | Type | Result |
|---|---|---|---|---|---|
| TC01 | Accounts | Register with valid details | Account created, redirected to login | Automated | Pass |
| TC02 | Accounts | Register with an email already used | Error "already registered", no new user | Automated | Pass |
| TC03 | Accounts | Register with a password under 6 characters | Error shown, no account created | Automated | Pass |
| TC04 | Accounts | Log in as examiner and as student | Each lands on their own dashboard | Automated | Pass |
| TC05 | Accounts | Log in with a wrong password | Error "Invalid email or password" | Automated | Pass |
| TC06 | Security | Student opens examiner pages, examiner opens student pages, anonymous user opens a protected page | 403 for wrong role, redirect to login if not logged in | Automated | Pass |
| TC07 | Security | Check how passwords are stored | Only a hash is stored, never the plain password | Automated | Pass |
| TC08 | Exam management | Examiner creates an exam with valid details | Exam saved | Automated | Pass |
| TC09 | Exam management | Create an exam with an invalid duration | Error "Duration must be..." | Automated | Pass |
| TC10 | Exam management | Add a question with no valid correct option | Error shown, question not saved | Automated | Pass |
| TC11 | Security | Another examiner opens, edits, deletes or views results of an exam they do not own | 403 Access denied | Automated | Pass |
| TC12 | Exam taking | Student starts an exam | Timer page shown, answer key not sent to the browser | Automated | Pass |
| TC13 | Exam taking | Student tries to attempt the same exam twice | Second attempt blocked, only one attempt stored | Automated | Pass |
| TC14 | Exam taking | Student tries to start an exam with no questions | Exam not available (404) | Automated | Pass |
| TC15 | Evaluation | Answers worth 3 of 4 marks, pass marks 3 | Score 3/4, 75%, PASS | Automated | Pass |
| TC16 | Evaluation | Answers worth 2 of 4 marks, pass marks 3 | Score 2/4, 50%, FAIL | Automated | Pass |
| TC17 | Evaluation | Submit with no answers | Score 0/4, FAIL | Automated | Pass |
| TC18 | Evaluation | All answers correct | Score 4/4, 100%, PASS | Automated | Pass |
| TC19 | Timer | Submit long after the time limit | Answers rejected, score 0 | Automated | Pass |
| TC20 | Timer | Submit a few seconds after the timer ends (auto-submit delay) | Answers accepted within the grace period | Automated | Pass |
| TC21 | Timer | Student returns after the time has fully expired | Attempt closed automatically with score 0 | Automated | Pass |
| TC22 | Results | Examiner opens the results table | All submitted attempts listed with summary | Automated | Pass |
| TC23 | Results | Student opens own result | Own score, percentage and PASS/FAIL shown | Automated | Pass |
| TC24 | Timer (browser) | Start an exam and watch the countdown | Timer counts down and turns red in the last minute | Manual | To verify in browser |
| TC25 | Timer (browser) | Let the countdown reach 00:00 | Exam submits itself and the result page appears | Manual | To verify in browser |
