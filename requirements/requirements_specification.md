# Online Examination Management System (OEMS) — Requirements Specification

**Prepared by:** Siddhi Batra — Requirements & Analysis  
**Version:** 1.0 | **Date:** 10 December 2026  
**Technology in supplied repository:** Python Flask, SQLite, HTML templates

> **Accuracy note:** This document is based on the supplied `src/app.py`, `src/schema.sql` and templates. Functional requirements marked implemented correspond to behavior visible in that source. NFR targets and recommendations are proposals to verify, not claims that they are already achieved.

## 1. Problem Statement

Traditional examination processes can involve manual question paper preparation, physical examination arrangements, manual answer evaluation and result preparation. These activities may require considerable time and effort and can make examination administration difficult to manage.

The Online Examination Management System (OEMS) provides a web-based platform in which examiners can create and manage examinations and students can attempt available multiple-choice-question (MCQ) examinations online. The system stores examination attempts and answers, automatically evaluates submitted MCQ responses, calculates scores and percentages, and records pass/fail results. The project addresses the need for a more organized digital process for creating examinations, conducting attempts, evaluating objective answers and viewing results.

## 2. Project Objectives

1. Provide a web-based platform for conducting MCQ examinations.
2. Allow students and examiners to register and log in.
3. Provide role-specific access for students and examiners.
4. Allow examiners to create examinations with a duration and pass-mark value.
5. Allow examiners to add, edit and delete examination questions.
6. Allow students to view examinations that contain questions and start an attempt.
7. Enforce an examination duration using server-side timing and finalize an attempt when time expires.
8. Store student answers and prevent a second attempt for the same examination.
9. Automatically evaluate MCQ answers and calculate score, total marks, percentage and pass/fail status.
10. Allow examiners to view results and attempt summaries for examinations they created.

## 3. Project Scope

### 3.1 In scope — represented in supplied application
- Student and examiner registration, login and logout.
- Role-based student and examiner routes.
- Examiner creation and deletion of examinations.
- Examiner addition, editing and deletion of MCQ questions.
- Four options per question and one correct option.
- Examination duration and pass-mark configuration.
- Student view of available examinations.
- Starting, resuming and submitting an in-progress attempt.
- Server-side time-limit checks and automatic finalization after expiry.
- Automatic MCQ evaluation and result calculation/display.
- Examiner view of results for examinations they created.

### 3.2 Out of scope / not evidenced in supplied application
Dedicated administrator dashboard; live video proctoring or AI cheating detection; essay evaluation; email/SMS notifications; payment processing; native mobile application; multi-factor authentication; external student-information-system integration; advanced analytics beyond the current result summary.

## 4. Functional Requirements (FR)

Functional requirements describe **what the system does**.

| ID | Requirement | Actor | Status in supplied code |
|---|---|---|---|
| FR-01 | The system shall allow a user to register using name, email, password and role. | Student / Examiner | Implemented |
| FR-02 | The system shall validate required registration fields, basic email format, minimum password length and permitted role values. | Student / Examiner | Implemented |
| FR-03 | The system shall prevent registration with an email address already registered. | Student / Examiner | Implemented |
| FR-04 | The system shall allow registered users to log in using email and password. | Student / Examiner | Implemented |
| FR-05 | The system shall allow a logged-in user to log out. | Student / Examiner | Implemented |
| FR-06 | The system shall direct users to the dashboard appropriate to their role. | Student / Examiner | Implemented |
| FR-07 | The system shall restrict examiner functions to authenticated examiner accounts. | Examiner | Implemented |
| FR-08 | The system shall restrict student examination functions to authenticated student accounts. | Student | Implemented |
| FR-09 | The system shall allow an examiner to create an examination with title, duration and pass marks. | Examiner | Implemented |
| FR-10 | The system shall allow an examiner to view and manage examinations created by that examiner. | Examiner | Implemented |
| FR-11 | The system shall allow an examiner to add an MCQ with question text, four options, one correct option and marks. | Examiner | Implemented |
| FR-12 | The system shall validate question text, all four options, correct option A/B/C/D and marks of at least one. | Examiner | Implemented |
| FR-13 | The system shall allow an examiner to edit a question belonging to an examination they created. | Examiner | Implemented |
| FR-14 | The system shall allow an examiner to delete a question belonging to an examination they created. | Examiner | Implemented |
| FR-15 | The system shall allow an examiner to delete an examination they created. | Examiner | Implemented |
| FR-16 | The system shall display examinations containing at least one question to students. | Student | Implemented |
| FR-17 | The system shall allow a student to start an examination attempt. | Student | Implemented |
| FR-18 | The system shall allow a student to return to an existing in-progress attempt. | Student | Implemented |
| FR-19 | The system shall display question text and options without sending the correct-answer key to the student's browser. | Student | Implemented |
| FR-20 | The system shall enforce the examination duration using the attempt start time recorded by the server. | Student | Implemented |
| FR-21 | The system shall store selected options when an attempt is submitted within the permitted time. | Student | Implemented |
| FR-22 | The system shall finalize an attempt when time expires, subject to the configured submission grace period. | System | Implemented |
| FR-23 | The system shall evaluate submitted MCQ answers against stored correct options. | System | Implemented |
| FR-24 | The system shall calculate score, total marks, percentage and pass/fail status. | System | Implemented |
| FR-25 | The system shall prevent a student from starting another attempt for the same exam after the existing attempt is no longer in progress. | Student | Implemented |
| FR-26 | The system shall display the result and correct/wrong/unanswered breakdown to the student. | Student | Implemented |
| FR-27 | The system shall allow an examiner to view results for attempts in examinations created by that examiner. | Examiner | Implemented |

