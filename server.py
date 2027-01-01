"""
Modular Mock Exam App — Multi-Course Flask Server
Courses are completely isolated by `course_id` (questions, grading, progress,
and leaderboard). Existing COMP 1048 data is automatically migrated.
"""

import json
import os
import re
import sqlite3
from flask import Flask, jsonify, request, send_from_directory

from courses import COURSES, DEFAULT_COURSE_ID, get_course

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
DB_PATH = os.environ.get("EXAM_DB_PATH", os.path.join(BASE_DIR, "exam_data.db"))

app = Flask(__name__, static_folder=STATIC_DIR, static_url_path="")
USERNAME_RE = re.compile(r"^[\w\u4e00-\u9fff.-]{1,32}$")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    conn = get_db()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        conn.execute("BEGIN IMMEDIATE")
        # Adopt progress from single-course installations.
        tbl = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='user_progress'"
        ).fetchone()
        if tbl is None:
            conn.execute(
                """
                CREATE TABLE user_progress (
                    course_id TEXT NOT NULL DEFAULT 'comp1048',
                    username TEXT NOT NULL,
                    question_id TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT '',
                    code TEXT NOT NULL DEFAULT '',
                    result_json TEXT,
                    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                    PRIMARY KEY (course_id, username, question_id),
                    FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE
                )
                """
            )
        else:
            cols = [r["name"] for r in conn.execute("PRAGMA table_info(user_progress)").fetchall()]
            if "course_id" not in cols:
                # Safe non-destructive migration preserving all existing progress as comp1048
                conn.execute(
                    """
                    CREATE TABLE user_progress_new (
                        course_id TEXT NOT NULL DEFAULT 'comp1048',
                        username TEXT NOT NULL,
                        question_id TEXT NOT NULL,
                        status TEXT NOT NULL DEFAULT '',
                        code TEXT NOT NULL DEFAULT '',
                        result_json TEXT,
                        updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                        PRIMARY KEY (course_id, username, question_id),
                        FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE
                    )
                    """
                )
                conn.execute(
                    """
                    INSERT INTO user_progress_new (course_id, username, question_id, status, code, result_json, updated_at)
                    SELECT 'comp1048', username, question_id, status, code, result_json, updated_at
                    FROM user_progress
                    """
                )
                conn.execute("DROP TABLE user_progress")
                conn.execute("ALTER TABLE user_progress_new RENAME TO user_progress")
        conn.commit()
    finally:
        conn.close()


init_db()


def _clean_username(raw):
    name = (raw or "").strip()
    if not name or not USERNAME_RE.match(name):
        return None
    return name


def _load_user_state(conn, course, username):
    rows = conn.execute(
        """
        SELECT question_id, status, code, result_json
        FROM user_progress
        WHERE course_id = ? AND username = ?
        """,
        (course["id"], username),
    ).fetchall()
    drafts = {}
    status = {}
    results = {}
    for r in rows:
        qid = r["question_id"]
        if qid not in course["questionsById"]:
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


def _serialize_course(c):
    return {
        "id": c["id"],
        "code": c["code"],
        "shortName": c["shortName"],
        "title": c["title"],
        "examHeader": c["examHeader"],
        "subtitle": c["subtitle"],
        "coverageTitle": c["coverageTitle"],
        "questionCount": len(c["questions"]),
    }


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
    default_c = get_course(DEFAULT_COURSE_ID)
    return jsonify({
        "ok": True,
        "courses": len(COURSES),
        "questions": len(default_c["questions"]),
    })


@app.route("/api/courses")
def get_courses():
    return jsonify({
        "courses": [_serialize_course(c) for c in COURSES],
        "defaultCourse": DEFAULT_COURSE_ID,
    })


