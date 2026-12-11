# OEMS-13 | Work Breakdown Structure and risk register

**Basis:** Current `main` application and the requested project deliverables. This is a structured scope breakdown and planning aid. It does not assert Jira status, task ownership, historical effort, or actual completion beyond source code visible in the repository.

## Work Breakdown Structure

| WBS | Work package | Included work / output | Dependency or acceptance evidence | Status basis |
|---|---|---|---|---|
| 1.0 | OEMS project delivery | Deliver an MCQ examination MVP and project artefacts. | Agreed project scope and review. | Project scope stated in README and requirements material. |
| 1.1 | Requirements and stakeholder analysis | Problem, objectives, scope, FR/NFR, stakeholders, user stories, ethical considerations. | Trace requirements to user flows; stakeholder review. | Artifacts exist on the inspected documentation branch, not current `main`. |
| 1.2 | Process and project planning | Scrum process, WBS, risk register, timeline. | Confirm roles, cadence, dates, and Jira issue mapping. | OEMS-12/13/14 documentation deliverables. |
| 1.3 | Application foundation | Flask setup, request lifecycle, SQLite initialization and schema. | App starts; schema creates required tables and constraints. | Evidenced in current `src/app.py` and `src/schema.sql`. |
| 1.4 | Authentication and authorization | Student/examiner registration, login/logout, role checks, ownership checks. | Verify valid/invalid credentials and cross-role/owner access. | Behavior evidenced in current source; verification not reported. |
| 1.5 | Examiner exam authoring | Create/delete exams; add/edit/delete four-option MCQs; duration and pass marks. | Validate forms and ensure exam ownership is enforced. | Behavior evidenced in current source. |
| 1.6 | Student exam flow | Available exam list; start/resume; timed questions; answer and submit. | Verify server-side timing, grace period and one-attempt rule. | Behavior evidenced in current source. |
| 1.7 | Evaluation and results | Compare answers; calculate score/total/percentage/pass-fail; show summaries. | Check boundary cases and consistency after exam edits. | Behavior evidenced in current source. |
| 1.8 | Quality assurance | Requirements review, design/code review, functional/security/data/UI checks, defect handling. | Execute recorded checks and retain results. | Quality plan is a proposal; main has no tests. |
| 1.9 | Project documentation | OEMS-12, 13, 14, 32, 34, 35 and 36 artifacts. | Review each file and ensure claims match sources. | This documentation pack. |
| 1.10 | Evidence and handoff | Capture Jira, GitHub repository and commit evidence; link files to issues. | Genuine, dated screenshots and reviewed commits. | Screenshots remain outstanding. |

## Dependency view

```text
Requirements and data model
          |
          v
Flask foundation + SQLite schema
          |
          v
Authentication and role checks
          |
          +--------------------+
          v                    v
Examiner authoring       Student attempt flow
          |                    |
          +---------+----------+
                    v
          Evaluation and results
                    |
                    v
  Verification, evidence, documentation, handoff
```

## Risk register

Ratings are an initial qualitative assessment for planning, not measured project data. Likelihood and impact should be reviewed with the team. Priority is a planning judgment, not an observed incident.

| ID | Risk and basis | Likelihood | Impact | Priority | Response / verification |
|---|---|---:|---:|---:|---|
| R-01 | Session security may be weak if the development fallback secret is used; the current app defines `dev-change-me`. | Medium | High | High | Configure a strong environment secret in deployment; verify cookies and deployment config; do not deploy Flask debug mode. |
| R-02 | State-changing forms lack CSRF protection in current `main`. | Medium | High | High | Add CSRF protection in an approved code change; verify every state-changing route. The alternate remote branch contains a candidate implementation, but it is not merged. |
| R-03 | Broad public role selection allows self-registration as examiner. | Medium | High | High | Confirm the intended trust model; restrict examiner creation or add an approval flow if institutional policy requires it. |
| R-04 | Editing or deleting questions after attempts can make stored results and current question breakdown inconsistent. | Medium | High | High | Freeze exam content after attempts, version it, or record immutable attempt snapshots; test historical result consistency. |
| R-05 | Pass marks can exceed the possible total marks. | Medium | Medium | Medium | Validate pass marks against total marks when publishing/starting an exam and test zero, boundary, and over-total values. |
| R-06 | A request arriving after the timer grace window is finalized without accepting answers. Connectivity delay may disadvantage a student. | Medium | High | High | Test timing boundaries and define institutional accommodation/incident policy; monitor and document exact server rule. |
| R-07 | SQLite backup/recovery and operational procedures are not present on current `main`. | Medium | High | High | Define backup cadence and retention; conduct and record restore rehearsal before production use. |
| R-08 | No automated tests are present on current `main`, so regressions may go undetected. | High | Medium | High | Add repeatable functional and authorization tests; record environment, command, result, and defects. Do not count tests on another branch as main results. |
| R-09 | Accessibility and cross-browser behavior have not been evidenced by an audit. | Medium | Medium | Medium | Perform keyboard, contrast, labels, screen-reader, and supported-browser checks; record findings. |
| R-10 | Individual Jira issue dates and dependencies were not verified; only the Sprint 1 window (6–20 December 2026) was visible. | Medium | Medium | Medium | Confirm the board timeline or issue date export before replacing the relative work sequence with task-level calendar dates. |
| R-11 | Evidence screenshots are needed to support issue completion, but no captures are in the repository. | High | Medium | High | Capture genuine screenshots of the actual project board, repository, and relevant commits; preserve date/context and avoid exposing secrets. |
| R-12 | Documentation may drift from application behavior or from a branch that is not merged. | Medium | Medium | Medium | Review every implementation claim against `main`; identify branch-only changes clearly; recheck after merges. |

## Risk review cadence

Review risks at planning checkpoints and when a change affects authentication, exam timing, scoring, student data, or release readiness. Record the review date, decision, action, and named owner in Jira or the project risk log. Assign owners only after the team confirms responsibility.
