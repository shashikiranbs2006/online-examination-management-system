# Online Examination Management System

A web application to conduct online exams, automatically evaluate objective (MCQ) questions and generate results.

## Purpose
Software Engineering CCA team project (Process model, project plan, design and ethics, plus a working MVP).

## Team
- Siddhi Batra: Requirements & Analysis
- Dheeksha: Design & Database
- Shashikiran B S: Development & Testing (Team Leader)
- Divya Gautham: Project Management & Documentation

## Tools
Jira (project tracking), GitHub (version control), draw.io (diagrams), Python Flask + SQLite (MVP)

## Folder structure
/requirements, /planning, /diagrams, /report, /presentation, /src

## Setup
1. Install Python 3.10+
2. `pip install flask`
3. `python src/app.py`
4. Open http://127.0.0.1:5000


## Requirements and project documentation

- `requirements/requirements_specification.md` — problem statement, objectives, scope, FRs, NFRs, assumptions and acceptance overview.
- `requirements/stakeholder_register.md` — stakeholder list, interests and engagement.
- `requirements/user_stories.md` — user stories with acceptance criteria.
- `diagrams/use_case_diagram.drawio` — editable use case diagram (open with diagrams.net / draw.io).
- `diagrams/use_case_diagram.svg` — diagram preview.
- `report/ethical_issues_and_mitigation.md` — ethical issues, impacts and mitigation table.
- `planning/jira_task_breakdown.md` — Jira task summaries, descriptions and evidence paths.

**Requirements accuracy:** Documentation is based on `src/app.py`, `src/schema.sql` and the supplied templates. NFR targets and future mitigation recommendations are identified as proposals rather than completed features.

## Run the application

From the repository root:

```bash
pip install -r src/requirements.txt
python src/app.py
```

Then open `http://127.0.0.1:5000`.