@app.route("/api/questions")
def get_questions():
    course = get_course(request.args.get("course"))
    if not course:
        return jsonify({"error": "Unknown course"}), 404
    return jsonify({
        "course": _serialize_course(course),
        "questions": [_serialize_question(q) for q in course["questions"]],
        "htmlCoverage": course["coverage"],
    })


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = _clean_username(data.get("username"))
    course = get_course(data.get("course"))
    if not username:
        return jsonify({
            "error": "账号需为 1–32 个字符（支持中英文、数字、_ . -）。"
        }), 400
    if not course:
        return jsonify({"error": "Unknown course"}), 404

    conn = get_db()
    try:
        existing = conn.execute(
            "SELECT username FROM users WHERE LOWER(username) = LOWER(?)",
            (username,),
        ).fetchone()
        created = existing is None
        canonical = username if created else existing["username"]
        if created:
            conn.execute("INSERT INTO users (username) VALUES (?)", (canonical,))
            conn.commit()
        user_state = _load_user_state(conn, course, canonical)
        return jsonify({
            "username": canonical,
            "course": course["id"],
            "created": created,
            "progress": user_state,
        })
    finally:
        conn.close()


@app.route("/api/user/delete", methods=["POST"])
def delete_user():
    data = request.get_json(silent=True) or {}
    username = _clean_username(data.get("username"))
    confirm = (data.get("confirmUsername") or "").strip()
    if not username:
        return jsonify({"error": "Invalid username."}), 400
    if not confirm or confirm.lower() != username.lower():
        return jsonify({"error": "确认用户名不匹配，请输入完整用户名（不区分大小写）。"}), 400

    conn = get_db()
    try:
        row = conn.execute(
            "SELECT username FROM users WHERE LOWER(username) = LOWER(?)",
            (username,),
        ).fetchone()
        if not row:
            return jsonify({"error": f"用户 '{username}' 不存在。"}), 404
        canonical = row["username"]
        conn.execute("DELETE FROM user_progress WHERE LOWER(username) = LOWER(?)", (canonical,))
        conn.execute("DELETE FROM users WHERE LOWER(username) = LOWER(?)", (canonical,))
        conn.commit()
        return jsonify({"ok": True, "deleted": canonical})
    finally:
        conn.close()


@app.route("/api/draft", methods=["POST"])
def save_draft():
    data = request.get_json(silent=True) or {}
    username = _clean_username(data.get("username"))
    course = get_course(data.get("course"))
    qid = data.get("id", "")
    code = data.get("code", "")
    if not username or not course or qid not in course["questionsById"]:
        return jsonify({"ok": False}), 400

    conn = get_db()
    try:
        exists = conn.execute(
            "SELECT username FROM users WHERE LOWER(username) = LOWER(?)",
            (username,),
        ).fetchone()
        if not exists:
            return jsonify({"ok": False, "error": "User does not exist"}), 404
        canonical = exists["username"]
        conn.execute(
            """
            INSERT INTO user_progress (course_id, username, question_id, code, updated_at)
            VALUES (?, ?, ?, ?, datetime('now'))
            ON CONFLICT(course_id, username, question_id) DO UPDATE SET
                code = excluded.code,
                updated_at = datetime('now')
            """,
            (course["id"], canonical, qid, code),
        )
        conn.commit()
        return jsonify({"ok": True})
    finally:
        conn.close()


@app.route("/api/grade", methods=["POST"])
def grade():
    data = request.get_json(silent=True) or {}
    course = get_course(data.get("course"))
    if not course:
        return jsonify({"error": "Unknown course"}), 404

    qid = data.get("id", "")
    code = data.get("code", "")
    username = _clean_username(data.get("username"))
    q = course["questionsById"].get(qid)
    if not q:
        return jsonify({"error": f"Unknown question id: {qid}"}), 404

    result = course["grader"](q, code)

    if username:
        new_status = "pass" if result["passed"] else "fail"
        conn = get_db()
        try:
            conn.execute("INSERT OR IGNORE INTO users (username) VALUES (?)", (username,))
            conn.execute(
                """
                INSERT INTO user_progress (course_id, username, question_id, status, code, result_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
                ON CONFLICT(course_id, username, question_id) DO UPDATE SET
                    status = CASE WHEN user_progress.status = 'pass' THEN 'pass' ELSE excluded.status END,
                    code = excluded.code,
                    result_json = excluded.result_json,
                    updated_at = datetime('now')
                """,
                (course["id"], username, qid, new_status, code, json.dumps(result)),
            )
            conn.commit()
        finally:
            conn.close()

    return jsonify(result)


