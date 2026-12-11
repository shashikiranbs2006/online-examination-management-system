# OEMS-32 | Quality Plan

## 1. Purpose and status

This plan defines how the Online Examination Management System (OEMS) should be reviewed and accepted. It is based on the Flask, SQLite, and server-rendered web application present on `main` at commit `221d2b7`, plus the test inventory in `report/test-cases.md`. It is a quality plan, not evidence that all checks have been run or passed. No test run is claimed by this document.

The repository's test inventory records 23 automated cases as passing on its last reported run and lists two browser-timer checks as “To verify.” That is a statement in the existing report; it has not been independently re-run for this plan. Test evidence should always include a run date, commit, command, environment, and actual output.

## 2. Product and quality scope

The current `main` application provides:

- Student and examiner registration, login, logout, and role-based route access.
- Examiner-owned exam creation, question creation/edit/deletion, and exam deletion.
- Four-option MCQs with marks and one correct option.
- Student exam discovery, one attempt per exam, a server-timed attempt, answer submission, automatic scoring, and result display.
- Examiner result summaries and student-specific results.
- SQLite persistence defined in `src/schema.sql`, rendered pages in `src/templates/`, and automated tests in `src/tests/test_oems.py`.

This plan covers functional correctness, data integrity, access control, exam timing/scoring, usability and accessibility, compatibility, and operational readiness for the current MVP. It does not certify a production deployment, high-volume load capacity, regulatory compliance, or security against a formal threat model.

## 3. Quality objectives

| Objective | Required outcome | Evidence |
|---|---|---|
| Correct exam workflow | Valid exam authoring and student attempt journeys work from start through result. | Automated route tests plus a recorded end-to-end browser walkthrough. |
| Trustworthy evaluation | Score, total, percentage, and pass/fail agree with the configured questions and answers, including unanswered items. | Boundary-case test results and persisted-result inspection in an isolated test database. |
| Exam integrity | Students cannot view answer keys or other students' results; examiners can access only their own exams. | Role/ownership tests and response review. |
| Reliable time handling | Server time remains authoritative; expiry, grace interval, late submit, and reconnect behavior are consistent and communicated. | Controlled timer tests, including browser observation and server-side boundary cases. |
| Data integrity | Relationships, uniqueness constraints, and deletion behavior preserve the intended records. | Schema inspection, isolated database tests, and exam-history scenarios. |
| Usable and accessible interaction | Core tasks are understandable, keyboard-operable, labeled, and provide clear validation and outcome feedback. | Manual keyboard and accessibility review with findings recorded. |
| Reproducible delivery | A clean checkout can install dependencies, initialize the schema, and run the app using maintained instructions. | Setup walkthrough from a clean environment and captured command output. |
| Honest release claims | Each requirement and quality claim links to implementation and current evidence; unverified items remain visible. | Traceability table, commit reference, and reviewed known-issues list. |

## 4. Quality responsibilities

The team should assign a named person to each verification activity in Jira or its working plan. This document does not assign work to individuals because current repository evidence does not confirm who owns each test. A person who implements a change should provide evidence for it; a second team member should review high-impact scoring, access-control, data deletion, and timing changes when team capacity allows. The team should record who executed and reviewed each check.

## 5. Verification strategy

Verification is incremental: run focused checks while implementing, then execute regression checks on the integrated candidate. Use a disposable test database; do not use real student data. Record the tested commit hash and Python/Flask versions. Repeat a failed check after a fix and retain both the defect reference and passing evidence.

### 5.1 Test levels and methods

