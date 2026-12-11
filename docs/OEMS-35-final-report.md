# Online Examination Management System

## Project process, plan, quality and delivery report

**Project scope:** Full OEMS project work represented in the Jira project; seven assigned documentation deliverables are included within that scope  
**Prepared / Jira snapshot:** 10 December 2026  
**Project baseline reviewed:** Git branch `main`, commit `d6a3618`  
**Jira sprint window observed:** OEMS Sprint 1, 6–20 December 2026; task-level schedule dates are not confirmed

---

## Executive summary

The Online Examination Management System (OEMS) is a web-based MVP for creating and taking timed multiple-choice examinations. The current `main` implementation uses Python Flask, SQLite, server-rendered Jinja templates, HTML/CSS, and browser JavaScript. Examiners can manage exams and questions. Students can start or resume an attempt, submit answers, and view automatically calculated results. Examiners can review result summaries for their exams.

This report covers the full project lifecycle represented in Jira: requirements and stakeholder analysis; use cases and user stories; system and data design; ethics and mitigation; Flask/SQLite MVP development; testing and quality; source-control integration; project planning; evidence; final reporting; presentation; and demo rehearsal. It includes the seven assigned documentation deliverables as a subset of that wider project. Jira showed OEMS Sprint 1 running 6–20 December 2026 on the review date. Individual issue dates were not verified, so task bars remain a relative sequence for the broader project and are not mapped to that Sprint. The quality plan is prospective: current `main` contains no automated test suite, so this report makes no test-pass claims.

## 1. Project baseline and scope

### 1.1 Product purpose

OEMS supports the digital preparation, delivery, evaluation, and review of objective MCQ examinations. The current application has two account roles: student and examiner. It does not expose a dedicated administrator role.

### 1.2 Implemented functionality visible in current source

- Registration with name, email, password, and selected student/examiner role; duplicate email is rejected.
- Login, logout, role-specific dashboards, and role-protected routes.
- Examiner creation and deletion of exams, and addition, editing, and deletion of four-option MCQs.
- Exam duration and pass-mark configuration.
- Student listing of exams containing questions; one attempt per student per exam; start and resume of in-progress attempts.
- Server-recorded attempt start time, browser countdown, and server-side submission deadline with a 30-second grace period.
- Answer storage and automatic calculation of score, total, percentage, and pass/fail status.
- Student result and answer breakdown pages, plus examiner results for owned exams.

These are source observations, not independently tested outcomes.

### 1.3 Architecture and data

The browser submits HTML forms to Flask routes. Flask validates input, enforces session/role/ownership checks, and reads or writes SQLite via parameterized `sqlite3` statements. Jinja renders the resulting pages. The six schema entities are `users`, `exams`, `questions`, `attempts`, `answers`, and `results`. Constraints include unique user emails, one attempt per student/exam, one answer per attempt/question, permitted roles/options/status values, and foreign-key relationships.

### 1.4 Scope limits

The current code implements objective MCQ exams. Essay grading, proctoring, notifications, native mobile support, external student-system integration, and advanced analytics are not evidenced. The current `main` app uses a development secret fallback, starts with debug enabled when run directly, and does not include CSRF tokens. These are quality risks, not documented enhancements already delivered.

### 1.5 Project-wide Jira work coverage

The Jira project organizes work under Problem & Requirements, Software Design, MVP Development, Ethics & Professional, Repository & Tools, Planning & Scheduling, and Report, Presentation & Demo. The backlog showed 24 work items in OEMS Sprint 1 (6–20 December 2026). The following visible issue summaries establish the coverage of this report; Jira status is a point-in-time snapshot, not a claim of source-code verification or final acceptance.

