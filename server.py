"""
COMP1048 Mock Exam App — Flask Server with Accounts, Cloud Sync & Public Leaderboard
Serves the plain-editor mock exam UI and real execution grader API.
"""

import json
import os
import re
import sqlite3
from flask import Flask, jsonify, request, send_from_directory

from graders import grade_answer
from questions import QUESTIONS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
DB_PATH = os.environ.get("EXAM_DB_PATH", os.path.join(BASE_DIR, "exam_data.db"))

app = Flask(__name__, static_folder=STATIC_DIR, static_url_path="")

QUESTIONS_BY_ID = {q["id"]: q for q in QUESTIONS}
USERNAME_RE = re.compile(r"^[\w\u4e00-\u9fff.-]{1,32}$")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    conn = get_db()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS user_progress (
                username TEXT NOT NULL,
                question_id TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT '',
                code TEXT NOT NULL DEFAULT '',
                result_json TEXT,
                updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                PRIMARY KEY (username, question_id),
                FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


init_db()


def _clean_username(raw):
    name = (raw or "").strip()
    if not name or not USERNAME_RE.match(name):
        return None
    return name


def _load_user_state(conn, username):
    rows = conn.execute(
        "SELECT question_id, status, code, result_json FROM user_progress WHERE username = ?",
        (username,),
    ).fetchall()
    drafts = {}
    status = {}
    results = {}
    for r in rows:
        qid = r["question_id"]
        if qid not in QUESTIONS_BY_ID:
            continue
        if r["code"] is not None:
            drafts[qid] = r["code"]
        if r["status"] in ("pass", "fail"):
            status[qid] = r["status"]
        if r["result_json"]:
            try:
                results[qid] = json.loads(r["result_json"])
            except Exception:
                pass
    return {"drafts": drafts, "status": status, "results": results}


def _extract_sample_tables(seed_sql):
    if not seed_sql:
        return []
    conn = sqlite3.connect(":memory:")
    tables = []
    try:
        conn.executescript(seed_sql)
        names = [
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid"
            ).fetchall()
        ]
        for name in names:
            cur = conn.execute(f'SELECT * FROM "{name}" LIMIT 15')
            cols = [d[0] for d in cur.description]
            rows = [list(r) for r in cur.fetchall()]
            tables.append({"name": name, "headers": cols, "rows": rows})
    finally:
        conn.close()
    return tables


def _serialize_question(q):
    given = [q.get("schema", "")]
    given.extend(f"templates/{name}\n{body}" for name, body in q.get("templates", {}).items())
    return {
        "id": q["id"],
        "code": q["code"],
        "category": q["category"],
        "difficulty": q["difficulty"],
        "filename": q["filename"],
        "title": q["title"],
        "source": q["source"],
        "prompt": q["prompt"],
        "schema": "\n\n".join(filter(None, given)),
        "kind": q["kind"],
        "marks": q["marks"],
        "topic": q["topic"],
        "section": q.get("section"),
        "figure": q.get("figure", ""),
        "tab": q.get("tab", ""),
        "note": q.get("note", ""),
        "sampleTables": _extract_sample_tables(q.get("seedSql")),
        "solution": q.get("solution", ""),
    }


@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")


@app.route("/api/health")
def health():
    return jsonify({"ok": True, "questions": len(QUESTIONS)})


@app.route("/api/questions")
def get_questions():
    return jsonify({
        "questions": [_serialize_question(q) for q in QUESTIONS],
    })


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = _clean_username(data.get("username"))
    if not username:
        return jsonify({
            "error": "账号需为 1–32 个字符（支持中英文、数字、_ . -）。"
        }), 400

    conn = get_db()
    try:
        existing = conn.execute("SELECT username FROM users WHERE username = ?", (username,)).fetchone()
        created = existing is None
        if created:
            conn.execute("INSERT INTO users (username) VALUES (?)", (username,))
            conn.commit()
        user_state = _load_user_state(conn, username)
        return jsonify({
            "username": username,
            "created": created,
            "progress": user_state,
        })
    finally:
        conn.close()