| Level / method | Focus for OEMS | Exit evidence |
|---|---|---|
| Static review | Route guards, SQL parameterization, secret/debug configuration, form validation, template exposure, dependency and error-handling review. | Review checklist linked to commit; findings entered as defects. |
| Unit / helper tests | Question parsing, timing arithmetic, attempt evaluation, breakdown counts, and validation boundaries. | Deterministic test output using controlled time/data. |
| Integration tests | Flask routes with a temporary SQLite database: registration, ownership, authoring, attempt lifecycle, persistence, and result queries. | Repeatable automated suite output and cleanup confirmation. |
| End-to-end browser checks | Examiner creates exam/questions; student logs in, takes, submits, and views result; examiner reviews summary. | Dated checklist/screenshots or recording from a real browser, with test data only. |
| Security and privacy review | Authentication, role checks, ownership boundaries, answer-key confidentiality, session configuration, CSRF exposure, and result access. | Findings and disposition recorded; unresolved high-risk items block release. |
| Usability/accessibility review | Keyboard path, visible focus, labels, error messages, contrast, zoom, and timer announcement/feedback. | Manual findings with browser/device and affected page. |
| Operational review | Secret configuration, production server/debug setting, database file permissions, backup/restore, and failure behavior. | Deployment checklist and a witnessed restore rehearsal before any real use. |

### 5.2 Functional coverage matrix

| Area | Current implementation anchor | Minimum planned verification |
|---|---|---|
| Accounts | `/register`, `/login`, `/logout`; `users` table | Valid and invalid fields, duplicate email, password hashing, role selection, session cleared on logout. |
| Authorization | `login_required`, `role_required`, `get_owned_exam` | Anonymous access, wrong-role access, cross-examiner read/edit/delete/results access, not-found IDs. |
| Exam setup | `/examiner/exams/new`; `exams` | Blank title, invalid/zero duration, negative pass mark, pass mark above possible total, valid creation. |
| MCQ authoring | `parse_question_form`; `questions` | Missing stem/options, invalid answer key, non-integer/zero/negative marks, valid create/edit/delete. |
| Discovery and attempts | `/student`, `/start`, `/take`; `attempts` | Empty exam excluded, eligible exam shown, first start, resume in-progress attempt, duplicate attempt blocked. |
| Timing and submission | `seconds_left`, `SUBMIT_GRACE_SECONDS`, `/submit` | Before deadline, exact boundary, inside/outside grace, expired reconnect, tampered/unknown answer fields, repeated submit. |
| Evaluation | `evaluate_attempt`, `attempt_breakdown`; `answers` and `results` | All correct, all wrong, mixed, unanswered, zero/edge pass mark, totals/percentages and pass boundary. |
| Results/privacy | examiner `/results`; student `/submitted` | Own result visible, other student's result inaccessible, examiner sees only owned exam, answer key absent from student HTML. |
| Persistence/deletion | `src/schema.sql` foreign keys and cascades | Uniqueness, valid foreign keys, deletion consequences, result/history behavior after exam/question edits or deletion. |
| Presentation | `src/templates/` | Validation feedback, empty states, 403/404 pages, keyboard navigation, small viewport, browser timer behavior. |

## 6. Acceptance criteria and release gates

The team may declare an increment accepted only when all applicable criteria below are met and evidence is linked to the specific commit:

1. The documented setup works from a clean checkout with declared dependencies and a newly initialized database.
2. Core student and examiner journeys complete without an unhandled server error.
3. Role and exam-ownership boundaries pass, and the student-facing response does not disclose correct answers.
4. Scoring and pass/fail outcomes match a manually calculated oracle for correct, incorrect, unanswered, and boundary cases.
5. Timer behavior is verified at deadline boundaries, including the 30-second grace policy and browser auto-submit behavior.
6. Database constraints and destructive actions behave as intended; historical result correctness after question changes/deletion has an explicit decision and verification.
7. The automated suite completes with a recorded command, environment, commit, and output; failures are resolved or explicitly accepted with a documented owner and impact.
8. No unresolved Critical or High severity defect remains. Any exception requires a documented decision, mitigation, and approval by the project team/stakeholder.
9. Manual accessibility/usability findings and deployment limitations are recorded; no claim of a completed audit is made without evidence.
10. Configuration is suitable for the intended environment: the development secret fallback and debug server are not used in an exposed deployment; backups and restore are addressed before real data is used.

