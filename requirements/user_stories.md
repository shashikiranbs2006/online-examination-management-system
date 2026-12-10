# User Stories and Acceptance Criteria — OEMS

Format: **As a [user], I want [capability], so that [benefit].**

| ID | User story | Acceptance criteria |
|---|---|---|
| US-01 | As a student, I want to register so that I can access the examination system. | Valid details create an account; duplicate email is rejected; password meets minimum length. |
| US-02 | As an examiner, I want to register so that I can create and manage examinations. | Valid details create an examiner account; duplicate email and invalid role are rejected. |
| US-03 | As a registered user, I want to log in and log out so that I can access and end my session. | Correct credentials start a session; invalid credentials show an error; logout clears the session. |
| US-04 | As a student, I want to see available examinations so that I can choose an exam. | Dashboard lists examinations containing at least one question. |
| US-05 | As an examiner, I want to create an examination so that I can prepare an assessment. | Exam is created with non-empty title, duration of at least one minute and pass marks zero or greater. |
| US-06 | As an examiner, I want to add MCQ questions so that students can be assessed. | Question has text, four non-empty options, a correct option A–D and marks of at least one. |
| US-07 | As an examiner, I want to edit or delete my questions so that I can maintain accurate content. | Only the exam owner can modify or delete its questions; successful changes appear in exam management. |
| US-08 | As an examiner, I want to delete an exam I created so that outdated assessments can be removed. | Only the owning examiner can delete the exam. |
| US-09 | As a student, I want to start or resume an in-progress exam so that I can complete the assessment. | First start creates an attempt; an in-progress attempt can be reopened; a completed attempt cannot restart. |
| US-10 | As a student, I want to answer and submit MCQs within the time limit so that my responses can be evaluated. | Server records start time; A–D selections are stored; expiry finalizes the attempt using server-side time checks. |
| US-11 | As a student, I want my answers evaluated automatically so that I receive a score. | System compares submitted options with stored answer key and records score, total, percentage and pass/fail status. |
| US-12 | As a student, I want to view my result and answer breakdown so that I can understand my performance. | After submission, result page displays score and correct/wrong/unanswered counts. |
| US-13 | As an examiner, I want to view results for my examinations so that I can review student performance. | Examiner sees attempts and summaries only for examinations they created. |

## Suggested Jira grouping
- US-01–US-03: Registration and Authentication
- US-04, US-09, US-10, US-12: Student Examination Flow
- US-05–US-08, US-13: Examiner Examination Management
- US-11: Automatic Evaluation and Results
