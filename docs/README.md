# OEMS documentation pack

This folder contains the seven assigned documentation deliverables and supporting review material. The final report PDF and presentation cover the full OEMS project lifecycle represented in Jira: requirements, design, ethics, application implementation, testing and quality, repository integration, project planning, evidence, reporting, slides, and demo rehearsal. The content describes the application on `main` (`src/app.py`, `src/schema.sql`, and `src/templates/`). It distinguishes Jira status from source evidence and does not claim that proposed quality checks have already happened.

## Deliverables

| Jira task | Files |
|---|---|
| OEMS-12 | [Scrum process model](OEMS-12-scrum-process.svg), [justification](OEMS-12-scrum-process.md) |
| OEMS-13 | [WBS and risk register](OEMS-13-wbs-risk-register.md) |
| OEMS-14 | [Relative timeline](OEMS-14-relative-gantt.svg), [schedule notes](OEMS-14-relative-gantt.md) |
| OEMS-32 | [Quality plan](OEMS-32-quality-plan.md) |
| OEMS-34 | [Evidence folder and capture checklist](OEMS-34-evidence/README.md) |
| OEMS-35 | [Final report PDF](OEMS-35-final-report.pdf), [editable report source](OEMS-35-final-report.md) |
| OEMS-36 | [Presentation slides](OEMS-36-presentation.pptx) |

## Accuracy and status

- Jira showed OEMS Sprint 1 running 6–20 December 2026 on the 10 December 2026 review date. Individual issue dates were not confirmed; schedule bars are relative sequencing windows, not task-level commitments or a record of past completion.
- The Jira status summary in the report and slides is a read-only snapshot from 10 December 2026 and may change.
- The current `main` branch has no test suite. Proposed quality checks are not test results.
- `origin/siddhi/oems-code-updates` contains a separate application revision with security changes and tests. It has not been merged into `main`; the documentation describes the `main` code.
- Evidence screenshots are intentionally absent until genuine captures are supplied or captured from the actual Jira and GitHub pages.

## Source basis

The current application source, schema, templates, README, and commit history are the primary evidence. The requirements, use-case, stakeholder, ethical-risk, and Jira-planning materials inspected on `origin/siddhi/requirements-documentation` informed scope and terminology. They remain on that remote branch and were not copied or merged.