For an academic MVP demonstration, a known limitation can be accepted only if it is visible to reviewers and does not undermine exam integrity, result correctness, or the stated demonstration. Acceptance does not mean production readiness.

## 7. Defect management

Log each defect in Jira or the agreed project tracker with: unique issue reference; summary; affected route/component; reproducible steps; expected and actual behavior; environment and commit; severity; priority; evidence with synthetic data; owner; status; fix reference; and retest result. Do not put passwords, real student names, or other sensitive values in screenshots or issue descriptions.

| Severity | Meaning | Response / release handling |
|---|---|---|
| Critical | Unauthorized access or answer disclosure, systemic data loss/corruption, or materially incorrect results affecting all/most attempts. | Stop release/demo use of affected flow; contain, fix, and independently retest before acceptance. |
| High | Major core journey fails, a role/ownership boundary is bypassed, timing or scoring is materially wrong, or data is exposed to an unintended user. | Block affected release scope until fixed and regression-tested, unless the team records a justified exception and mitigation. |
| Medium | A significant feature is impaired but a safe workaround exists; limited data/display issue with bounded impact. | Prioritize in backlog; document workaround and verify fix before final handoff. |
| Low | Minor visual, copy, or low-impact usability issue that does not block the journey or compromise data. | Record and schedule; include in known limitations if open at submission. |

Workflow: **New → Triaged → In Progress → Fixed → Retest → Closed**. A failed retest returns to **In Progress**. Close only with a linked fix and passing retest evidence; duplicate or invalid reports retain a reason and reference.

## 8. Quality assurance and change control

- Review requirements and acceptance criteria before implementation; maintain links from requirement to route/schema/template, test, and evidence.
- Review changes that affect scoring, timer rules, authorization, deletion, or database structure before integration.
- Keep test data synthetic and test databases isolated from normal application data.
- Review documentation against the current branch and commit; distinguish implemented behavior, proposed controls, and unverified work.
- Preserve a known-issues list and record team decisions for accepted risks. Reassess after schema, auth, timer, deployment, or student-data changes.
- Capture evidence directly from actual tools and browsers. Do not create screenshots that imply tests or Jira statuses that did not occur.

## 9. Known gaps to resolve or explicitly accept

These are review targets visible from the current `main` source and repository, not claims that a defect has been reproduced in a running deployment:

- `src/app.py` has a development secret fallback (`dev-change-me`) and starts Flask with `debug=True` when run directly; verify deployment does not expose these settings.
- State-changing forms do not show a CSRF token mechanism in the current templates/application.
- Public registration permits a user to select the examiner role; confirm that this matches the intended trust model.
- Question rows can be edited/deleted after attempts; answer records cascade on question deletion, while result breakdowns use current questions. Define and test historical-result policy.
- Exam pass marks are checked for non-negativity but are not visibly bounded by available marks.
- Existing test inventory includes two browser timer checks marked “To verify”; their completion must be evidenced before claiming full timer verification.
- No accessibility audit, browser compatibility matrix, load test, or database restore rehearsal is evidenced in the current `main` tree.
- Remote branch `origin/siddhi/oems-code-updates` has commits adding hardening and backup-related work, but these changes are not part of `main` at this plan's baseline. This plan does not treat them as integrated or verified.

These items should be triaged against requirements and intended deployment context. A plan entry is not a substitute for an approved fix or a recorded risk acceptance.

## 10. Evidence record template

Use one record for each test run or review:

```text
Evidence ID:
Requirement / Jira issue:
Commit hash:
Date and timezone:
Environment (OS, Python, Flask, browser if relevant):
Command or manual steps:
Expected result:
Actual result:
Pass / fail / blocked:
Defect link(s):
Executed by / reviewed by:
Evidence location:
```

## 11. Review cadence

Review quality risks during backlog refinement and sprint planning, update test coverage when behavior changes, and run regression checks before a demonstration or submission. Revisit this plan whenever the architecture, data model, exam rules, or deployment target changes. The team should add actual owners, dates, decisions, and evidence links in its project tracker rather than inferring them from this template.