| Project area | Visible Jira work | Snapshot on 10 Dec 2026 |
|---|---|---|
| Requirements | OEMS-11 stakeholder list and functional/non-functional requirements; OEMS-26 use-case diagram and user stories | In Progress |
| Software design | OEMS-15/16 DFD levels 0–2 and data dictionary; OEMS-17 submission-to-result sequence; OEMS-18 architecture and technology justification; OEMS-25 ER diagram and database schema | OEMS-15–18 Done; OEMS-25 To Do |
| MVP and quality | OEMS-20 Flask skeleton and SQLite schema; OEMS-29 timed exam-taking; OEMS-31 test cases and bug fixes | OEMS-20 Done; OEMS-29 and OEMS-31 In Progress |
| Ethics and professional practice | OEMS-33 ethical issues and mitigations | In Progress |
| Repository and tools | OEMS-19 repository, README and folder structure; OEMS-27 GitHub/Jira link; OEMS-34 evidence screenshots | OEMS-19 Done; OEMS-27 In Progress; OEMS-34 To Do |
| Planning and scheduling | OEMS-12 Scrum model; OEMS-13 WBS and risks; OEMS-14 timeline; OEMS-32 quality plan | OEMS-32 To Do; dates for the other assigned work items not confirmed in the visible board snapshot |
| Report, presentation and demo | OEMS-35 final report PDF; OEMS-36 slides; OEMS-37 four-person demo rehearsal | To Do |

The Jira board showed OEMS-19, OEMS-15, OEMS-16, OEMS-17, OEMS-18, and OEMS-20 as Done; OEMS-11, OEMS-26, OEMS-27, OEMS-29, OEMS-31, and OEMS-33 as In Progress; and OEMS-25 plus OEMS-32, OEMS-34, OEMS-35, OEMS-36, and OEMS-37 as To Do. These are board states observed on 10 December 2026. They do not establish that a delivered artifact is present in the current `main` branch; the requirements/design documents are on the separate inspected documentation branch.

### 1.6 Project lifecycle and traceability

The project's intended flow is: identify users and requirements; model use cases and ethical concerns; design data, architecture, and interactions; implement the Flask/SQLite application; verify functional and quality requirements; link the repository and Jira issues; prepare the project report and presentation; rehearse the demonstration; and capture evidence. The current source directly supports the application portion. Jira status and the inspected requirements branch provide planning context, while acceptance evidence and test outcomes still need confirmation against the team's shared repository and actual test execution.

## 2. OEMS-12: Scrum process model and justification

The Scrum diagram in this pack shows Product Backlog, Sprint Planning, Sprint Backlog, Sprint work, Increment, Sprint Review, and Sprint Retrospective in a repeating cycle. Quality checks and backlog maintenance continue throughout each Sprint.

Scrum fits the product's incremental workflows. Authentication supports both roles; examiner authoring creates the questions students need; timed attempts create the answers that evaluation and result pages consume. The team can inspect these working flows incrementally and change backlog order as requirements or review feedback emerge.

The repository does not identify actual Scrum accountabilities or Sprint length. The diagram uses standard Scrum role names only as generic accountabilities and does not assign project members to them. The process model should be confirmed against team/Jira records before anyone presents it as a historical account.

## 3. OEMS-13: Work Breakdown Structure and risk register

The WBS groups the project into requirements and planning, application foundation, authentication/authorization, examiner authoring, student exam flow, evaluation/results, quality assurance, documentation, and evidence/handoff. Dependencies follow the actual application flow: question data precedes student attempts; saved answers and the answer key precede evaluation; integrated checks follow a usable end-to-end flow.

The risk register highlights security configuration, missing CSRF protection on `main`, unrestricted examiner self-selection, post-attempt question edits, impossible pass marks, deadline/network edge cases, absent backup/restore evidence, no automated tests on `main`, accessibility gaps, unverified issue-level schedule dates, and incomplete screenshots. Ratings are qualitative planning judgments and should be reviewed by the project team.

## 4. OEMS-14: Gantt schedule and Jira sprint window

