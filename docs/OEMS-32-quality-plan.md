# OEMS-32 | Quality plan

**Version:** 1.0  
**Basis:** Current `main` source, schema, templates, and the existing requirements material inspected on `origin/siddhi/requirements-documentation`.  
**Status:** Proposed plan. No quality test results are claimed by this document.

## 1. Purpose and quality policy

This plan sets a practical quality approach for the OEMS Flask/SQLite MCQ examination MVP and its documentation. Quality means the system follows agreed examination rules, protects accounts and student records, preserves correct data, gives clear feedback, and behaves predictably when students submit within or after the time limit.

Use traceable acceptance criteria, peer review, repeatable checks, recorded defect decisions, and a release review. Report evidence with its date, version/commit, environment, steps, expected result, actual result, and outcome. A source-code observation is not a test result.

## 2. Product quality objectives

| Objective | Quality concern | Proposed acceptance measure |
|---|---|---|
| Protect account and role boundaries | Authentication, authorization, examiner ownership | Unauthenticated and wrong-role requests receive the intended redirect/403; users cannot access another examiner's exam or results. |
| Keep answer keys confidential during an attempt | Data exposure | Student exam response and rendered HTML do not expose `correct_option`. |
| Evaluate consistently | Functional correctness | Known answer sets produce expected score, total, percentage, and pass/fail status, including unanswered items and boundary pass marks. |
| Enforce timed attempt rules | Reliability/fairness | Test just before deadline, within grace, after grace, reload/resume, and repeated submit using server time. |
| Preserve data integrity | Database | Schema constraints reject duplicate email/attempt/answer rows and invalid roles/options; exam deletion follows expected cascades. |
| Support usable workflows | Usability/accessibility | Core tasks are clear using keyboard and common desktop browsers; labels, focus, contrast, errors, and timer behavior are reviewed. |
| Make release claims auditable | Maintainability/evidence | Each performed check links to a commit, environment, steps, result, and any open defect. |

## 3. Scope and exclusions

In scope: registration/login/logout, role routing, examiner-owned exams and question CRUD, available-exam listing, start/resume/submit, timer/grace handling, one-attempt restriction, automatic MCQ evaluation, student results, examiner result summaries, SQLite constraints, and the documentation artifacts.

The current application is an MCQ web MVP. Essay grading, administrator workflows, proctoring, external integrations, notifications, and load/availability targets are not evidenced features. Any future acceptance criteria for these require a scope decision.

## 4. Roles in quality work

The README lists team work areas but does not define quality sign-off authority. The project team should confirm who reviews requirements, code, test evidence, Jira status, and final release. Until confirmed, this plan does not assign individuals. At minimum, a change author should not be the only reviewer for high-impact scoring or authorization changes.

## 5. Verification and validation strategy

| Level | Method | OEMS examples | Evidence |
|---|---|---|---|
| Requirements review | Trace each requirement to a route/template/schema behavior and acceptance check. | Registration validation; one attempt per student/exam; result status. | Reviewed trace matrix with source location and reviewer/date. |
| Static/code review | Inspect route guards, SQL parameterization, error paths, secret/debug configuration, and transaction boundaries. | Ownership checks; student query omits answer key; evaluation totals. | PR/commit review record and findings. |
| Unit checks | Exercise pure helpers and boundary calculations in isolation. | Question validation, seconds remaining, score and percentage calculations. | Automated test output if/when implemented and run. |
| Integration checks | Use a temporary SQLite database and Flask test client. | Register/login, role access, exam creation, attempt submission, results persistence. | Command, environment, commit, test output. |
| Security checks | Attempt invalid access and inspect sensitive outputs. | CSRF behavior, role bypass, cross-examiner IDOR, answer-key leakage, session settings. | Reproducible cases and outcomes. Current `main` has no CSRF protection in its forms. |
| UI/accessibility checks | Keyboard-only pass, labels and focus review, contrast, browser inspection. | Radio choices, timer, validation messages, table readability. | Browser/version, checklist, screenshots when useful. |
| Data/recovery checks | Inspect constraints, backup procedure, and restore a copy. | Unique attempts; foreign keys; recovery after database copy/restore. | Sanitized test DB, restore steps, results. Current `main` has no backup utility. |
| Acceptance review | Walk student and examiner workflows against approved acceptance criteria. | Create an exam, take it, submit, view results as student/examiner. | Reviewer sign-off and linked Jira issue. |

