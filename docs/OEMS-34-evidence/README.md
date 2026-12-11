# OEMS-34 | Evidence capture folder

This folder is prepared for **genuine captures** from the project Jira board and GitHub repository. It currently contains no screenshots. Capture them from the real signed-in pages after verifying the page and visible data. Do not create mockups, synthesize browser chrome, or edit a screenshot in a way that changes its evidence.

## Capture checklist

| ID | Capture | Required visible context | Suggested filename | Status |
|---|---|---|---|---|
| E-01 | Jira OEMS board/backlog | Project name/key and relevant OEMS issues; avoid unrelated personal data. | `E-01-jira-board.png` | Outstanding |
| E-02 | Jira Timeline view | Issue names, dates/relative schedule, dependencies if configured, and project context. If no timeline dates exist, capture the actual view and document the missing dates. | `E-02-jira-timeline.png` | Outstanding |
| E-03 | Jira issue completion | Each assigned issue (OEMS-12, 13, 14, 32, 34, 35, 36) visibly Done after committed deliverable is linked. Capture only after the team actually updates Jira. | `E-03-jira-deliverables-done.png` | Outstanding |
| E-04 | GitHub repository | Repository name and the `docs/` folder with deliverables visible. | `E-04-github-docs.png` | Outstanding |
| E-05 | GitHub commit list | Commit hashes/messages that add the reviewed deliverables; include repository context. | `E-05-github-commits.png` | Outstanding |
| E-06 | GitHub commit detail | A representative commit's changed files and message, or separate captures if the deliverables land in multiple commits. | `E-06-github-commit-detail.png` | Outstanding |

## Capture and handling notes

1. Use the actual Jira/GitHub pages and capture the full relevant view at readable zoom.
2. Save the original PNG/JPEG directly in this folder. Keep timestamps and filenames stable.
3. Do not expose access tokens, private emails, unrelated tabs, real student data, or credentials. Crop only surrounding irrelevant UI; retain enough page context to establish provenance.
4. Record the capture date, page URL, and capture owner in `evidence-log.md` after capturing. Do not infer dates or issue states.
5. Link each image from the corresponding Jira issue and report section after review.

The Jira project board was inspected read-only on 10 December 2026. It showed OEMS Sprint 1 running 6–20 December 2026 and 24 work items. Visible issues OEMS-19, OEMS-15/16/17/18, and OEMS-20 showed Done; OEMS-11/26/27/29/31/33 showed In Progress; OEMS-25, OEMS-32/34/35/36/37 showed To Do. Individual issue dates were not verified. No screenshots were saved as evidence during this inspection. Capture E-01/E-02 from the live project and include the sprint range and any configured issue dates. Capture E-03 only after the project team has actually updated the issues. Repository and commit captures should be taken after the documentation commit is pushed.
