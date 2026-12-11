# OEMS-12 | Scrum process model and justification

**Purpose:** Describe a Scrum process suitable for the OEMS project and connect it to the current product scope. This is a process recommendation for the project record; the repository does not establish the team's actual Sprint length, event cadence, or formal Scrum role assignments.

![Scrum process model for OEMS](OEMS-12-scrum-process.svg)

## Process model

The diagram shows a recurring Scrum cycle. The Product Backlog holds ordered product work. Sprint Planning selects a feasible Sprint Goal and backlog items for the Sprint Backlog. The team develops and integrates a usable increment during the Sprint, supported by a Daily Scrum. The Sprint Review inspects the increment with stakeholders and informs backlog changes. The Sprint Retrospective identifies process improvements for the next Sprint. Quality checks apply throughout the cycle.

The diagram names the standard Scrum accountabilities as roles, not assigned people. The README lists project responsibilities for requirements and analysis, design and database, development and testing, and project management and documentation. It does not say that those responsibilities map one-to-one to Product Owner, Scrum Master, or Developers.

## Justification for Scrum

OEMS combines separable capabilities: account access, examiner exam authoring, student attempts, timed submission, automatic scoring, and result reporting. These capabilities can be planned as small increments that stakeholders can inspect. A recurring review helps validate usability and examination rules before the team invests in later refinements.

The project also has meaningful dependencies. Authentication and role checks underpin both user flows; the database schema supports exam, question, attempt, answer, and result behavior; timer and submission rules affect evaluation. An ordered backlog and a Sprint Goal make these dependencies visible, while review and retrospective events provide a regular point to surface defects and change priorities.

Scrum is appropriate as a lightweight process for a student MVP because it supports incremental delivery and feedback without requiring a fixed predictive plan for every detail. The Scrum Guide defines a Sprint as a fixed-length event of one month or less, but the available repository does not record the duration used by this team. The diagram therefore shows no fabricated cadence.

## OEMS backlog examples

These examples are derived from the current application and the inspected requirements material. They illustrate backlog ordering and do not claim to reproduce the team's Jira backlog.

1. Establish the application structure, schema, and role-based registration and login.
2. Enable examiners to create exams and maintain MCQ questions.
3. Enable students to discover, start, resume, and submit timed attempts.
4. Calculate scores, percentages, pass/fail outcomes, and display results.
5. Strengthen verification and operational readiness, including test coverage, security review, accessibility, and backup/restore evidence.

## Scrum events and OEMS outputs

| Event / artifact | OEMS use | Evidence expected |
|---|---|---|
| Product Backlog | Order user-facing flows, quality work, and documentation. | Jira backlog export or board capture. |
| Sprint Planning | Select a goal and feasible work based on dependencies and capacity. | Sprint goal and selected Jira issues. |
| Sprint | Build and integrate one usable increment. | Committed source and demonstrable application behavior. |
| Daily Scrum | Inspect progress toward the Sprint Goal and adapt the plan. | Team event; no meeting record is present in the repository. |
| Sprint Review | Inspect the increment with stakeholders and update priorities. | Review notes or acceptance evidence, if available. |
| Sprint Retrospective | Agree on one or more process improvements. | Action items, if available. |
| Definition of Done | Shared minimum quality threshold for an increment. | Reviewed code, relevant checks, documentation, and a working integrated flow. |

## Limitations

This deliverable documents a recommended Scrum model, not proof that the team followed every event. Before submission as a retrospective account, confirm actual role assignments, Sprint duration, event frequency, and the Jira workflow with the team or project board.

## Reference

Schwaber, Ken, and Jeff Sutherland. *The Scrum Guide*. November 2020. https://scrumguides.org/scrum-guide.html. The guide is used for standard Scrum terminology; OEMS-specific examples are based on this repository.