The Jira board shows OEMS Sprint 1 from 6 December through 20 December 2026. The Gantt chart groups the wider project lifecycle into six relative planning windows aligned to dependency order: requirements and planning; foundation and access; authoring; student attempts; evaluation; then integrated quality checks, evidence, documentation and demo preparation. The sprint dates are verified board dates, but the six relative windows are not mapped to that two-week sprint. Per-issue start/end dates and work-package calendar assignments were not verified.

W1-W6 are relative sequencing windows, not calendar dates, effort estimates, task assignments, or completed status. The observed sprint window is provided as separate Jira context; it does not assert that every project work package fits within that Sprint. Update individual bars from Jira issue dates and team capacity before treating them as a baseline.

## 5. OEMS-32: Quality plan

The quality plan sets objectives for authorization, answer-key confidentiality, correct scoring, timing fairness, data integrity, usability/accessibility, and traceable evidence. It proposes requirements review, code review, unit and integration checks, security checks, UI/accessibility review, backup/restore rehearsal, and user acceptance review.

Release acceptance criteria cover registration, role boundaries, authoring validation, one-attempt behavior, server timing and grace boundaries, scoring edge cases, answer-key privacy, persistence, database constraints, and documentation. The defect log should include steps, expected/actual behavior, severity, affected requirement and build commit. Critical and high-severity defects should be resolved before release or explicitly accepted by an authorized reviewer.

No automated tests or quality results are present on current `main`. A separate remote branch includes tests and security code, but it is not merged and is not counted as main-branch verification.

## 6. OEMS-34: Evidence and submission checklist

The evidence folder contains a checklist for genuine captures of the Jira board, Jira Timeline, completion state for assigned issues, GitHub `docs/` contents, and GitHub commits. The project backlog and sprint range were inspected read-only, but no image was saved as evidence. No screenshot has been fabricated or included. Capture the screenshots from the actual pages and add them after the documentation commit is pushed.

Before marking the seven issues Done, confirm the relevant file is committed and visible in GitHub, attach or link the deliverable in Jira, update the issue status according to the team's process, and save the resulting genuine evidence.

## 7. Project-wide conclusion and handoff

The repository demonstrates a functioning scope for an MCQ examination MVP: role-based examiner and student flows, exam authoring, timed attempts, automatic scoring, and result views. Jira tracks the broader lifecycle, including requirements, design, ethics, testing, release documentation, and demo rehearsal. Those project-management work items should be accepted only against their actual artifacts and team review; this report does not imply all Jira work is complete. The immediate handoff is to review and commit the documentation, link the artifacts to the corresponding Jira issues, execute and record outstanding tests, and prepare genuine GitHub/Jira evidence. The final project demonstration should follow the four-person rehearsal task in Jira, using only confirmed presenters and completed features.

## 8. Limitations and decisions required

Confirm actual Scrum role assignments and event cadence; verify issue-level Jira dates and dependencies before replacing the relative task bars; review risk ratings and owners; execute and record quality checks; capture Jira/GitHub evidence after the documentation is pushed and Jira issues are updated; and resolve security and exam-content lifecycle risks before production use.

## Appendix A. Source and provenance

Primary application evidence: repository `README.md`, `src/app.py`, `src/schema.sql`, and `src/templates/` on `main` at `d6a3618`. Jira project scope and the OEMS Sprint 1 dates/status snapshot were read from the authenticated project backlog on 10 December 2026; no screenshots were saved and no issue-level target dates were verified.

Reusable scope terminology was reviewed from `origin/siddhi/requirements-documentation` (requirements, stakeholder register, user stories, use-case diagram, ethical-issues table, and Jira task breakdown). Those files were not copied or merged. `origin/siddhi/oems-code-updates` was inspected for application differences; it adds CSRF/security changes, a backup utility, and tests that are absent from `main`.

Scrum terminology reference: Schwaber, Ken, and Jeff Sutherland, *The Scrum Guide*, November 2020, https://scrumguides.org/scrum-guide.html.
