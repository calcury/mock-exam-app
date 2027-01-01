"""Achievement infrastructure tests; all databases are temporary."""

from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from achievements.backfill import UNPROVABLE, backfill
from achievements.checker import GLOBAL_SCOPE, check_after_submission, static_eligibility
from achievements.definitions import DEFINITIONS
from courses import COURSES
from questions import QUESTIONS


def mini_course(cid, questions):
    return {"id": cid, "questions": questions,
            "questionsById": {q["id"]: q for q in questions}}


class AchievementTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        path = str(Path(self.temp.name) / "exam.db")
        with patch.dict(os.environ, EXAM_DB_PATH=path):
            import server
        self.server = server
        self.path_patch = patch.object(server, "DB_PATH", path)
        self.path_patch.start()
        server.init_db()
        self.client = server.app.test_client()

    def tearDown(self):
        self.path_patch.stop()
        self.temp.cleanup()

    def db(self):
        return self.server.get_db()

    def test_catalog_is_exact_and_scoped(self):
        codes = [row[0] for row in DEFINITIONS]
        self.assertEqual(len(codes), 22)
        self.assertEqual(len(set(codes)), 22)
        self.assertEqual(sum(row[5] == "global" and row[4] != "Secret" for row in DEFINITIONS), 8)
        self.assertEqual(sum(row[5] == "course" for row in DEFINITIONS), 8)
        self.assertEqual(sum(row[4] == "Secret" for row in DEFINITIONS), 6)
        self.assertNotIn("unstoppable", codes)
        self.assertNotIn("iron_will", codes)

    def test_grade_records_every_formal_submission_and_keeps_leaderboard(self):
        q = QUESTIONS[0]
        payload = {"username": "ada", "course": "comp1048", "id": q["id"]}
        fail = self.client.post("/api/grade", json={**payload, "code": "nonsense"})
        self.assertFalse(fail.json["passed"])
        success = self.client.post("/api/grade", json={**payload, "code": q["solution"]})
        self.assertTrue(success.json["passed"])
        self.assertIn("first_steps", {a["code"] for a in success.json["newly_unlocked"]})
        self.assertIn("course_welcome", {a["code"] for a in success.json["newly_unlocked"]})
        repeated = self.client.post("/api/grade", json={**payload, "code": q["solution"]})
        self.assertEqual(repeated.json["newly_unlocked"], [])
        self.client.post("/api/draft", json={**payload, "code": "draft"})
        self.client.post("/api/login", json={"username": "ada"})
        db = self.db()
        events = db.execute("""SELECT passed,first_submission,legacy_failed FROM submission_events
            WHERE username='ada' ORDER BY event_id""").fetchall()
        self.assertEqual([tuple(row) for row in events], [(0, 1, 0), (1, 0, 0), (1, 0, 0)])
        self.assertEqual(db.execute("SELECT COUNT(*) FROM user_achievements WHERE username='ada' AND achievement_code='first_steps'").fetchone()[0], 1)
        self.assertEqual(self.client.get("/api/leaderboard?course=comp1048").json["leaderboard"][0]["points"], 1)
        self.assertEqual(fail.json["newly_unlocked"], [])
        db.close()

    def test_anonymous_grading_records_event_without_award(self):
        q = QUESTIONS[0]
        response = self.client.post("/api/grade", json={"id": q["id"], "code": q["solution"]})
        self.assertTrue(response.json["passed"])
        self.assertEqual(response.json["newly_unlocked"], [])
        db = self.db()
        row = db.execute("SELECT username,passed,first_submission FROM submission_events").fetchone()
        self.assertEqual(tuple(row), (None, 1, None))
        self.assertEqual(db.execute("SELECT COUNT(*) FROM user_achievements").fetchone()[0], 0)
        db.close()

    def test_public_definitions_hide_locked_secret_details(self):
        response = self.client.get("/api/achievements/definitions?course=comp1048")
        self.assertEqual(response.status_code, 200)
        definitions = response.json["definitions"]
        self.assertEqual(len(definitions), 22)
        placeholders = [item for item in definitions if item.get("hidden")]
        self.assertEqual(placeholders, [{"hidden": True, "icon": "?"}] * 6)
        self.assertNotIn("night_owl", str(definitions))
        self.assertEqual(self.client.get("/api/achievements/definitions?course=missing").status_code, 404)

    def test_personal_achievements_are_bound_to_login_session(self):
        self.assertEqual(self.client.get("/api/achievements").status_code, 401)
        self.client.post("/api/login", json={"username": "alice"})
        q = QUESTIONS[0]
        self.client.post("/api/grade", json={"username": "alice", "id": q["id"], "code": q["solution"]})
        self.assertEqual(self.client.get("/api/achievements?username=bob").status_code, 403)
        result = self.client.get("/api/achievements?course=comp1048")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json["username"], "alice")
        self.assertIn("first_steps", {item["code"] for item in result.json["unlocked"]})
        self.assertNotIn("ice_cold", {item["code"] for item in result.json["unlocked"]})
        self.client.post("/api/login", json={"username": "bob"})
        self.assertEqual(self.client.get("/api/achievements").json["unlocked"], [])

    def test_hidden_unlock_is_returned_only_after_award(self):
        self.client.post("/api/login", json={"username": "secret"})
        q = next(item for item in QUESTIONS if item["difficulty"] == "Boss")
        result = self.client.post("/api/grade", json={"username": "secret", "id": q["id"], "code": q["solution"]})
        self.assertTrue(result.json["passed"])
        lucky = next(item for item in result.json["newly_unlocked"] if item["code"] == "lucky_discovery")
        self.assertEqual(lucky["icon"], "🎲")
        self.assertEqual(lucky["name_zh"], "意外惊喜")
        self.assertEqual(lucky["scope"], "global")
        self.assertEqual(self.client.post("/api/grade", json={"username": "secret", "id": q["id"], "code": q["solution"]}).json["newly_unlocked"], [])

    def test_legacy_first_submission_remains_unknown(self):
        db = self.db()
        db.execute("INSERT INTO users(username) VALUES ('old')")
        q = QUESTIONS[0]
        db.execute("""INSERT INTO user_progress(course_id,username,question_id,status)
            VALUES ('comp1048','old',?,'fail')""", (q["id"],))
        db.commit()
        db.close()
        self.client.post("/api/grade", json={"username": "old", "id": q["id"], "code": q["solution"]})
        db = self.db()
        row = db.execute("SELECT first_submission,legacy_failed FROM submission_events WHERE username='old'").fetchone()
        self.assertEqual(tuple(row), (None, 1))
        self.assertEqual(db.execute("SELECT COUNT(*) FROM user_achievements WHERE username='old' AND achievement_code='no_more_gaps'").fetchone()[0], 1)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM user_achievements WHERE username='old' AND achievement_code='perfect_course'").fetchone()[0], 0)
        db.close()

    def test_backfill_is_repeatable_and_skips_unverifiable_history(self):
        db = self.db()
        db.execute("INSERT INTO users(username) VALUES ('historical')")
        boss = next(q for q in QUESTIONS if q["difficulty"] == "Boss")
        db.execute("""INSERT INTO user_progress(course_id,username,question_id,status)
            VALUES ('comp1048','historical',?,'pass')""", (boss["id"],))
        db.commit()
        progress_before = [tuple(row) for row in db.execute(
            "SELECT course_id,question_id,status,code,result_json,updated_at FROM user_progress WHERE username='historical'")]
        first = backfill(db, COURSES)
        second = backfill(db, COURSES)
        db.commit()
        self.assertEqual(first["first_steps"]["awards_created"], 1)
        self.assertEqual(first["lucky_discovery"]["awards_created"], 1)
        self.assertEqual(first["boss_slayer"]["awards_created"], 1)
        self.assertEqual(second["first_steps"]["awards_created"], 0)
        self.assertEqual(set(UNPROVABLE), {code for code, result in first.items()
                                           if result["future_event_tracking_required"]})
        self.assertEqual(db.execute("SELECT COUNT(*) FROM submission_events WHERE username='historical'").fetchone()[0], 0)
        self.assertEqual([tuple(row) for row in db.execute(
            "SELECT course_id,question_id,status,code,result_json,updated_at FROM user_progress WHERE username='historical'")],
            progress_before)
        db.close()
        login = self.client.post("/api/login", json={"username": "historical"})
        self.assertEqual(login.json["progress"]["status"][boss["id"]], "pass")
        self.assertNotIn("newly_unlocked", login.json)
        self.assertIn("first_steps", {row["code"] for row in self.client.get("/api/achievements").json["unlocked"]})

    def test_backfill_does_not_guess_first_submission_success(self):
        db = self.db()
        db.execute("INSERT INTO users(username) VALUES ('legacy-complete')")
        q = {"id": "legacy-q", "difficulty": "Foundation", "topic": "T"}
        course = mini_course("legacy-course", [q])
        db.execute("""INSERT INTO user_progress(course_id,username,question_id,status)
            VALUES ('legacy-course','legacy-complete','legacy-q','pass')""")
        report = backfill(db, [course])
        self.assertEqual(report["course_graduate"]["awards_created"], 1)
        self.assertEqual(db.execute("""SELECT COUNT(*) FROM user_achievements
            WHERE username='legacy-complete' AND achievement_code='perfect_course'""").fetchone()[0], 0)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM submission_events WHERE username='legacy-complete'").fetchone()[0], 0)
        db.close()

    def test_global_accumulates_while_course_awards_are_separate(self):
        courses = [mini_course(f"course-{n}", [{"id": f"q-{n}", "difficulty": "Foundation", "topic": "T"}])
                   for n in range(3)]
        db = self.db()
        db.execute("INSERT INTO users(username) VALUES ('multi')")
        for course in courses:
            db.execute("""INSERT INTO user_progress(course_id,username,question_id,status)
                VALUES (?, 'multi', ?, 'pass')""", (course["id"], course["questions"][0]["id"]))
        globals_, scoped, _ = static_eligibility(db, "multi", courses)
        self.assertIn("explorer", globals_)
        self.assertTrue(all("course_welcome" in scoped[c["id"]] for c in courses))
        backfill(db, courses)
        self.assertEqual(db.execute("""SELECT COUNT(*) FROM user_achievements
            WHERE username='multi' AND achievement_code='course_welcome'""").fetchone()[0], 3)
        self.assertEqual(db.execute("""SELECT COUNT(*) FROM user_achievements
            WHERE username='multi' AND achievement_code='explorer' AND scope_key=?""",
            (GLOBAL_SCOPE,)).fetchone()[0], 1)
        db.close()

    def test_three_days_use_formal_submission_dates(self):
        db = self.db()
        db.execute("INSERT INTO users(username) VALUES ('daily')")
        course = mini_course("small", [{"id": "q1", "difficulty": "Foundation", "topic": "T"}])
        start = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
        for n in range(3):
            when = start + timedelta(days=n)
            event = db.execute("""INSERT INTO submission_events
                (username,course_id,question_id,passed,submitted_at_utc,first_submission)
                VALUES ('daily','small','q1',0,?,?)""", (when.isoformat(), 1 if n == 0 else 0))
            check_after_submission(db, "daily", [course], course, course["questions"][0],
                                   event.lastrowid, False, when, False)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM user_achievements WHERE achievement_code='three_day_promise'").fetchone()[0], 1)
        db.close()

    def test_ultra_first_is_global_boss_slayer_is_per_course(self):
        db = self.db()
        db.execute("INSERT INTO users(username) VALUES ('boss')")
        courses = [mini_course(cid, [{"id": cid + '-boss', "difficulty": "Boss", "topic": "T"}])
                   for cid in ("a", "b")]
        for n, course in enumerate(courses):
            q = course["questions"][0]
            db.execute("INSERT INTO user_progress(course_id,username,question_id,status) VALUES (?,'boss',?,'pass')", (course["id"], q["id"]))
            when = datetime(2026, 1, n + 1, 12, tzinfo=timezone.utc)
            event = db.execute("""INSERT INTO submission_events
                (username,course_id,question_id,passed,submitted_at_utc,first_submission)
                VALUES ('boss',?,?,1,?,1)""", (course["id"], q["id"], when.isoformat()))
            check_after_submission(db, "boss", courses, course, q, event.lastrowid, True, when, bool(n))
        self.assertEqual(db.execute("SELECT COUNT(*) FROM user_achievements WHERE achievement_code='lucky_discovery'").fetchone()[0], 1)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM user_achievements WHERE achievement_code='boss_slayer'").fetchone()[0], 2)
        db.close()

    def test_first_submission_sequence_and_perfect_course(self):
        db = self.db()
        db.execute("INSERT INTO users(username) VALUES ('perfect')")
        questions = [{"id": f"q{n}", "difficulty": "Foundation", "topic": "T"} for n in range(10)]
        course = mini_course("perfect-course", questions)
        for n, q in enumerate(questions):
            db.execute("INSERT INTO user_progress(course_id,username,question_id,status) VALUES (?,?,?,'pass')",
                       (course["id"], "perfect", q["id"]))
            when = datetime(2026, 1, 1, 12, n, tzinfo=timezone.utc)
            event = db.execute("""INSERT INTO submission_events
                (username,course_id,question_id,passed,submitted_at_utc,first_submission)
                VALUES ('perfect',?,?,1,?,1)""", (course["id"], q["id"], when.isoformat()))
            check_after_submission(db, "perfect", [course], course, q, event.lastrowid, True, when, False)
        codes = {r[0] for r in db.execute("SELECT achievement_code FROM user_achievements WHERE username='perfect'")}
        self.assertIn("ice_cold", codes)
        self.assertIn("perfect_course", codes)
        self.assertIn("course_graduate", codes)
        db.close()

    def test_comeback_and_return_require_real_events(self):
        db = self.db()
        db.execute("INSERT INTO users(username) VALUES ('returner')")
        q = {"id": "q", "difficulty": "Foundation", "topic": "T"}
        course = mini_course("return-course", [q])
        first_day = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
        for n in range(3):
            when = first_day + timedelta(minutes=n)
            event = db.execute("""INSERT INTO submission_events
                (username,course_id,question_id,passed,submitted_at_utc,first_submission)
                VALUES ('returner','return-course','q',0,?,?)""",
                (when.isoformat(), 1 if n == 0 else 0))
            check_after_submission(db, "returner", [course], course, q,
                                   event.lastrowid, False, when, False)
        db.execute("INSERT INTO user_progress(course_id,username,question_id,status) VALUES ('return-course','returner','q','pass')")
        when = first_day + timedelta(days=31)
        event = db.execute("""INSERT INTO submission_events
            (username,course_id,question_id,passed,submitted_at_utc,first_submission)
            VALUES ('returner','return-course','q',1,?,0)""", (when.isoformat(),))
        check_after_submission(db, "returner", [course], course, q,
                               event.lastrowid, True, when, False)
        codes = {r[0] for r in db.execute("SELECT achievement_code FROM user_achievements WHERE username='returner'")}
        self.assertIn("comeback_kid", codes)
        self.assertIn("welcome_back", codes)
        self.assertIn("no_more_gaps", codes)
        self.assertNotIn("perfect_course", codes)
        db.close()

    def test_source_inferred_legacy_topic_is_not_masterable(self):
        db = self.db()
        db.execute("INSERT INTO users(username) VALUES ('legacy-topic')")
        q = {"id": "old-q", "difficulty": "Foundation", "topic": "source text", "_topic_inferred": True}
        course = mini_course("old", [q])
        db.execute("INSERT INTO user_progress(course_id,username,question_id,status) VALUES ('old','legacy-topic','old-q','pass')")
        _, scoped, _ = static_eligibility(db, "legacy-topic", [course])
        self.assertNotIn("topic_master", scoped["old"])
        db.close()

    def test_grade_transaction_rolls_back_when_checker_fails(self):
        q = QUESTIONS[0]
        with patch.object(self.server, "check_after_submission", side_effect=RuntimeError("checker failure")):
            with patch.dict(self.server.app.config, TESTING=True):
                with self.assertRaises(RuntimeError):
                    self.client.post("/api/grade", json={"username": "rollback", "id": q["id"], "code": q["solution"]})
        db = self.db()
        self.assertEqual(db.execute("SELECT COUNT(*) FROM user_progress WHERE username='rollback'").fetchone()[0], 0)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM submission_events WHERE username='rollback'").fetchone()[0], 0)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM user_achievements WHERE username='rollback'").fetchone()[0], 0)
        db.close()


if __name__ == "__main__":
    unittest.main()