@app.route("/api/manual-grade", methods=["POST"])
def manual_grade():
    data = request.get_json(silent=True) or {}
    course = get_course(data.get("course"))
    if not course:
        return jsonify({"error": "Unknown course"}), 404

    qid = data.get("id", "")
    new_status = data.get("status", "")
    code = data.get("code", "")
    username = _clean_username(data.get("username"))
    q = course["questionsById"].get(qid)
    if not q:
        return jsonify({"error": f"Unknown question id: {qid}"}), 404
    if q.get("kind") != "short":
        return jsonify({"error": "Manual grading is only available for short-answer questions."}), 400
    if new_status not in ("pass", "fail"):
        return jsonify({"error": "Status must be 'pass' or 'fail'."}), 400

    passed = new_status == "pass"
    result = {
        "passed": passed,
        "score": 1 if passed else 0,
        "total": 1,
        "manual": True,
        "checks": [
            {
                "name": "Manual grading: Marked as Correct" if passed else "Manual grading: Marked as Incorrect",
                "passed": passed,
                "detail": "Manually graded by user.",
            }
        ],
    }

    if username:
        conn = get_db()
        try:
            conn.execute("INSERT OR IGNORE INTO users (username) VALUES (?)", (username,))
            conn.execute(
                """
                INSERT INTO user_progress (course_id, username, question_id, status, code, result_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
                ON CONFLICT(course_id, username, question_id) DO UPDATE SET
                    status = excluded.status,
                    code = excluded.code,
                    result_json = excluded.result_json,
                    updated_at = datetime('now')
                """,
                (course["id"], username, qid, new_status, code, json.dumps(result)),
            )
            conn.commit()
        finally:
            conn.close()

    return jsonify(result)


@app.route("/api/leaderboard")
def leaderboard():
    course = get_course(request.args.get("course"))
    if not course:
        return jsonify({"error": "Unknown course"}), 404

    conn = get_db()
    try:
        users = conn.execute("SELECT username FROM users").fetchall()
        passed_rows = conn.execute(
            """
            SELECT username, question_id
            FROM user_progress
            WHERE course_id = ? AND status = 'pass'
            """,
            (course["id"],),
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
    diff_points = {"eazy": 1, "medium": 2, "hard": 3, "ultra": 4}
    qmap = course["questionsById"]

    for row in passed_rows:
        uname = row["username"]
        q = qmap.get(row["question_id"])
        if uname not in counts or not q:
            continue
        key = diff_map.get(q["difficulty"])
        if key:
            counts[uname][key] += 1
            counts[uname]["total"] += 1
            counts[uname]["points"] += diff_points[key]

    board = [{"username": uname, **stats} for uname, stats in counts.items()]
    board.sort(
        key=lambda x: (-x["points"], -x["total"], -x["ultra"], -x["hard"], -x["medium"], -x["eazy"], x["username"].lower())
    )
    for idx, entry in enumerate(board, start=1):
        entry["rank"] = idx

    totals_by_diff = {"eazy": 0, "medium": 0, "hard": 0, "ultra": 0, "total": len(course["questions"]), "points": 0}
    for q in course["questions"]:
        k = diff_map.get(q["difficulty"])
        if k:
            totals_by_diff[k] += 1
            totals_by_diff["points"] += diff_points[k]

    return jsonify({
        "course": course["id"],
        "leaderboard": board,
        "totals": totals_by_diff,
    })


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5050"))
    print(f"Mock Exam App running at http://{host}:{port} ({len(COURSES)} course(s))")
    app.run(host=host, port=port, debug=False)
