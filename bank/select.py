import sqlite3
from contextlib import closing

from bank import item, short
from bank.data import AUDITION, FESTIVAL, JURY, PANEL, RACES, STALLS, Data, instance


def query(code, level, marks, source, topic, title, data, prompt, sql, *, trace=False,
          ordered=True, aliases=False, section="B", require=(), note=""):
    solution = sql
    schema = data.schema
    if trace:
        with closing(sqlite3.connect(":memory:")) as db:
            db.create_function("power", 2, lambda x, y: float(x ** y))
            db.executescript(data.seed)
            rows = db.execute(sql).fetchall()
        solution = "\n".join(" | ".join("NULL" if x is None else str(x) for x in row) for row in rows)
        schema += "\n\n" + sql
        prompt += "\nWrite one row per line, separating columns with |. Omit headings and quotes. Write NULL for a missing value."
    else:
        prompt = "Write one SQL query. " + prompt
    return item(code, level, marks, source, topic, title, prompt, solution,
                kind="rows" if trace else "sql", schema=schema, seedSql=data.seed,
                variant=data.change, ordered=ordered, aliases=aliases, section=section,
                require=require, note=note)


REGISTER = Data("Signup(tag, person) and Checkin(tag, desk) are independent lists.",
                """CREATE TABLE Signup(tag INTEGER PRIMARY KEY,person TEXT);
CREATE TABLE Checkin(tag INTEGER PRIMARY KEY,desk TEXT);
INSERT INTO Signup VALUES (1,'Ari'),(2,'Lin'),(4,'Mia');
INSERT INTO Checkin VALUES (1,'West'),(3,'East'),(4,'East');""",
                "DELETE FROM Checkin WHERE tag=1; INSERT INTO Checkin VALUES (7,'West');")