## 5. Non-Functional Requirements (NFR)

Non-functional requirements describe **how well or under what quality conditions the system should work**. Numeric targets below are proposed acceptance criteria and require testing.

| ID | Quality | Requirement / proposed acceptance criterion |
|---|---|---|
| NFR-01 | Security | Passwords shall be stored as hashes, not plain text. The supplied application uses Werkzeug password-hashing functions. |
| NFR-02 | Authorization | Protected student and examiner routes shall check login state and role before granting access. |
| NFR-03 | Answer confidentiality | Correct MCQ options shall remain server-side during the student examination view. |
| NFR-04 | Performance | Under an agreed classroom test load, common page requests should complete within 3 seconds for at least 95% of requests; verify with load testing. |
| NFR-05 | Reliability | A successfully submitted attempt and result shall be stored and remain available after navigation or a new login. |
| NFR-06 | Data integrity | Database constraints shall prevent duplicate emails, invalid role/answer values and duplicate attempts for the same student and exam. |
| NFR-07 | Usability | Registration, login, exam attempt, submission and exam creation should be understandable without specialist training. Validate with user testing. |
| NFR-08 | Compatibility | Test the web interface on current versions of commonly used desktop browsers. |
| NFR-09 | Maintainability | Keep application logic, templates, database schema and project documentation organized in their respective folders. |
| NFR-10 | Privacy | Student and examination records shall be accessible only to authenticated users with required role and ownership permissions. |
| NFR-11 | Availability | The deployed system should be available during scheduled examination windows; agree and measure an availability target. |
| NFR-12 | Recoverability | Establish and test a database backup and restore procedure before production use. |

## 6. Stakeholders

| Stakeholder | Interest / responsibility | Interaction |
|---|---|---|
| Students | Attempt exams, submit answers and view results. | Student dashboard, exam attempt and result pages. |
| Examiners | Create exams, manage questions, configure duration/pass marks and review results. | Examiner dashboard, exam management and results pages. |
| Educational institution | Expects fair, dependable and manageable examinations. | Defines examination policies and authorizes system use. |
| Project coordinator / faculty | Reviews project scope, progress and deliverables. | Reviews Jira issues and project artefacts; not a separate app role. |
| Development team | Implements, tests, documents and maintains the application. | Source code, database, Git and Jira. |
| Database / deployment maintainer | Maintains stored records, configuration, backups and recovery. | SQLite database and deployment environment; not a separate app login role. |

## 7. Assumptions and Constraints

**Assumptions:** Users have a supported browser and network access; examiners enter accurate question content and answer keys; the institution defines examination rules and pass criteria.

**Constraints:** The supplied MVP uses Flask and SQLite; the current question type is four-option MCQ; the only account roles are `student` and `examiner`; it is a web application, not a native mobile app. The supplied code has a development secret-key fallback and runs with debug mode; deployment must configure a strong `OEMS_SECRET_KEY` and disable debug mode.

## 8. Acceptance Overview

The requirements-analysis deliverable is complete when the problem statement, objectives, scope, stakeholder list, uniquely numbered FRs, testable NFRs, use case diagram, user stories and ethical mitigation table are documented and linked to Jira tasks. Each Jira task should be marked Done only after its deliverable is reviewed and committed.
