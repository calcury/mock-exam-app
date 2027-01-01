"""Evaluate the fixed achievement catalog using existing progress and submissions."""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .definitions import BY_CODE

GLOBAL_SCOPE = "global"


def user_timezone(db, username):
    """Use an existing user timezone column if one is added elsewhere; otherwise UTC."""
    columns = {row[1] for row in db.execute("PRAGMA table_info(users)")}
    if "timezone" not in columns:
        return ZoneInfo("UTC")
    row = db.execute("SELECT timezone FROM users WHERE username=?", (username,)).fetchone()
    try:
        return ZoneInfo(row[0]) if row and row[0] else ZoneInfo("UTC")
    except (ZoneInfoNotFoundError, ValueError, TypeError, KeyError):
        return ZoneInfo("UTC")


def eligible_questions(course):
    """The registry contains the questions currently offered for submission."""
    return course["questionsById"]


def earned_badges(db, username):
    return {(row[0], row[1]) for row in db.execute(
        "SELECT achievement_code,scope_key FROM user_achievements WHERE username=?", (username,))}


def _award(db, username, code, course_id, when):
    scope = course_id if BY_CODE[code][5] == "course" else GLOBAL_SCOPE
    result = db.execute("""INSERT OR IGNORE INTO user_achievements
        (username,achievement_code,scope_key,unlocked_at) VALUES (?,?,?,?)""",
        (username, code, scope, when.isoformat()))
    return result.rowcount == 1


def _passed_by_course(db, username, courses):
    rows = db.execute("""SELECT course_id,question_id FROM user_progress
        WHERE username=? AND status='pass'""", (username,)).fetchall()
    stored = {(row[0], row[1]) for row in rows}
    return {course["id"]: {qid for qid in eligible_questions(course)
                           if (course["id"], qid) in stored} for course in courses}


def static_eligibility(db, username, courses):
    """Conditions that can be proved from durable pass rows, including history."""
    passed = _passed_by_course(db, username, courses)
    global_codes = []
    count = sum(len(ids) for ids in passed.values())
    for code, threshold in (("first_steps", 1), ("getting_started", 10),
                            ("dedicated_learner", 50), ("century", 100),
                            ("conqueror", 200)):
        if count >= threshold:
            global_codes.append(code)
    if sum(bool(ids) for ids in passed.values()) >= 3:
        global_codes.append("explorer")
    difficulties = {course["questionsById"][qid]["difficulty"]
                    for course in courses for qid in passed[course["id"]]}
    if {"Foundation", "Exam-style", "Hard", "Boss"} <= difficulties:
        global_codes.append("all_rounder")
    if "Boss" in difficulties:
        global_codes.append("lucky_discovery")

    course_codes = {}
    for course in courses:
        cid = course["id"]
        qs = eligible_questions(course)
        ids = passed[cid]
        codes = []
        if ids:
            codes.append("course_welcome")
        if len(ids) >= 20:
            codes.append("course_explorer")
        topics = {}
        for qid, q in qs.items():
            if q.get("topic") and not q.get("_topic_inferred"):
                topics.setdefault(q["topic"], set()).add(qid)
        if any(topic_ids <= ids for topic_ids in topics.values()):
            codes.append("topic_master")
        if qs and set(qs) <= ids:
            codes.append("course_graduate")
        if any(qs[qid]["difficulty"] == "Hard" for qid in ids):
            codes.append("challenge_accepted")
        if any(qs[qid]["difficulty"] == "Boss" for qid in ids):
            codes.append("boss_slayer")
        course_codes[cid] = codes
    return global_codes, course_codes, passed


def _first_attempts(db, username, course_id=None):
    query = """SELECT course_id,question_id,passed,first_submission
        FROM submission_events WHERE username=?"""
    params = [username]
    if course_id is not None:
        query += " AND course_id=?"
        params.append(course_id)
    query += " ORDER BY event_id"
    first = {}
    for row in db.execute(query, params):
        first.setdefault((row[0], row[1]), (row[2], row[3]))
    return first


def _event_eligibility(db, username, course, question, event_id, passed, when, prior_ultra):
    cid, qid = course["id"], question["id"]
    zone = user_timezone(db, username)
    local = when.astimezone(zone)
    codes = []
    dates = {datetime.fromisoformat(row[0]).astimezone(zone).date() for row in db.execute(
        "SELECT submitted_at_utc FROM submission_events WHERE username=?", (username,))}
    if all(local.date() - timedelta(days=offset) in dates for offset in range(3)):
        codes.append(("three_day_promise", None))

    if not passed:
        return codes
    if local.hour < 5:
        codes.append(("night_owl", None))
    if 5 <= local.hour < 7 or (local.hour == 7 and local.minute == 0):
        codes.append(("early_bird", None))
    prior_times = [datetime.fromisoformat(row[0]).astimezone(zone).date() for row in db.execute(
        "SELECT submitted_at_utc FROM submission_events WHERE username=? AND event_id<?",
        (username, event_id))]
    if prior_times and (local.date() - max(prior_times)).days >= 31:
        codes.append(("welcome_back", None))
    failed_count = db.execute("""SELECT COUNT(*) FROM submission_events
        WHERE username=? AND course_id=? AND question_id=? AND passed=0 AND event_id<?""",
        (username, cid, qid, event_id)).fetchone()[0]
    if failed_count >= 3:
        codes.append(("comeback_kid", None))
    if question["difficulty"] == "Boss" and not prior_ultra:
        codes.append(("lucky_discovery", None))

    first = _first_attempts(db, username)
    # Only each question\'s first observed submission participates. A legacy
    # progress row makes its first_submission unknown and breaks the sequence.
    sequence = [first[key] for key in first]
    streak = 0
    for outcome, first_submission in sequence:
        streak = streak + 1 if outcome == 1 and first_submission == 1 else 0
    if streak >= 10:
        codes.append(("ice_cold", None))
    return codes


def check_after_submission(db, username, courses, course, question, event_id,
                           passed, when, prior_ultra):
    """Persist and return newly unlocked codes. Caller owns the transaction."""
    globals_, scoped, passed_by_course = static_eligibility(db, username, courses)
    candidates = [(code, None) for code in globals_]
    candidates += [(code, course["id"]) for code in scoped[course["id"]]]
    candidates += _event_eligibility(db, username, course, question, event_id,
                                     passed, when, prior_ultra)
    if passed:
        cid = course["id"]
        failed = {row[0] for row in db.execute("""SELECT DISTINCT question_id
            FROM submission_events WHERE username=? AND course_id=? AND passed=0""",
            (username, cid))}
        failed.update(row[0] for row in db.execute("""SELECT question_id FROM submission_events
            WHERE username=? AND course_id=? AND legacy_failed=1""", (username, cid)))
        failed.update(row[0] for row in db.execute("""SELECT question_id FROM user_progress
            WHERE username=? AND course_id=? AND status='fail'""", (username, cid)))
        failed &= set(eligible_questions(course))
        if failed and failed <= passed_by_course[cid]:
            candidates.append(("no_more_gaps", cid))
        qs = eligible_questions(course)
        if qs and set(qs) <= passed_by_course[cid]:
            first = _first_attempts(db, username, cid)
            if all(first.get((cid, qid)) == (1, 1) for qid in qs):
                candidates.append(("perfect_course", cid))

    new = []
    for code, course_id in candidates:
        if _award(db, username, code, course_id, when):
            new.append((code, course_id or GLOBAL_SCOPE))
    return new
