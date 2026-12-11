# OEMS-14 | Gantt chart - relative Timeline view

![Relative OEMS project timeline](OEMS-14-relative-gantt.svg)

## Schedule basis

The Jira board was inspected on **10 December 2026** and showed **OEMS Sprint 1: 6–20 December 2026**. The chart uses **relative weeks (W1-W6)** to show dependency order across the broader project; they are not mapped to that two-week Sprint because issue-level start/due dates were not verified. The bars are not task-level calendar commitments, evidence of historical duration, or a statement that work is complete. Confirm individual issue dates and team capacity before treating the sequence as a baseline.

The sequence reflects dependencies visible in the application and the requested project work: requirements/design precede implementation; authentication and examiner workflows precede student exam flow; evaluation depends on stored answers and questions; integrated verification and final documentation follow a usable increment.

## Relative work windows

| Workstream | W1 | W2 | W3 | W4 | W5 | W6 | Basis |
|---|:---:|:---:|:---:|:---:|:---:|:---:|---|
| Requirements, stakeholders, scope | ■ |  |  |  |  |  | Upstream product definition. |
| Process model, WBS, risk planning | ■ | ■ |  |  |  |  | Project planning artifacts. |
| Flask foundation and SQLite schema |  | ■ | ■ |  |  |  | Database and request foundation. |
| Authentication and role access |  | ■ | ■ |  |  |  | Required before protected flows. |
| Examiner exam/question management |  |  | ■ | ■ |  |  | Depends on schema and examiner access. |
| Student timed exam flow |  |  |  | ■ | ■ |  | Depends on published questions. |
| Evaluation and result reporting |  |  |  |  | ■ |  | Depends on answers and answer key. |
| Integrated quality checks and fixes |  |  |  | ■ | ■ | ■ | Continuous, with broader end-to-end pass. |
| Evidence capture and final documentation |  |  |  |  | ■ | ■ | Requires actual board/repository evidence. |

## Timeline view fields to confirm in Jira

The observed sprint dates are 6–20 December 2026. In Jira Timeline, still confirm issue keys and parent-child links, assignees, dependencies, individual start/due dates, and current status with the project team. Do not infer these from the W1-W6 bars. Save a genuine Timeline screenshot under `docs/OEMS-34-evidence/` after the board is confirmed.
