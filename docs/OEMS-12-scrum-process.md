# OEMS-12 | Scrum process model and justification

## Purpose and evidence basis

This deliverable proposes a Scrum process for delivering the Online Examination Management System (OEMS). It is grounded in the Flask/SQLite application, the project work shown on the Jira board, and the requirements and design material inspected on `origin/siddhi/requirements-documentation`.

The Jira board, inspected read-only on **10 December 2026**, showed **OEMS Sprint 1** with the date range **6–20 December 2026** and 24 work items. The Scrum Guide describes Sprints as fixed-length events of one month or less; the Jira date range is consistent with that limit. The board does not establish that the team held every Scrum event or completed the sprint. This diagram is therefore a process model for the project, not evidence of ceremonies that took place.

![OEMS Scrum process model](OEMS-12-scrum-process.svg)

## How the model applies to OEMS

1. **Product Backlog:** Order the project work around user value and delivery risk. Jira already groups work into requirements, software design, MVP development, ethics, repository/tools, planning, and report/presentation/demo. The requirements material describes student and examiner needs; the live application implements their exam workflows.
2. **Sprint Planning:** Agree a Sprint Goal, select a feasible set of Jira items, and make dependencies visible. For OEMS, the goal should connect a usable part of the exam lifecycle—for example, authoring questions before student attempts depend on them.
3. **Sprint Backlog:** Record the selected items and a team-owned plan. The Scrum Guide leaves the Developers to decide how selected work becomes an Increment. The Jira board provides an issue-tracking view, but this document does not claim a specific historical Sprint Backlog or goal.
4. **Sprint work and Daily Scrum:** Implement, integrate, and inspect progress toward the Sprint Goal. A typical dependency chain is requirements and data design → Flask/SQLite foundation and access control → exam authoring → timed student attempts → scoring and results. Daily Scrum is a planning/inspection event, not a status report to an outside manager.
5. **Increment and Definition of Done:** Produce a usable, integrated outcome that meets the team's agreed quality threshold. For the current product, that threshold should include relevant functional and authorization checks, data persistence, review, and documentation. The quality plan in OEMS-32 proposes detailed acceptance checks; it does not report that they have passed.
6. **Sprint Review:** Inspect the Increment with stakeholders, compare it with the product needs, and adapt the Product Backlog. Useful OEMS review scenarios include creating an exam, taking a timed attempt, and checking the resulting score.
7. **Sprint Retrospective:** Agree how the team will improve its way of working. Possible topics include reducing integration delays between the design and MVP tasks, making acceptance evidence clearer, and raising security or fairness risks earlier. These are prompts, not reported retrospective outcomes.

Quality, backlog refinement, and stakeholder collaboration continue across the Sprint. The model follows the Scrum Guide's inspect-and-adapt cycle while leaving implementation tactics and work ownership to the team.

## Why Scrum fits this project

OEMS is an incremental web application with connected but separable capabilities. The existing implementation provides examiner authentication and exam/question management, student exam discovery and timed attempts, answer submission, automatic MCQ scoring, and result views. A working slice can be inspected before the team commits to later improvements.

The Jira work also spans discovery, design, implementation, quality, and delivery. That makes short feedback loops useful: requirements and user stories can be checked against the use-case and data designs; designs can be checked against the running Flask/SQLite system; and exam-taking, scoring, security, and accessibility can be reviewed as the product grows. A Product Backlog makes priorities visible when dependencies, defects, or stakeholder feedback change.

Scrum's transparency, inspection, and adaptation are particularly relevant to examination fairness and answer confidentiality. The system uses server-side timing and keeps the correct answer key out of the student question view. These behaviors should be inspected in each relevant Increment rather than assumed from a diagram. The board currently tracks test cases, ethics, quality planning, evidence, and demo preparation as project work, so the model includes those activities in the team's delivery loop.

## Accountabilities and cadence

The Scrum Guide defines one Product Owner, one Scrum Master, and Developers as accountabilities in the Scrum Team. OEMS repository and Jira material reviewed for this deliverable do not confirm which people held those accountabilities. The diagram names the accountabilities generically and does not assign project members to them. Jira shows the Sprint 1 date range above, but no ceremony records were available to verify its event cadence.

## OEMS example Sprint Goal

> Enable a student to complete a timed MCQ attempt against an examiner-authored exam and inspect the resulting score, with the attempt and result stored consistently.

This is a proposed example derived from the implemented product workflow. It is not presented as the actual Sprint 1 goal.

## Expected outputs and evidence

| Scrum element | OEMS use | Evidence that would support a historical claim |
|---|---|---|
| Product Goal and Product Backlog | Order user outcomes, quality risks, and project work. | Product Goal and Jira backlog history/export. |
| Sprint Planning and Sprint Backlog | Select and plan a feasible Sprint outcome. | Recorded Sprint Goal and selected Jira issues. |
| Sprint and Daily Scrum | Build and adapt toward the Sprint Goal. | Sprint record and team event notes, if maintained. |
| Increment and Definition of Done | Provide a usable, quality-checked product slice. | Commit/release reference plus recorded acceptance checks. |
| Sprint Review | Inspect the product with stakeholders. | Review notes or acceptance feedback. |
| Sprint Retrospective | Identify process changes. | Retrospective decisions/actions, if recorded. |

## Reference

Schwaber, Ken, and Jeff Sutherland. [*The Scrum Guide* (November 2020)](https://scrumguides.org/scrum-guide.html). Scrum terms and event purposes in this deliverable follow the official guide. OEMS examples are based on the current repository and the Jira snapshot described above.
