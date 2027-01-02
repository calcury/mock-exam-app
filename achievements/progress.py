"""Live progress calculation for all achievements (including streak resets)."""

from datetime import datetime, timedelta, timezone

from .checker import _first_attempts, _passed_by_course, eligible_questions, user_timezone


def _entry(current, target, unlocked=False, label=None):
    target = max(int(target), 1)
    cur = target if unlocked else max(0, min(int(current), target))
    pct = 100 if unlocked else min(99, int((cur * 100) // target)) if cur > 0 else 0
    if not unlocked and cur >= target:
        pct = 100
    out = {"current": cur, "target": target, "pct": pct}
    if label:
        out["label"] = label
    return out


def _day_streak(db, username):
    zone = user_timezone(db, username)
    rows = db.execute(
        "SELECT submitted_at_utc FROM submission_events WHERE username=?",
        (username,),
    ).fetchall()
    if not rows:
        return 0
    dates = {datetime.fromisoformat(r[0]).astimezone(zone).date() for r in rows}
    today = datetime.now(timezone.utc).astimezone(zone).date()
    # Streak stays alive if active today or yesterday; otherwise resets to 0!
    if today in dates:
        cursor = today
    elif (today - timedelta(days=1)) in dates:
        cursor = today - timedelta(days=1)
    else:
        return 0
    streak = 0
    while cursor in dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def _ice_cold_streak(db, username):
    """Current consecutive first-submission passes; resets to 0 on any wrong first attempt."""
    rows = db.execute(
        """SELECT passed FROM submission_events
           WHERE username=? AND first_submission=1
           ORDER BY event_id ASC""",
        (username,),
    ).fetchall()
    streak = 0
    for (passed,) in rows:
        if passed:
            streak += 1
        else:
            streak = 0
    return streak


def compute_progress(db, username, courses, active_course=None, unlocked_codes=None):
    unlocked_set = set(unlocked_codes or ())
    passed = _passed_by_course(db, username, courses)
    global_passed = sum(len(ids) for ids in passed.values())
    courses_with_pass = sum(1 for ids in passed.values() if ids)
    difficulties = {
        course["questionsById"][qid]["difficulty"]
        for course in courses
        for qid in passed[course["id"]]
    }

    day_streak = _day_streak(db, username)
    ice_streak = _ice_cold_streak(db, username)

    progress = {
        "first_steps": _entry(global_passed, 1, ("first_steps", "global") in unlocked_set),
        "getting_started": _entry(global_passed, 10, ("getting_started", "global") in unlocked_set),
        "dedicated_learner": _entry(global_passed, 50, ("dedicated_learner", "global") in unlocked_set),
        "century": _entry(global_passed, 100, ("century", "global") in unlocked_set),
        "conqueror": _entry(global_passed, 200, ("conqueror", "global") in unlocked_set),
        "three_day_promise": _entry(
            day_streak, 3, ("three_day_promise", "global") in unlocked_set,
            label=f"连续 {day_streak}/3 天" if ("three_day_promise", "global") not in unlocked_set else None,
        ),
        "explorer": _entry(courses_with_pass, 3, ("explorer", "global") in unlocked_set),
        "all_rounder": _entry(len(difficulties), 4, ("all_rounder", "global") in unlocked_set),
        "ice_cold": _entry(ice_streak, 10, ("ice_cold", "global") in unlocked_set),
        "lucky_discovery": _entry(
            1 if "Boss" in difficulties else 0, 1, ("lucky_discovery", "global") in unlocked_set
        ),
    }

    if active_course is not None:
        cid = active_course["id"]
        qs = eligible_questions(active_course)
        ids = passed.get(cid, set())
        total_q = len(qs)

        # Best single-topic completion
        topics = {}
        for qid, q in qs.items():
            if q.get("topic") and not q.get("_topic_inferred"):
                topics.setdefault(q["topic"], set()).add(qid)
        best_cur, best_tot = 0, 1
        for tids in topics.values():
            done = len(tids & ids)
            if done / len(tids) > best_cur / best_tot or (done / len(tids) == best_cur / best_tot and len(tids) > best_tot):
                best_cur, best_tot = done, len(tids)

        # Failed-then-fixed (no_more_gaps)
        failed_ever = {
            r[0]
            for r in db.execute(
                """SELECT DISTINCT question_id FROM submission_events
                   WHERE username=? AND course_id=? AND passed=0""",
                (username, cid),
            ).fetchall()
            if r[0] in qs
        }
        fixed_count = len(failed_ever & ids)

        # First attempts passed (perfect_course)
        first = _first_attempts(db, username, cid)
        first_passed = sum(1 for (cid_q, qid), (ok, is_first) in first.items() if cid_q == cid and qid in qs and ok and is_first)

        progress.update({
            "course_welcome": _entry(len(ids), 1, ("course_welcome", cid) in unlocked_set),
            "course_explorer": _entry(len(ids), 20, ("course_explorer", cid) in unlocked_set),
            "topic_master": _entry(best_cur, best_tot, ("topic_master", cid) in unlocked_set),
            "course_graduate": _entry(len(ids), total_q, ("course_graduate", cid) in unlocked_set),
            "challenge_accepted": _entry(
                1 if any(qs[qid]["difficulty"] == "Hard" for qid in ids) else 0,
                1,
                ("challenge_accepted", cid) in unlocked_set,
            ),
            "boss_slayer": _entry(
                1 if any(qs[qid]["difficulty"] == "Boss" for qid in ids) else 0,
                1,
                ("boss_slayer", cid) in unlocked_set,
            ),
            "no_more_gaps": _entry(
                fixed_count, len(failed_ever) if failed_ever else 1,
                ("no_more_gaps", cid) in unlocked_set,
                label="暂无错题" if not failed_ever and ("no_more_gaps", cid) not in unlocked_set else None,
            ),
            "perfect_course": _entry(first_passed, total_q, ("perfect_course", cid) in unlocked_set),
        })

    return progress