@app.route("/api/draft", methods=["POST"])
def save_draft():
    data = request.get_json(silent=True) or {}
    username = _clean_username(data.get("username"))
    qid = data.get("id", "")
    code = data.get("code", "")
    if not username or qid not in QUESTIONS_BY_ID:
        return jsonify({"ok": False}), 400

    conn = get_db()
    try:
        conn.execute("INSERT OR IGNORE INTO users (username) VALUES (?)", (username,))
        conn.execute(
            """
            INSERT INTO user_progress (username, question_id, code, updated_at)
            VALUES (?, ?, ?, datetime('now'))
            ON CONFLICT(username, question_id) DO UPDATE SET
                code = excluded.code,
                updated_at = datetime('now')
            """,
            (username, qid, code),
        )
        conn.commit()
        return jsonify({"ok": True})
    finally:
        conn.close()


@app.route("/api/grade", methods=["POST"])
def grade():
    data = request.get_json(silent=True) or {}
    qid = data.get("id", "")
    code = data.get("code", "")
    username = _clean_username(data.get("username"))
    q = QUESTIONS_BY_ID.get(qid)
    if not q:
        return jsonify({"error": f"Unknown question id: {qid}"}), 404

    result = grade_answer(q, code)

    if username:
        new_status = "pass" if result["passed"] else "fail"
        conn = get_db()
        try:
            conn.execute("INSERT OR IGNORE INTO users (username) VALUES (?)", (username,))
            conn.execute(
                """
                INSERT INTO user_progress (username, question_id, status, code, result_json, updated_at)
                VALUES (?, ?, ?, ?, ?, datetime('now'))
                ON CONFLICT(username, question_id) DO UPDATE SET
                    status = CASE WHEN user_progress.status = 'pass' THEN 'pass' ELSE excluded.status END,
                    code = excluded.code,
                    result_json = excluded.result_json,
                    updated_at = datetime('now')
                """,
                (username, qid, new_status, code, json.dumps(result)),
            )
            conn.commit()
        finally:
            conn.close()

    return jsonify(result)


@app.route("/api/leaderboard")
def leaderboard():
    conn = get_db()
    try:
        users = conn.execute("SELECT username, created_at FROM users").fetchall()
        passed_rows = conn.execute(
            "SELECT username, question_id FROM user_progress WHERE status = 'pass'"
        ).fetchall()
    finally:
        conn.close()

    counts = {
        u["username"]: {"eazy": 0, "medium": 0, "hard": 0, "ultra": 0, "total": 0, "points": 0}
        for u in users
    }
    diff_map = {
        "Foundation": "eazy",
        "Exam-style": "medium",
        "Hard": "hard",
        "Boss": "ultra",
    }
    diff_points = {
        "eazy": 1,
        "medium": 2,
        "hard": 3,
        "ultra": 4,
    }
    for row in passed_rows:
        uname = row["username"]
        q = QUESTIONS_BY_ID.get(row["question_id"])
        if uname not in counts or not q:
            continue
        key = diff_map.get(q["difficulty"])
        if key:
            counts[uname][key] += 1
            counts[uname]["total"] += 1
            counts[uname]["points"] += diff_points[key]

    board = [
        {"username": uname, **stats}
        for uname, stats in counts.items()
    ]
    board.sort(
        key=lambda x: (-x["points"], -x["total"], -x["ultra"], -x["hard"], -x["medium"], -x["eazy"], x["username"].lower())
    )
    for idx, entry in enumerate(board, start=1):
        entry["rank"] = idx

    totals_by_diff = {"eazy": 0, "medium": 0, "hard": 0, "ultra": 0, "total": len(QUESTIONS), "points": 0}
    for q in QUESTIONS:
        k = diff_map.get(q["difficulty"])
        if k:
            totals_by_diff[k] += 1
            totals_by_diff["points"] += diff_points[k]

    return jsonify({
        "leaderboard": board,
        "totals": totals_by_diff,
    })


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5050"))
    print(f"COMP1048 Mock Exam App running at http://{host}:{port} ({len(QUESTIONS)} questions)")
    app.run(host=host, port=port, debug=False)