SELECT = [
    query("S1", 1, 2, "L08 pp.12–17, 20–21", "SELECT * · AND/OR · sort keys",
          "Players called back", AUDITION,
          "Return all Player columns for players in years 1 or 2 whose city is York or Bath. List the higher year first, then smaller pid first.",
          """SELECT * FROM Player
WHERE (year=1 OR year=2) AND (city='York' OR city='Bath')
ORDER BY year DESC, pid;"""),
    query("S2", 1, 2, "L08 pp.18–21 · L09 p.21", "DISTINCT · IS NOT NULL",
          "Cities on the register", AUDITION,
          "List each known city of a player exactly once, in alphabetical order.",
          "SELECT DISTINCT city FROM Player WHERE city IS NOT NULL ORDER BY city;"),
    query("S3", 1, 2, "L09 pp.21–22, 28 · L18 p.15", "COUNT(*) · COUNT(column) · COUNT(DISTINCT)",
          "How many home cities?", AUDITION,
          "Write down the output of the following query for the printed data.",
          """SELECT COUNT(*), COUNT(city),
       COUNT(DISTINCT city)
FROM Player WHERE year <= 2;""", trace=True,
          note="The first count includes missing cities. The second skips NULL. The third also removes duplicates."),
    query("S4", 1, 3, "L09 pp.7–9, 21–22", "Aliases · IS NULL · IFNULL",
          "Incomplete addresses", AUDITION,
          'For players without a city list pid as "Player ID" and city as "Home", substituting Unknown for a missing city using IFNULL. Use these exact headings. Sort by pid.',
          """SELECT pid AS "Player ID", IFNULL(city,'Unknown') AS Home
FROM Player WHERE city IS NULL ORDER BY pid;""",aliases=True,require=["IFNULL"]),
    query("S5", 1, 3, "L09 pp.24–25, 30–31", "Concatenation · LENGTH · LOWER · UPPER",
          "Badges for the recital", AUDITION,
          "In pid order give the first name, a space and the uppercase surname as one column, its length including the space as a second, and the lowercase surname as a third.",
          """SELECT first || ' ' || UPPER(last), LENGTH(first || ' ' || last), LOWER(last)
FROM Player ORDER BY pid;"""),
    query("S6", 1, 2, "L09 pp.24–25", "Arithmetic · remainder · POWER · LIMIT",
          "Packing portions", STALLS,
          "Write down the output. In this SQLite query the quantities and the divisor are integers.",
          """SELECT sid, did, qty / 3, qty % 3, POWER(qty,2)
FROM Orders ORDER BY qty DESC, sid, did LIMIT 3;""",trace=True,
          note="Integer division gives the number of full trays, % gives the leftover portions and POWER squares the quantity."),
    query("S7", 2, 2, "L09 pp.14–16 · L10 pp.25–27 · 22/23 Q2b", "Trace · NATURAL JOIN · NOT IN",
          "The qualifying list", AUDITION,
          "List the rows produced by the following SQL statement. Use only the data shown.",
          """SELECT first, title, mark
FROM Player NATURAL JOIN Attempt NATURAL JOIN Piece
WHERE pid NOT IN (SELECT pid FROM Attempt WHERE mark < 40)
  AND mark IS NOT NULL
ORDER BY mark, pid, code;""", trace=True,
          note="Eliminate every row for player 2, including the 95. A pending attempt is excluded by the outer condition. NATURAL JOIN uses all shared column names. With no shared names it produces a Cartesian product."),
    query("S8", 2, 2, "L08 p.18 · L09 p.16 · 23/24 Q2b", "Trace · exclusion before projection",
          "Visitors who missed Lake", FESTIVAL,
          "Give the output of the query. A visitor may have several tickets.",
          """SELECT DISTINCT name FROM Visitor NATURAL JOIN Ticket
WHERE vid NOT IN (SELECT vid FROM Ticket WHERE showName='Lake')
ORDER BY name;""",trace=True,
          note="The join first requires a purchase. One Lake ticket disqualifies the visitor even if other tickets are for different shows."),
    query("S9", 2, 2, "L09 pp.26–34 · L10 p.27 · 24/25 B2", "Trace · grouped MAX · reverse order",
          "Largest orders", STALLS,
          "Write down the output under SQLite. Each stall with sales has a unique largest order in these data.",
          """SELECT name, dish, MAX(qty) AS Sold
FROM Orders NATURAL JOIN Stall NATURAL JOIN Dish
GROUP BY sid ORDER BY sid DESC;""",trace=True,
          note="SQLite takes bare columns from a row supplying the single MAX here. Ties would make the choice ambiguous. This shortcut is not portable."),
    query("S10", 2, 4, "L09 pp.26–35 · 22/23 Q2c", "AVG · ROUND · MAX − MIN · grouping by key",
          "Variation in audition marks", AUDITION,
          "For each player with a recorded mark, return first name, surname, mean mark rounded to two decimal places and the difference between highest and lowest marks. Keep namesakes separate. Order by pid.",
          """SELECT p.first, p.last, ROUND(AVG(a.mark),2), MAX(a.mark)-MIN(a.mark)
FROM Player p JOIN Attempt a ON p.pid=a.pid
WHERE a.mark IS NOT NULL GROUP BY p.pid, p.first, p.last ORDER BY p.pid;"""),
    query("S11", 2, 4, "L09 pp.26–28 · L10 pp.18–22 · 24/25 B3", "Three tables · revenue · zero sales",
          "Market takings", STALLS,
          "List every stall name and its total revenue from all dishes. Show zero for a stall with no sales. Order by revenue descending then sid ascending.",
          """SELECT s.name, IFNULL(SUM(o.qty*d.price),0) AS revenue
FROM Stall s LEFT JOIN Orders o ON o.sid=s.sid
LEFT JOIN Dish d ON d.did=o.did
GROUP BY s.sid, s.name ORDER BY revenue DESC, s.sid;"""),
    query("S12", 2, 3, "L09 pp.11–15, 20", "Nested IN · subquery processing",
          "Short pieces", AUDITION,
          "Use nested IN subqueries to list the IDs and surnames of players with a recorded mark of at least 70 on any five-minute piece. Return one row per player in pid order.",
          """SELECT pid, last FROM Player WHERE pid IN (
  SELECT pid FROM Attempt WHERE mark>=70 AND code IN (
    SELECT code FROM Piece WHERE minutes=5
  )
) ORDER BY pid;""",require=["IN","IN"]),
    query("S13", 2, 3, "L09 pp.11–13, 26", "Scalar subquery · strict comparison",
          "Above the overall mean", AUDITION,
          "List pid, code and mark for all attempts strictly above the mean of all recorded marks in the database. Highest mark first, then pid and code ascending.",
          """SELECT pid, code, mark FROM Attempt
WHERE mark > (SELECT AVG(mark) FROM Attempt)
ORDER BY mark DESC, pid, code;"""),
    query("S14", 2, 4, "L09 pp.32–36", "WHERE vs HAVING · group thresholds",
          "Prize pieces", AUDITION,
          "Ignore marks below 40 and pending marks. For each piece with at least two remaining marks and a remaining average of at least 65, list its code, the count and the mean rounded to one decimal place. Order by code.",
          """SELECT code, COUNT(*), ROUND(AVG(mark),1) FROM Attempt
WHERE mark>=40 GROUP BY code HAVING COUNT(*)>=2 AND AVG(mark)>=65
ORDER BY code;"""),
    query("S15", 2, 4, "L09 pp.37–39", "UNION · overall vs group means",
          "One report for the panel", AUDITION,
          'Use UNION to give one row per piece with recorded marks and one additional row for all recorded marks together. Return code (or "Overall") and mean rounded to two places. Sort by the first column.',
          """SELECT code, ROUND(AVG(mark),2) FROM Attempt
WHERE mark IS NOT NULL GROUP BY code
UNION
SELECT 'Overall', ROUND(AVG(mark),2) FROM Attempt
ORDER BY 1;""",require=["UNION"]),
    query("S16", 2, 3, "L10 pp.9–14 · L18 p.15", "CROSS JOIN · Cartesian product",
          "Possible pairings", AUDITION,
          "Using CROSS JOIN, generate all possible pairs of a year-one player and a five-minute piece, even if no attempt has been made. Return pid and code in ascending order of both.",
          """SELECT p.pid, m.code FROM Player p CROSS JOIN Piece m
WHERE p.year=1 AND m.minutes=5 ORDER BY p.pid, m.code;""",require=["CROSS JOIN"]),
    query("S17", 2, 3, "L10 pp.13–18 · L18 pp.15–16", "INNER JOIN · qualified names · aliases",
          "Repair the running order", AUDITION,
          "Correct the query below. List player ID, surname, piece title and mark for recorded attempts on pieces lasting at least 8 minutes. Order by player ID then piece code. Use explicit JOIN ... ON conditions.",
          """SELECT p.pid, p.last, m.title, a.mark FROM Player p
JOIN Attempt a ON p.pid=a.pid JOIN Piece m ON m.code=a.code
WHERE m.minutes>=8 AND a.mark IS NOT NULL ORDER BY p.pid,m.code;""", require=["JOIN","ON","JOIN","ON"],
          note="Qualify shared names and sort by columns, not quoted string constants. For portability, use source expressions in WHERE rather than SELECT aliases."),
    query("S18", 3, 4, "L09 pp.17–19 · L18 p.15", "Correlated EXISTS and NOT EXISTS",
          "Cleared to perform", AUDITION,
          "Use EXISTS and NOT EXISTS. Give the pid of each player who has at least one attempt and whose attempts are all marked at 40 or above. A pending attempt disqualifies the player. Sort by pid.",
          """SELECT p.pid FROM Player p
WHERE EXISTS (SELECT 1 FROM Attempt a WHERE a.pid=p.pid)
AND NOT EXISTS (SELECT 1 FROM Attempt a WHERE a.pid=p.pid
                AND (a.mark IS NULL OR a.mark<40))
ORDER BY p.pid;""",require=["EXISTS","EXISTS","NOT EXISTS"],
          note="IN compares a value with a set. EXISTS asks whether any row matches and can stop at the first match. Actual performance depends on the optimizer and data. An empty set of attempts satisfies NOT EXISTS alone."),
    query("S19", 3, 4, "L10 pp.20–23 · L18 p.15", "RIGHT to LEFT JOIN · ON vs WHERE",
          "Keep every piece", AUDITION,
          "An earlier report used Attempt RIGHT JOIN Piece. Rewrite it using LEFT JOIN. For every piece list code and number of marks at least 70, including zero. Order by code.",
          """SELECT m.code, COUNT(a.pid) FROM Piece m
LEFT JOIN Attempt a ON m.code=a.code AND a.mark>=70
GROUP BY m.code ORDER BY m.code;""",require=["LEFT JOIN"]),
    query("S20", 3, 4, "L10 pp.28–30", "FULL OUTER JOIN · unmatched records",
          "Reconcile two registers", REGISTER,
          "Produce a full outer join report with one row per tag found in either list. Give tag, person and desk in ascending tag order. Leave missing details NULL. A UNION of equivalent queries is allowed.",
          """SELECT IFNULL(s.tag,c.tag) AS tag, s.person, c.desk
FROM Signup s LEFT JOIN Checkin c ON s.tag=c.tag
UNION
SELECT c.tag, s.person, c.desk FROM Checkin c LEFT JOIN Signup s ON c.tag=s.tag
ORDER BY 1;""",note="On SQLite 3.39+ the two projections can also be written as SELECT tag, person, desk FROM Signup FULL OUTER JOIN Checkin USING(tag) ORDER BY tag."),
    query("S21", 3, 4, "L04 · L08 p.18 · 24/25 B1", "Relational algebra · projection · intersection · set semantics",
          "Two different dishes", STALLS,
          "Translate the relational algebra below into SQL. Return the set of stall names in alphabetical order. A stall must appear in both sets of IDs.",
          """SELECT DISTINCT name FROM Stall WHERE sid IN
(SELECT sid FROM Orders WHERE did=1 INTERSECT SELECT sid FROM Orders WHERE did=3)
ORDER BY name;"""),
    query("S22", 3, 4, "L09 pp.28–36 · 22/23 Q3c", "All votes positive · pending votes",
          "Films selected by the jury", instance(JURY,"UPDATE Verdict SET vote=1 WHERE fid=2; UPDATE Verdict SET vote=NULL WHERE fid=1 AND cid=2;"),
          "For the film festival in C9 give the IDs of films assigned at least three critics where every assigned critic has voted yes. Give film IDs only, in ascending order.",
          """SELECT fid FROM Verdict GROUP BY fid
HAVING COUNT(*)>=3 AND COUNT(vote)=COUNT(*) AND MIN(vote)=1 ORDER BY fid;""",section="C"),
    query("S23", 3, 4, "L09 pp.15, 35 · 23/24 Q3c", "Group average · membership",
          "Distinction makers", instance(PANEL,"UPDATE Rating SET score=51 WHERE sid=1 AND tid=1; UPDATE Rating SET score=61 WHERE sid=3 AND tid=2;"),
          "For the studios in C10 list the IDs of makers whose studio has exactly three ratings and a mean score of at least 70. Order by maker ID.",
          """SELECT mid FROM Maker WHERE sid IN
(SELECT sid FROM Rating GROUP BY sid HAVING COUNT(*)=3 AND AVG(score)>=70)
ORDER BY mid;""",section="C"),
    query("S24", 3, 4, "L08 p.21 · L09 p.25 · 24/25 C3", "Top three · tie-break · restricted projection",
          "Cycling championship", instance(RACES,"UPDATE Finish SET place=1 WHERE raceID=6; UPDATE Finish SET rid=4 WHERE raceID=2;"),
          "For the cycling league in C11 give only the names of the three clubs with the most first places. Exclude clubs without a win. Order by number of wins descending and then club name descending.",
          """SELECT c.name FROM Club c JOIN Rider r ON c.clubID=r.clubID
JOIN Finish f ON f.rid=r.rid WHERE f.place=1
GROUP BY c.clubID,c.name ORDER BY COUNT(*) DESC,c.name DESC LIMIT 3;""",section="C"),
    query("S25", 4, 4, "L09 pp.11–20, 33–36 · 23/24 Q2c", "Highest group total per visitor · ties",
          "Favourite venue", FESTIVAL,
          "For each visitor who bought tickets, give the visitor name, venue code and total spend at the venue where they spent most. If totals tie, choose the alphabetically first code. Return exactly one row per paying visitor in vid order.",
          """SELECT v.name, t.venue, SUM(t.cost)
FROM Visitor v JOIN Ticket t ON t.vid=v.vid
WHERE t.venue = (
    SELECT x.venue FROM Ticket x WHERE x.vid=v.vid
    GROUP BY x.venue ORDER BY SUM(x.cost) DESC, x.venue LIMIT 1
)
GROUP BY v.vid,v.name,t.venue ORDER BY v.vid;""",
          note="Compare totals for venues belonging to the current visitor. Jan's two smaller tickets together outweigh the single 20 ticket."),
    short("S26", 2, 3, "L04 · L07 pp.5–8 · L18 p.10", "SQL vs relational algebra · set vs bag",
          "A repeated projection",
          "Two Player rows have the same surname. Compare π_last(Player) with SELECT last FROM Player. Explain the difference, give SQL matching the projection and explain what it means that SQL is declarative.",
          "Relational algebra returns a set. SQL retains duplicate rows by default. SELECT DISTINCT last FROM Player. Declarative SQL describes what result is needed and the DBMS decides how to compute it.",
          ("Duplicate semantics", "set|unique|once", "duplicate|repeat|bag"), ("Equivalent SQL", r"select distinct last from player"),
          ("Declarative meaning", "what|result", "how|plan|dbms")),
    short("S27", 2, 3, "L02 p.13 · L07 p.5 · 22/23 Q2d", "DBMS · concurrency · recovery · access control",
          "Two cashiers, one register",
          "A market replaces a shared text file with a DBMS. Explain how the DBMS helps when two cashiers edit an order, the server crashes, and a visitor tries to change prices. Address each situation separately.",
          "Concurrency control coordinates simultaneous updates and prevents lost writes. Recovery restores committed data after a crash. Access control restricts price changes to authorised staff.",
          ("Simultaneous writers", "concurren|lock|isolat|serial|lost update"),
          ("After failure", "recover|restore|log|durab|rollback"),
          ("Permission to modify", "access control|privilege|permission|authori|role")),
    short("S28", 2, 3, "L02 pp.14–15 · 24/25 B4", "ANSI/SPARC · views · data independence",
          "Three descriptions of the same data",
          "A visitor sees a list of show titles. A designer defines the Ticket and Visitor relations. An administrator adds a disk index. In three sentences identify and explain the ANSI/SPARC level illustrated by each example.",
          "The external level is the user's view of show titles. The conceptual level defines the logical schema and relationships. The internal level deals with physical storage and indexes.",
          ("User view", "external","view|user|show"), ("Logical model", "conceptual","schema|logical|relation"),
          ("Storage", "internal","physical|stor|disk|index")),
]

EXHIBITS = {
    "S17": """SELECT pid, last, title, mark FROM Player
JOIN Attempt ON pid=pid JOIN Piece
WHERE minutes>=8 AND mark != NULL ORDER BY 'pid';""",
    "S21": """A = π_sid(σ_did=1(Orders))
B = π_sid(σ_did=3(Orders))
π_name(Stall ⋈ (A ∩ B))""",
}
for question in SELECT:
    if question["code"] in EXHIBITS:
        question["schema"] += "\n\n" + EXHIBITS[question["code"]]
