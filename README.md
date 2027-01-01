# COMP1048 Mock Exam App

A self-hosted mock exam & auto-grading practice app for **HTML**, **Flask**, and **SQL (SQLite)** — built with a **plain unhighlighted code editor** to match closed-book exam conditions.

## Features
- **55 Auto-Graded Questions** (sorted `Eazy → Medium → Hard → Ultra` per section):
  - **HTML**: 10 questions (full W09 Lecture 13 coverage + live sandboxed preview)
  - **Flask**: 10 questions (subprocess `test_client()` grading, SQLite & SQL injection checks)
  - **SQL CREATE**: 7 questions (schema, constraints, PK/FK, CASCADE/RESTRICT/SET NULL, self-referencing)
  - **SQL SELECT**: 20 questions (joins, zero preservation, NULL traps, `CASE WHEN`, `EXISTS`, nested aggregation, relational division, self-joins)
  - **SQL UPDATE/DELETE**: 8 questions (conditional, arithmetic, subqueries, multi-statement DML)
- **Plain Code Editor**: no syntax highlighting, line numbers, `Tab` / smart `Backspace` (`2` spaces HTML, `4` spaces Flask/SQL), auto-indent on `Enter`, `Ctrl+Z` / `Ctrl+Y` undo/redo, `Ctrl+Enter` to run & grade.
- **Passwordless Accounts & Cloud Sync**: enter any username to auto-register or log in; drafts, pass states, and judge reports persist in SQLite (`exam_data.db`) + `localStorage`.
- **Public Leaderboard**: ranked by points (`Eazy=1 · Medium=2 · Hard=3 · Ultra=4`).
- **Coverage Dashboard**: per-section mastery percentages & difficulty breakdown + HTML syntax checklist.

## Run Locally
```bash
python server.py
# http://127.0.0.1:5050
```

## Server Deployment (`deploy-mock-exam-app`)
Matches the `clawbot-agent` PM2 + GitHub auto-pull workflow:
```bash
deploy-mock-exam-app
```
Calls `/home/calcury/app/comp1048-mock-exam/scripts/update-and-restart.sh`, pulls `origin/main`, restarts `comp1048-mock-exam` via PM2 (`HOST=0.0.0.0`, `PORT=23333`), and preserves `exam_data.db`.
