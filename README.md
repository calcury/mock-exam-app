# COMP1048 Mock Exam App

A self-hosted mock exam & auto-grading practice app for **HTML**, **Flask**, and **SQL (SQLite)** — built with a **plain unhighlighted code editor** to match closed-book exam conditions.

## Practice bank

The 80 English questions use the five existing sections. Each item has a lecture reference, a topic, suggested marks and a sample solution. Open **Coverage → Questions by topic and lecture** and select a question code to practise it. See [the coverage map](COVERAGE.md) for the course topics and linked practice sets.

| Section | Questions | Practice |
| --- | ---: | --- |
| HTML | 15 | Reconstruct a figure, write a form, predict CSS and explain browser behaviour |
| Flask | 14 | Trace Python, implement routes, render Jinja and read or write SQLite |
| SQL CREATE | 12 | Derive a schema, declare keys and constraints, retire related tables |
| SQL SELECT | 28 | Work out query output, repair a query and write reports against multiple datasets |
| UPDATE/DELETE | 11 | Insert, update, delete and control transactions |

The editor preserves plain text, indentation and undo/redo. Use Ctrl+Enter to submit. SQL output questions take one row per line with a vertical bar between cells. Short answers receive keyword feedback. Compare your reasoning with the sample answer, especially if you used different terminology. Suggested marks describe the exercise size. The number of checks is separate from exam marks.

The leaderboard still awards 1, 2, 3 or 4 points for Easy, Medium, Hard and Ultra. The new question IDs start with `dbi2-`. Old database rows and the previous browser storage key remain untouched. The new bank starts with fresh progress. Sign in with the same username to retrieve new attempts.

## Run and test

Use Python 3.10+ with Flask 2.0+ and SQLite. Use a trusted local environment. The Flask grader executes submitted Python in a subprocess with the privileges of the running user. A temporary working directory and a timeout do not provide a security sandbox. Do not expose this grader to untrusted users without an isolated execution service.

```bash
python3 -m unittest -v
python3 server.py
# http://127.0.0.1:5050
```

Question definitions are in `bank/`. Edit prompts and sample answers together with their fixtures or rubrics. Keep published IDs stable. The tests exercise the question API, reference solutions, typical mistakes, equivalent answers and progress separation using a temporary database.

## Server Deployment (`deploy-mock-exam-app`)
Matches the `clawbot-agent` PM2 + GitHub auto-pull workflow:
```bash
deploy-mock-exam-app
```
Calls `/home/calcury/app/comp1048-mock-exam/scripts/update-and-restart.sh`, pulls `origin/main`, restarts `comp1048-mock-exam` via PM2 (`HOST=0.0.0.0`, `PORT=23333`), and preserves `exam_data.db`.