### Test data controls

Use a disposable database and synthetic names/emails. Never include real student answers, passwords, or grades in screenshots or commits. Keep expected scores explicit in the test case. Restore or recreate the test database between scenarios where state affects the outcome.

## 6. Acceptance criteria

The following are proposed release criteria; complete and record each relevant check before marking it passed.

1. **Authentication:** valid registration and login work; invalid credentials fail safely; duplicate email is rejected; passwords are stored as hashes.
2. **Authorization:** student and examiner routes enforce roles; an examiner cannot manage or view another examiner's records; an unauthenticated user cannot access protected functions.
3. **Authoring:** invalid title, duration, marks, question text, options, or correct option are rejected with understandable feedback; valid content persists.
4. **Student flow:** exams with questions are listed; an attempt starts once; an in-progress attempt resumes; a completed attempt cannot be restarted.
5. **Timing:** server time governs acceptance; test the configured 30-second grace boundary and ensure the UI timer cannot extend server acceptance.
6. **Evaluation:** correct, incorrect, and unanswered responses yield expected score, total, percentage, pass/fail; no-answer or zero-total edge cases do not crash.
7. **Answer privacy:** the answer key does not appear in student response data or HTML before evaluation.
8. **Persistence:** submitted answers and results remain available after navigation and a fresh login.
9. **Data integrity:** schema constraints behave as intended; deletion behavior is verified against related attempts/results.
10. **Documentation:** all deliverable files open, charts are legible, claims match current `main`, and evidence screenshots are genuine and labeled.

## 7. Defect management

Log each defect with a unique key, affected requirement/route, build commit, environment, reproducible steps, expected/actual result, severity, priority, owner (once agreed), and evidence. Classify severity by user/data impact:

| Severity | Definition | Example |
|---|---|---|
| Critical | Data exposure/corruption or systemic exam failure; no safe workaround. | Student can see another student's results; all submissions are lost. |
| High | Core exam or authorization behavior is incorrect for a material user group. | Wrong scores; examiner accesses another examiner's exam. |
| Medium | Important workflow is impaired, but a safe workaround exists. | Result summary is confusing or a recoverable route fails. |
| Low | Cosmetic or minor usability issue with little functional effect. | Spacing or non-blocking label issue. |

Triage critical/high defects before release. Fixes require regression checks on the affected path and dependent flows. Record accepted residual defects and the person authorized to accept them. Reopen a defect when the acceptance criterion still fails.

## 8. Quality assurance and release gate

- Review requirement changes and identify affected route, schema, template, and data behavior.
- Review changes in a pull request or equivalent peer review before merge.
- Run relevant automated checks in a disposable environment; do not report a pass if the command or environment is unknown.
- Perform focused manual acceptance checks for student and examiner journeys.
- Confirm security configuration: strong `OEMS_SECRET_KEY`, debug disabled, production HTTPS/cookie settings, and an explicit CSRF mitigation decision.
- Review database backup and restore procedure before any production exam use.
- Review unresolved defects, accessibility findings, and evidence completeness.
- Record release commit, reviewer, date, check results, known limitations, and release decision.

## 9. Current baseline and gaps

Source inspection shows password hashing, role checks, examiner ownership checks, parameterized SQL, database constraints, server-side attempt timing, and a student question query that omits the answer key. These are implementation observations, not proof of test coverage. The checked-out `main` source uses a development secret fallback and `debug=True`, does not include CSRF tokens, and has no test suite or backup utility. A separate remote branch contains security changes, backup code, and tests; those changes are outside the current `main` baseline and are not counted here.

## 10. Quality records

Retain: requirement-to-test trace, test cases and outputs, browser/accessibility checklist, defect log, code review link, database restore record, release decision, screenshot checklist, and document review notes. Redact secrets and student data. Store approved project evidence under the project documentation folder and link it from the relevant Jira issue.
