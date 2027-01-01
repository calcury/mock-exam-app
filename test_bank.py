"""Run with python3 -m unittest -v. No existing student database is used."""
from collections import Counter
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from graders import grade_answer
from questions import QUESTIONS
from courses import ALL_QUESTIONS, LEGACY_QUESTIONS

BANK = {q["code"]: q for q in QUESTIONS}


class BankTests(unittest.TestCase):
    def test_catalogue(self):
        self.assertEqual(len(BANK), len(QUESTIONS))
        self.assertEqual(len({q["id"] for q in QUESTIONS}), len(QUESTIONS))
        self.assertEqual(Counter(q["category"] for q in QUESTIONS),
                         {"html":15, "flask":14, "sql-create":12, "sql-select":28, "sql-dml":11})
        for q in QUESTIONS:
            with self.subTest(code=q["code"]):
                self.assertTrue(q["id"].startswith("dbi2-"))
                for key in ("topic", "marks", "solution", "prompt", "source"):
                    self.assertTrue(q[key])
                self.assertFalse(grade_answer(q, " ")["passed"])
                self.assertFalse(grade_answer(q, "unrelated answer")["passed"])

    def test_mistakes(self):
        # Mutate one feature at a time. Incorrect answers still execute in most cases.
        mistakes = [
            ("H4", 'alt="Visit the archive"', 'alt=""'),
            ("H5", "<li>Friday<ol>", "<li>Friday</li><ol>"),
            ("H7", 'name="reader"', 'name="who"'),
            ("H10", 'rowspan="2"', 'colspan="2"'),
            ("H11", ".urgent", "#urgent"),
            ("F4", "'vessel'", "'boat'"),
            ("F5", "n > 6", "n >= 6"),
            ("F9", "{{ name }}", "{{ name|safe }}"),
            ("F11", "AND room=?", "OR room=?"),
            ("F13", "with db:", "if db:"),
            ("C3", "CHECK(allowance>0)", "CHECK(allowance>=0)"),
            ("C4", "PRAGMA foreign_keys=ON;", ""),
            ("C5", "ON DELETE RESTRICT", "ON DELETE CASCADE"),
            ("C8", "IF EXISTS", ""),
            ("C10", "BETWEEN 0 AND 100", "BETWEEN 0 AND 99"),
            ("C11", ", UNIQUE(raceID,place)", ""),
            ("S3", "4 | 3 | 2", "4 | 4 | 2"),
            ("S10", "p.pid, p.first, p.last", "p.first, p.last"),
            ("S10", "ROUND(AVG(a.mark),2)", "AVG(a.mark)"),
            ("S11", "LEFT JOIN", "JOIN"),
            ("S14", "HAVING COUNT(*)>=2 AND", "HAVING"),
            ("S17", "ORDER BY p.pid,m.code", ""),
            ("S22", "COUNT(vote)=COUNT(*) AND", ""),
            ("S23", "AVG(score)>=70", "AVG(score)>70"),
            ("S24", "c.name DESC", "c.name ASC"),
            ("S25", "SUM(x.cost)", "MAX(x.cost)"),
            ("D4", "code='B' AND", ""),
            ("D6", "mark<40", "mark<=40"),
            ("D8", "DELETE FROM Attempt WHERE code='A';", ""),
            ("D9", "COMMIT;", ""),
            ("D10", "balance+10", "balance+1"),
            ("D11", "VALUES (20", "VALUES (2"),
        ]
        for code, before, after in mistakes:
            with self.subTest(code=code, mistake=after):
                q = BANK[code]
                self.assertIn(before, q["solution"])
                result = grade_answer(q, q["solution"].replace(before, after))
                self.assertFalse(result["passed"], result)

    def test_equivalent_solutions(self):
        for code, answer in [
            ("H7", BANK["H7"]["solution"].replace("</label>", "</label><br/>")),
            ("C4", BANK["C4"]["solution"].replace("hallID INTEGER PRIMARY KEY, code CHAR(3) NOT NULL UNIQUE",
                                                   "code CHAR(3) NOT NULL UNIQUE, hallID INTEGER PRIMARY KEY")),
            ("S2", "select city from Player where city is not null group by city order by city;"),
            ("S6", BANK["S6"]["solution"].replace(".0","")),
            ("D7", "DELETE FROM Dish WHERE did NOT IN (SELECT did FROM Orders);"),
        ]:
            with self.subTest(code=code):
                result = grade_answer(BANK[code], answer)
                self.assertTrue(result["passed"], result)

    def test_additional_data_catches_sample_only_solution(self):
        result = grade_answer(BANK["S2"], "SELECT 'Bath' UNION SELECT 'York' ORDER BY 1")
        self.assertFalse(result["passed"])
        self.assertTrue(any(not c["passed"] and "Additional" in c["name"] for c in result["checks"]))

    def test_api_and_progress(self):
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "test.db")
            with patch.dict(os.environ, EXAM_DB_PATH=path):
                import server
            with patch.object(server, "DB_PATH", path):
                server.init_db()
                client = server.app.test_client()
                catalogue = client.get("/api/questions").get_json()["questions"]
                self.assertEqual(len(QUESTIONS), 80)
                self.assertEqual(len(LEGACY_QUESTIONS), 55)
                self.assertEqual(len(catalogue), len(ALL_QUESTIONS))
                self.assertEqual(len(catalogue), 135)
                self.assertEqual(len({q["id"] for q in catalogue}), len(catalogue))
                for q in catalogue:
                    with self.subTest(code=q["code"]):
                        self.assertNotIn("variant",q)
                        if q["kind"]=="rows":
                            self.assertTrue(q["sampleTables"])
                        response = client.post("/api/grade",json={"id":q["id"],"code":q["solution"]})
                        self.assertEqual(response.status_code,200)
                        result = response.get_json()
                        self.assertTrue(result["passed"],result)
                user = {"username":"tester"}
                client.post("/api/login",json=user)
                conn = server.get_db()
                with conn:
                    conn.execute("INSERT INTO user_progress(username,question_id,status,code) VALUES ('tester','h1','pass','old')")
                q = BANK["H1"]
                client.post("/api/grade",json={**user,"id":q["id"],"code":q["solution"]})
                progress = client.post("/api/login",json=user).get_json()["progress"]
                self.assertEqual(progress["status"], {q["id"]:"pass", "h1":"pass"})
                self.assertEqual(progress["drafts"], {q["id"]:q["solution"], "h1":"old"})
                self.assertEqual(client.get("/api/leaderboard").get_json()["leaderboard"][0]["total"],2)
                self.assertEqual(conn.execute("SELECT code FROM user_progress WHERE question_id='h1'").fetchone()[0],"old")
                conn.close()


if __name__ == "__main__":
    unittest.main()
