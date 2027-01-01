"""Boundary checks for every achievement, using only isolated in-memory data."""

from datetime import datetime, timedelta, timezone
import sqlite3
import unittest

from achievements.backfill import backfill
from achievements.checker import check_after_submission, static_eligibility
from achievements.definitions import BY_CODE


def course(cid, questions):
    return {"id": cid, "questions": questions,
            "questionsById": {q["id"]: q for q in questions}}


def question(qid, difficulty="Foundation", topic="T"):
    return {"id": qid, "difficulty": difficulty, "topic": topic}


def database():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE users(username TEXT PRIMARY KEY);
        CREATE TABLE user_progress(course_id TEXT, username TEXT, question_id TEXT,
            status TEXT, PRIMARY KEY(course_id,username,question_id));
        CREATE TABLE user_achievements(username TEXT, achievement_code TEXT,
            scope_key TEXT, unlocked_at TEXT,
            PRIMARY KEY(username,achievement_code,scope_key));
        CREATE TABLE submission_events(event_id INTEGER PRIMARY KEY, username TEXT,
            course_id TEXT, question_id TEXT, passed INTEGER, submitted_at_utc TEXT,
            first_submission INTEGER, legacy_failed INTEGER DEFAULT 0);
    """)
    db.execute("INSERT INTO users VALUES ('alice')")
    return db


def pass_question(db, cid, qid, username="alice"):
    db.execute("""INSERT INTO user_progress VALUES (?,?,?,'pass')
        ON CONFLICT(course_id,username,question_id) DO UPDATE SET status='pass'""",
        (cid, username, qid))


def submit(db, courses, cid, qid, passed, when, username="alice", first=None):
    course_ = next(c for c in courses if c["id"] == cid)
    q = course_["questionsById"][qid]
    if passed:
        pass_question(db, cid, qid, username)
    if first is None:
        first = int(db.execute("""SELECT COUNT(*) FROM submission_events
            WHERE username=? AND course_id=? AND question_id=?""",
            (username, cid, qid)).fetchone()[0] == 0)
    event = db.execute("""INSERT INTO submission_events
        (username,course_id,question_id,passed,submitted_at_utc,first_submission)
        VALUES (?,?,?,?,?,?)""",
        (username, cid, qid, int(passed), when.isoformat(), first))
    prior_ultra = bool(db.execute("""SELECT 1 FROM user_achievements
        WHERE username=? AND achievement_code='lucky_discovery'""",
        (username,)).fetchone())
    return check_after_submission(db, username, courses, course_, q, event.lastrowid,
                                  passed, when, prior_ultra)


def awards(db, code, username="alice"):
    return [row[0] for row in db.execute("""SELECT scope_key FROM user_achievements
        WHERE username=? AND achievement_code=?""", (username, code))]


class AchievementMatrixTests(unittest.TestCase):
    def test_static_conditions_negative_positive_scope_and_idempotence(self):
        main = course("main", [question(f"q{n}",
            {1: "Foundation", 2: "Exam-style", 3: "Hard", 4: "Boss"}.get(n, "Foundation"))
            for n in range(1, 201)])
        small = course("small", [question("a"), question("b")])
        three = [course(cid, [question(cid)]) for cid in ("one", "two", "three")]
        cases = []
        for code, threshold in (("first_steps", 1), ("getting_started", 10),
                                ("dedicated_learner", 50), ("century", 100),
                                ("conqueror", 200)):
            cases.append((code, [main], [("main", f"q{n}") for n in range(1, threshold)],
                          ("main", f"q{threshold}"), "global"))
        cases += [
            ("explorer", three, [("one", "one"), ("two", "two")], ("three", "three"), "global"),
            ("all_rounder", [main], [("main", f"q{n}") for n in range(1, 4)], ("main", "q4"), "global"),
            ("course_welcome", [main], [], ("main", "q1"), "main"),
            ("course_explorer", [main], [("main", f"q{n}") for n in range(1, 20)], ("main", "q20"), "main"),
            ("topic_master", [small], [("small", "a")], ("small", "b"), "small"),
            ("course_graduate", [small], [("small", "a")], ("small", "b"), "small"),
            ("challenge_accepted", [main], [("main", "q1")], ("main", "q3"), "main"),
            ("boss_slayer", [main], [("main", "q1")], ("main", "q4"), "main"),
            ("lucky_discovery", [main], [("main", "q1")], ("main", "q4"), "global"),
        ]
        self.assertEqual({row[0] for row in cases}, set(BY_CODE) - {
            "three_day_promise", "no_more_gaps", "perfect_course", "night_owl",
            "early_bird", "comeback_kid", "ice_cold", "welcome_back"})
        for code, courses, before, final, scope in cases:
            with self.subTest(code=code):
                db = database()
                for cid, qid in before:
                    pass_question(db, cid, qid)
                global_codes, course_codes, _ = static_eligibility(db, "alice", courses)
                eligible = global_codes if scope == "global" else course_codes[scope]
                self.assertNotIn(code, eligible)
                pass_question(db, *final)
                global_codes, course_codes, _ = static_eligibility(db, "alice", courses)
                eligible = global_codes if scope == "global" else course_codes[scope]
                self.assertIn(code, eligible)
                backfill(db, courses)
                backfill(db, courses)
                self.assertEqual(awards(db, code), [scope])
                db.close()

    def test_event_conditions_negative_positive_and_no_duplicate(self):
        base = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
        cases = []

        def daily(db, courses):
            for day in range(2):
                submit(db, courses, "c", "q1", False, base + timedelta(days=day))
            self.assertEqual(awards(db, "three_day_promise"), [])
            submit(db, courses, "c", "q1", False, base + timedelta(days=2))

        cases.append(("three_day_promise", [question("q1")], daily))

        def night(db, courses):
            submit(db, courses, "c", "q1", False, base.replace(hour=1))
            self.assertEqual(awards(db, "night_owl"), [])
            submit(db, courses, "c", "q1", True, base.replace(hour=1, minute=1))

        cases.append(("night_owl", [question("q1")], night))

        def early(db, courses):
            submit(db, courses, "c", "q1", False, base.replace(hour=5))
            self.assertEqual(awards(db, "early_bird"), [])
            submit(db, courses, "c", "q1", True, base.replace(hour=7))

        cases.append(("early_bird", [question("q1")], early))

        def comeback(db, courses):
            for minute in range(3):
                submit(db, courses, "c", "q1", False, base + timedelta(minutes=minute))
                self.assertEqual(awards(db, "comeback_kid"), [])
            submit(db, courses, "c", "q1", True, base + timedelta(minutes=3))

        cases.append(("comeback_kid", [question("q1")], comeback))

        def ice(db, courses):
            for n in range(9):
                submit(db, courses, "c", f"q{n}", True, base + timedelta(minutes=n))
            submit(db, courses, "c", "q8", True, base + timedelta(minutes=9))
            self.assertEqual(awards(db, "ice_cold"), [])
            submit(db, courses, "c", "q9", True, base + timedelta(minutes=10))

        cases.append(("ice_cold", [question(f"q{n}") for n in range(10)], ice))

        def returner(db, courses):
            submit(db, courses, "c", "q1", False, base)
            submit(db, courses, "c", "q1", True, base + timedelta(days=31))

        cases.append(("welcome_back", [question("q1")], returner))

        def gaps(db, courses):
            submit(db, courses, "c", "q1", False, base)
            submit(db, courses, "c", "q2", False, base + timedelta(minutes=1))
            submit(db, courses, "c", "q1", True, base + timedelta(minutes=2))
            self.assertEqual(awards(db, "no_more_gaps"), [])
            submit(db, courses, "c", "q2", True, base + timedelta(minutes=3))

        cases.append(("no_more_gaps", [question("q1"), question("q2")], gaps))

        def perfect(db, courses):
            submit(db, courses, "c", "q1", True, base)
            self.assertEqual(awards(db, "perfect_course"), [])
            submit(db, courses, "c", "q2", True, base + timedelta(minutes=1))

        cases.append(("perfect_course", [question("q1"), question("q2")], perfect))

        self.assertEqual({row[0] for row in cases}, {
            "three_day_promise", "no_more_gaps", "perfect_course", "night_owl",
            "early_bird", "comeback_kid", "ice_cold", "welcome_back"})

        for code, questions, scenario in cases:
            with self.subTest(code=code):
                db = database()
                courses = [course("c", questions)]
                scenario(db, courses)
                scope = "c" if BY_CODE[code][5] == "course" else "global"
                self.assertEqual(awards(db, code), [scope])
                submit(db, courses, "c", questions[-1]["id"], True, base + timedelta(days=40))
                self.assertEqual(awards(db, code), [scope])
                db.close()

    def test_welcome_back_requires_thirty_full_inactive_days(self):
        db = database()
        courses = [course("c", [question("q1")])]
        start = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
        submit(db, courses, "c", "q1", False, start)
        submit(db, courses, "c", "q1", True, start + timedelta(days=30))
        self.assertEqual(awards(db, "welcome_back"), [])
        db.close()

    def test_perfect_course_rejects_corrected_first_failure(self):
        db = database()
        courses = [course("c", [question("q1"), question("q2")])]
        start = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
        submit(db, courses, "c", "q1", False, start)
        submit(db, courses, "c", "q1", True, start + timedelta(minutes=1))
        submit(db, courses, "c", "q2", True, start + timedelta(minutes=2))
        self.assertEqual(awards(db, "perfect_course"), [])
        db.close()

    def test_comeback_rejects_only_two_failures(self):
        db = database()
        courses = [course("c", [question("q1")])]
        start = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
        submit(db, courses, "c", "q1", False, start)
        submit(db, courses, "c", "q1", False, start + timedelta(minutes=1))
        submit(db, courses, "c", "q1", True, start + timedelta(minutes=2))
        self.assertEqual(awards(db, "comeback_kid"), [])
        db.close()

    def test_configured_timezone_controls_hidden_time_awards(self):
        db = database()
        db.execute("ALTER TABLE users ADD COLUMN timezone TEXT")
        db.execute("UPDATE users SET timezone='Asia/Shanghai' WHERE username='alice'")
        courses = [course("c", [question("q1")])]
        # 16:30 UTC is 00:30 the following local day.
        submit(db, courses, "c", "q1", True,
               datetime(2026, 1, 1, 16, 30, tzinfo=timezone.utc))
        self.assertEqual(awards(db, "night_owl"), ["global"])
        self.assertEqual(awards(db, "early_bird"), [])
        db.close()
