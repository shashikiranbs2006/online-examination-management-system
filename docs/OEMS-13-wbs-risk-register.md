# OEMS-13 | Work Breakdown Structure and Risk Register

## Document purpose and planning basis

This WBS organizes the work needed to deliver and review the Online Examination Management System (OEMS), from requirements through demonstration. It reflects the current Flask/SQLite application, its committed test suite and the project work areas/issues visible on the Jira board. It is a planning structure: work-package owners, estimates, completion claims, and issue dates are intentionally left unassigned unless confirmed by the team.

The Jira issue keys below were read from the project backlog on 10 December 2026. They are included as traceability references, not as a current status report. Application source on `main` was last changed in `d0da6a0`; later commits contain documentation changes only. Application source was not changed for this deliverable.

## Work Breakdown Structure

| WBS | Work package | Scope and outputs | Dependency | Acceptance evidence / completion check | Jira trace (where observed) |
|---|---|---|---|---|---|
| **1.0** | **Project governance and planning** | Product objective, scope, work ordering, coordination, schedule, risk and quality planning. | Project brief and stakeholder expectations. | Approved scope; coherent backlog and plan; risks reviewed; owners and dates confirmed by the team. | OEMS-12, OEMS-13, OEMS-14, OEMS-32 |
| 1.1 | Define product purpose and boundaries | State the problem, objectives, assumptions, constraints, in-scope/out-of-scope behavior. | Initial project brief. | Scope agrees with actual product and stakeholders; exclusions are explicit. | OEMS-11 |
| 1.2 | Identify stakeholders and requirements | Stakeholders, functional and non-functional requirements, traceability to user needs. | 1.1. | Requirements are numbered, testable where possible, and reviewed. | OEMS-11 |
| 1.3 | Model user needs | Student/examiner use cases and user stories with acceptance criteria. | 1.2. | Diagram and stories cover the intended user flows without claiming unimplemented features. | OEMS-26 |
| 1.4 | Plan iterative delivery | Scrum process, WBS, risk register, schedule and Definition of Done. | 1.1–1.3; team capacity. | Team confirms working practices, dates, owners and acceptance rules. | OEMS-12, OEMS-13, OEMS-14 |
| **2.0** | **System and data design** | Architecture, data model and interaction designs that support the product requirements. | Reviewed requirements and user flows. | Design artifacts agree with one another and with the implemented system. | Software Design work area |
| 2.1 | Describe system architecture and technology | Browser, Flask/Jinja application, SQLite persistence, request and response responsibilities; technology rationale. | 1.2. | Architecture diagram identifies real components and boundaries. | OEMS-18 |
| 2.2 | Model data movement and structures | Context/DFD levels, data dictionary, entities and relationships. | Requirements and architecture. | DFDs and data definitions are consistent with routes and `src/schema.sql`. | OEMS-15, OEMS-16, OEMS-25 |
| 2.3 | Model attempt-to-result interaction | Sequence of exam selection, attempt creation, answer submission, evaluation and result display. | 2.2; defined timer/scoring rules. | Sequence includes relevant actors, persisted records and expiry paths. | OEMS-17 |
| **3.0** | **Repository and application foundation** | Shared source structure, Flask application startup, SQLite schema and persistence layer. | 1.0–2.0. | A clean checkout can install the declared dependency, initialize the schema and run the app using the documented procedure. | OEMS-19, OEMS-20 |
| 3.1 | Establish repository and working structure | GitHub repository, README, source and supporting project folders. | Project setup. | Repository is accessible to the team; README paths and run steps match the tree. | OEMS-19 |
| 3.2 | Build Flask and SQLite foundation | Route/application setup, connection lifecycle, schema initialization, foreign-key enforcement. | 2.1–2.2; repository. | Required tables and constraints initialize; database connections close with requests. | OEMS-20 |
| 3.3 | Provide authentication and role access | Student/examiner registration, login/logout, role-protected routes, exam ownership checks. | 3.2. | Valid/invalid account, wrong-role and cross-owner cases behave as specified. | MVP Development work area; source in `src/app.py` |
| **4.0** | **Examiner exam authoring and administration** | Exam lifecycle and four-option MCQ authoring for examiners. | 3.2–3.3. | Examiner can create and manage only owned exams; invalid question data is rejected. | OEMS-22 in source history; MVP Development work area |
| 4.1 | Create and manage exams | Title, duration and pass-mark configuration; examiner listing and deletion. | 3.3. | Form validation and ownership are enforced; deleting an exam has understood data consequences. | MVP Development work area |
| 4.2 | Create and maintain MCQs | Question, four options, correct choice and marks; add/edit/delete flows. | 4.1. | Required fields, option key and positive marks validate; answer-key exposure is prevented in student views. | MVP Development work area |
| **5.0** | **Student attempt and evaluation lifecycle** | Exam discovery, one attempt per student/exam, timed attempt, submission, automatic result and review. | 4.0; stable data model. | End-to-end attempt persists answers and result, enforces the server time rule, and displays the student's own result. | OEMS-29; implementation in `src/app.py` |
| 5.1 | Discover, start and resume exams | List exams containing questions; create or resume the student's in-progress attempt. | 4.2. | Empty exams are unavailable; a second attempt is prevented by application rule and database constraint. | MVP Development work area |
| 5.2 | Enforce timing and submit answers | Server-recorded UTC start, browser countdown, submission deadline and configured 30-second grace period. | 5.1. | On-time, grace-window, late, and return-after-expiry scenarios have verified outcomes. | OEMS-29 |
| 5.3 | Evaluate and show results | Score, total, percentage, pass/fail, answer breakdown and examiner result summary. | 5.2; stable exam/question records. | Correct, wrong, unanswered, boundary and privacy cases are consistent in stored and displayed results. | OEMS-24 in source history; MVP Development work area |
| **6.0** | **Quality, security and professional practice** | Verification, defect correction, security/privacy/fairness review, accessibility and operational readiness. | Incremental implementation; requirements and design. | Check results and unresolved defects are recorded; release criteria are reviewed. | OEMS-31, OEMS-32, OEMS-33 |
| 6.1 | Test and correct behavior | Automated functional/security tests plus manual browser and end-to-end checks. | Testable implementation and acceptance criteria. | Test report is current and reproducible; known gaps are visible. The repository's `report/test-cases.md` records 23 automated cases as passing on its last run and marks two browser timer cases to verify. | OEMS-31 |
| 6.2 | Review security, privacy and fairness | Session-secret/debug configuration, role enrollment, CSRF, exam-content integrity, timing policy, student data access. | 3.3–5.3. | Threat and fairness checks have owners and evidence; deployment configuration is reviewed. | OEMS-33; quality work |
| 6.3 | Review usability and accessibility | Keyboard use, labels, contrast, error feedback and supported-browser behavior. | Working templates and styles. | Manual findings are recorded against agreed accessibility/browser criteria. | Quality work; no audit evidence confirmed in current source |
| 6.4 | Plan recovery and operations | Database backup, retention, restore, deployment configuration and incident handling. | Data model and deployment context. | A documented backup and restore procedure is rehearsed before production use. | Operational readiness; backup utility is not present on current `main` |
| **7.0** | **Integration, evidence and project handoff** | Link source and Jira, capture genuine evidence, prepare report/presentation and rehearse product demonstration. | Reviewed increments and actual team decisions. | Repository and Jira links work; artifacts match the release; evidence is authentic; demo claims match implemented behavior. | OEMS-27, OEMS-34, OEMS-35, OEMS-36, OEMS-37 |
| 7.1 | Link repository and project tracking | Connect GitHub work to Jira issues and keep references current. | Shared repository and Jira access. | Issue links resolve to the intended commits/files. | OEMS-27 |
| 7.2 | Capture project evidence | Board, timeline, repository and commit screenshots from actual pages. | Current Jira state and pushed commits. | Original captures retain visible project context and contain no fabricated or misleading edits. | OEMS-34 |
| 7.3 | Prepare final report and presentation | Explain problem, requirements, design, product, quality, risks, schedule and current limitations. | Verified project evidence and team review. | All claims cite actual artifacts or are clearly labeled as plans/proposals. | OEMS-35, OEMS-36 |
| 7.4 | Rehearse demonstration and handoff | Rehearse the end-to-end product walkthrough and allocate speaking parts only after team confirmation. | Stable demo environment and agreed presenters. | Demonstration follows working features; setup, fallback and known limitations are understood. | OEMS-37 |

## Dependency overview

```text
Project scope and stakeholders
              |
              v
Requirements, user stories, ethics
              |
              v
Architecture + DFD + ER/schema + sequence design
              |
              v
Repository + Flask/SQLite foundation + authentication
              |
              v
Exam/question authoring
              |
              v
Student attempt + timer + answer persistence
              |
              v
Evaluation + student/examiner result views
              |
              v
Integrated verification + fixes + security/accessibility review
              |
              v
Repository/Jira linkage + evidence + report/slides + demo
```

Quality, security, ethics, and documentation reviews should run throughout delivery rather than being postponed entirely to the final stage. The diagram shows logical dependencies, not a dated or resource-loaded schedule.

## Risk Register

### Rating method

Likelihood and impact are **initial qualitative planning estimates** (Low / Medium / High), not measured incident data. Priority follows the combination of likelihood and impact. The project team should validate ratings, name owners, and set review dates in its working risk log. No individual owner is assigned here because current artifacts do not confirm responsibility.

| ID | Risk and source basis | Likelihood | Impact | Priority | Prevention / mitigation | Trigger and contingency |
|---|---|---:|---:|---:|---|---|
| R-01 | **Weak deployment secret.** `src/app.py` falls back to the literal `dev-change-me` if `OEMS_SECRET_KEY` is not configured. | Medium | High | High | Require a strong environment-provided secret outside development; fail deployment startup if missing; review cookie and session configuration. | If the fallback is found in a running deployment, rotate the secret, invalidate sessions, and review exposure. |
| R-02 | **Debug server exposed.** Direct execution starts Flask with `debug=True`; a development server/debugger must not be exposed to untrusted networks. | Medium | High | High | Use a production WSGI server and disable debug mode in deployment; document deployment command/configuration. | If exposed, remove public access, replace the process, inspect logs, and assess whether secrets or data were exposed. |
| R-03 | **Cross-site request forgery on state-changing forms.** Current `main` has no CSRF token mechanism for exam/user state-changing POST routes. | Medium | High | High | Add a maintained CSRF defense in an approved application change; verify every state-changing endpoint, including deletion and submission. | If a cross-origin state change is confirmed, contain affected access, assess resulting data changes, and restore from a known-good backup if required. |
| R-04 | **Untrusted examiner registration.** Public registration accepts either `student` or `examiner`, allowing anyone to self-select examiner capability. | Medium | High | High | Confirm institutional trust policy; restrict examiner provisioning or require approval/invitation; audit examiner-owned records. | If unauthorized examiner access is identified, disable the account, review exams/results it accessed or changed, and notify the authorized project contact. |
| R-05 | **Exam content changes alter historical interpretation.** Questions can be edited or deleted after attempts; answers reference questions with `ON DELETE CASCADE`, while result breakdowns query current questions. | Medium | High | High | Freeze/version questions once an attempt exists, or store an immutable attempt snapshot; test historical result consistency. | If results no longer reconcile, preserve the database, compare available records/backups, and prevent further exam edits pending review. |
| R-06 | **Impossible pass threshold.** Exam creation accepts any non-negative `pass_marks`; it is not checked against the sum of question marks. | Medium | Medium | Medium | Validate pass marks against the total possible marks at publication/attempt time; cover zero, exact-total and over-total boundaries. | If an active exam has an unreachable threshold, pause or correct it under an approved exam policy and communicate the correction consistently. |
| R-07 | **Timer/network fairness dispute.** The server is authoritative and allows a 30-second grace period; clients/network conditions can still affect answer delivery. | Medium | High | High | Verify just-before/at/after-deadline behavior; define an accommodation/incident policy; show clear remaining-time and submission feedback. | If a disputed attempt occurs, preserve timestamps, apply the documented policy consistently, and require authorized review before changing results. |
| R-08 | **Loss of exam or result records.** Current `main` has no backup/restore utility or rehearsed recovery procedure; SQLite data is stored locally. | Medium | High | High | Define backup frequency, retention, access protection and restore steps; rehearse recovery and record evidence. | On database corruption/loss, stop writes, preserve the original file, restore the latest verified backup, and reconcile affected attempts. |
| R-09 | **Automated tests miss important risks.** The repository has 23 automated cases; `report/test-cases.md` marks two browser timer checks as “To verify.” The suite does not itself demonstrate load, accessibility, production deployment, CSRF, backup/restore or immutable-history coverage. | Medium | High | High | Close the manual timer cases; add focused checks for identified gaps; run tests against a clean checkout and record environment and results. | A failed or unrepeatable check blocks the affected release decision until triaged and recorded. |
| R-10 | **Sensitive student data exposure.** Results include student names/emails for examiners; account, answer and result data reside in SQLite. | Medium | High | High | Enforce ownership/role boundaries; restrict database and backup access; minimize exported data; define retention and incident procedures. | On suspected exposure, restrict access, preserve logs and copies, assess scope, and follow institutional notification policy. |
| R-11 | **No abuse controls for account endpoints.** Login/registration code has no visible rate limiting, lockout, or abuse monitoring. | Medium | Medium | Medium | Set deployment-level request limits and monitoring; assess account recovery and abuse-handling needs. | On repeated credential attacks, apply temporary limits, review access logs, and reset affected credentials through the approved process. |
| R-12 | **Accessibility and browser compatibility are unverified.** Source and committed tests do not evidence a keyboard, screen-reader, contrast, or cross-browser audit. | Medium | Medium | Medium | Test key journeys with keyboard and agreed browsers; inspect labels, focus order, error announcements and contrast; record issues. | If a barrier blocks a user, provide an accessible alternative while prioritizing and verifying a fix. |
| R-13 | **Specification/design/code drift.** Requirements/design material is present on a separate inspected branch, while the active application and tests are on `main`; artifacts can diverge. | Medium | Medium | Medium | Trace each requirement and design artifact to current routes/schema; re-review links after merges; label proposals and unverified decisions. | If a mismatch is found, identify the authoritative decision with the team and update the affected artifact/code before acceptance. |
| R-14 | **Delivery evidence or demo overstates completion.** Jira issues, report, slides, screenshots, and the running product can show different states. | Medium | Medium | Medium | Capture only genuine Jira/GitHub evidence; distinguish implemented behavior from plans; rehearse against the current commit; update status only after review. | If a mismatch is found before submission, correct the artifact or demo claim and leave the Jira task open until its acceptance evidence exists. |

## WBS completion and risk-review rules

- A work package is complete only when its listed output and acceptance evidence have been reviewed; Jira status alone does not prove source or artifact correctness.
- Dependencies are logical gates. The team may overlap work where it can do so without invalidating the acceptance evidence.
- At planning/review checkpoints, record each risk's owner, last-reviewed date, status, evidence, and agreed response in Jira or the project risk log.
- Reassess risks after changes to authentication, exam timing, scoring, question lifecycle, student data handling, database operations, or deployment.
- Do not report the two manual timer cases as passed until they are actually executed and recorded.
