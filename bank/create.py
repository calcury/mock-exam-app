from bank import item, short
from bank.data import JURY, PANEL, RACES


def design(code, level, marks, source, topic, title, prompt, schema, sql, **options):
    prompt += ("\nWrite SQLite DDL using the table and column names shown. Use INTEGER for IDs and whole numbers, "
               "TEXT for strings unless specified. Require every value except those described as optional. "
               "Use INTEGER PRIMARY KEY for single numeric identifiers. Use default foreign key actions unless stated.")
    return item(code, level, marks, source, topic, title, prompt, sql, schema=schema, **options)


CREATE = [
    short("C1", 1, 3, "L07 pp.5–10, 40", "DBMS · DDL, DML, DCL · CLI vs API",
          "At the SQLite prompt",
          "Classify CREATE TABLE, INSERT and GRANT in order using the three SQL sublanguages from the lecture. Give the SQLite shell commands to list tables, show the definition of Film and run setup.sql. Can these dot commands be passed to sqlite3.execute?",
          "DDL, DML, DCL. Use .tables, .schema Film and .read setup.sql. No, they are shell commands, not SQL statements.",
          ("Sublanguages", r"\bddl\b.*\bdml\b.*\bdcl\b"), ("Shell commands", r"\.tables", r"\.schema film", r"\.read setup\.sql"),
          ("API distinction", r"\bno\b|cannot|can't|not sql"),
          note="The CLI also provides .help, .import for loading a data file and .quit to exit. SQL dialects differ. GRANT is a classification example, not a SQLite statement."),
    short("C2", 1, 3, "L07 pp.18–23", "Dynamic typing · affinity · dates · portability",
          "A date stored as text",
          "List the five SQLite type affinities. In an ordinary non-STRICT table, can an INTEGER column that is not a key hold 'blue'? Explain. Suggest one SQLite representation for a date.",
          "TEXT, NUMERIC, INTEGER, REAL and BLOB. Yes. SQLite uses dynamic typing and keeps non-convertible text as text. Use ISO-8601 text such as 2026-05-10.",
          ("All affinities", r"\btext\b", "numeric", "integer", "real", "blob"),
          ("Storage rule", "yes|can hold|can store", "dynamic|convert|affinity|value"),
          ("Date representation", "iso|yyyy|unix|julian|epoch|[0-9]{4}-[0-9]{2}-[0-9]{2}"),
          note="CHAR(n) and VARCHAR(n) describe fixed and variable length strings in many DBMSs. SQLite does not enforce those lengths. NCHAR and NVARCHAR also have TEXT affinity."),
    design("C3", 1, 4, "L07 pp.11–18, 24–25", "Entity · primary key · UNIQUE · DEFAULT · NULL",
           "A library card",
           "Each card has a generated cardID, a holder name and a unique email. A phone number is optional. The loan allowance defaults to 3 and must be positive.",
           "Card(cardID, holder, email, phone, allowance)",
           """CREATE TABLE Card(
  cardID INTEGER PRIMARY KEY,
  holder TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  phone TEXT,
  allowance INTEGER NOT NULL DEFAULT 3 CHECK(allowance>0)
);""",
           probes=["INSERT INTO Card(holder,email) VALUES ('Li','a'),('Li','b'); INSERT INTO Card(holder,email,allowance) VALUES ('Mei','d',1);"],
           reject=["INSERT INTO Card(holder,email,allowance) VALUES ('Wu','c',0)",
                   "INSERT INTO Card(holder,email,allowance) VALUES ('Wu','c',-1)"]),
    design("C4", 2, 5, "L07 pp.20–23, 28–33", "Alternate key · PRAGMA · SET NULL · CASCADE",
           "Moving a display",
           "Enable SQLite foreign key enforcement explicitly. Each hall has a hallID and a unique three-character code declared CHAR(3). Each display has an itemID, an optional CHAR(3) hallCode referring to that code and a REAL mass. A code change propagates to displays. Removing a hall leaves displays unassigned.",
           "Hall(hallID, code)\nDisplay(itemID, hallCode, mass)",
           """PRAGMA foreign_keys=ON;
CREATE TABLE Hall(hallID INTEGER PRIMARY KEY, code CHAR(3) NOT NULL UNIQUE);
CREATE TABLE Display(
  itemID INTEGER PRIMARY KEY, hallCode CHAR(3), mass REAL NOT NULL,
  FOREIGN KEY(hallCode) REFERENCES Hall(code) ON UPDATE CASCADE ON DELETE SET NULL
);""",enable=True, exactTypes=True,
           probes=["INSERT INTO Hall VALUES (1,'E01'); INSERT INTO Display VALUES (1,'E01',3.5);",
                   "UPDATE Hall SET code='D01';", "DELETE FROM Hall;"]),
    design("C5", 2, 5, "L07 pp.26–33, 39, 41", "Many-to-many · composite PK · named constraints",
           "Diving qualifications",
           "Each diver has an ID, name and years of experience (default 1). Each dive site has an ID and name. A diver can qualify for many sites and vice versa, at most once per pair. In Qualification name the two foreign key constraints q_diver and q_site. Cascade either ID change. Deleting a diver removes their qualifications. Explicitly restrict deletion of a referenced site.",
           "Diver(did, name, years)\nSite(sid, name)\nQualification(did, sid)",
           """CREATE TABLE Diver(did INTEGER PRIMARY KEY, name TEXT NOT NULL, years INTEGER NOT NULL DEFAULT 1);
CREATE TABLE Site(sid INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE Qualification(
  did INTEGER NOT NULL, sid INTEGER NOT NULL, PRIMARY KEY(did,sid),
  CONSTRAINT q_diver FOREIGN KEY(did) REFERENCES Diver(did) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT q_site FOREIGN KEY(sid) REFERENCES Site(sid) ON UPDATE CASCADE ON DELETE RESTRICT
);""", require=["CONSTRAINT q_diver","CONSTRAINT q_site"],
           probes=["INSERT INTO Diver(did,name) VALUES (1,'A'); INSERT INTO Site VALUES (2,'Blue'); INSERT INTO Qualification VALUES (1,2);",
                   "UPDATE Site SET sid=3;", "DELETE FROM Diver;"]),
    design("C6", 2, 5, "L07 pp.28–33, 39", "Composite foreign key · composite parent",
           "Seat numbers repeat",
           "Each seat is identified by the combination of a hall number and a seat number. A booking has a unique bid and must refer to an existing seat as a pair. Only one booking may occupy any seat. Use one composite foreign key.",
           "Seat(hall, num)\nBooking(bid, hall, num)",
           """CREATE TABLE Seat(hall INTEGER NOT NULL, num INTEGER NOT NULL, PRIMARY KEY(hall,num));
CREATE TABLE Booking(bid INTEGER PRIMARY KEY, hall INTEGER NOT NULL, num INTEGER NOT NULL,
  UNIQUE(hall,num), FOREIGN KEY(hall,num) REFERENCES Seat(hall,num));""",
           probes=["INSERT INTO Seat VALUES (1,1),(2,1),(1,2); INSERT INTO Booking VALUES (1,1,2),(2,2,1);"],
           reject=["INSERT INTO Booking VALUES (3,2,2)"]),
    design("C7", 2, 4, "L07 pp.32–35, 39 · L10 pp.40–44", "SET DEFAULT · referential actions",
           "Retiring a depot",
           "Depot has an ID and name. Each parcel has an ID and belongs to one depot. If omitted, the depot ID defaults to 0. When a depot is removed its parcels must move to the default depot. Assume depot 0 always exists in live data. Do not insert it.",
           "Depot(did, name)\nParcel(pid, did)",
           """CREATE TABLE Depot(did INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE Parcel(pid INTEGER PRIMARY KEY, did INTEGER NOT NULL DEFAULT 0
  REFERENCES Depot(did) ON DELETE SET DEFAULT);""",
           probes=["INSERT INTO Depot VALUES (0,'HQ'),(1,'Port'); INSERT INTO Parcel VALUES (4,1);","DELETE FROM Depot WHERE did=1;"]),
    item("C8", 2, 3, "L07 pp.34–35 · L10 pp.40–44", "DROP vs DELETE · dependency order",
         "Remove the rehearsal tables",
         "Retire the temporary CastList and Play tables including their definitions. Keep Venue and its data intact. Foreign keys are enabled. Your script must also work when the two temporary tables are already absent.",
         "DROP TABLE IF EXISTS CastList;\nDROP TABLE IF EXISTS Play;",
         schema="Venue(vid)\nPlay(pid, vid → Venue)\nCastList(pid → Play, actor)\nAll foreign keys use RESTRICT.",
         seedSql="""CREATE TABLE Venue(vid INTEGER PRIMARY KEY);
CREATE TABLE Play(pid INTEGER PRIMARY KEY, vid INTEGER REFERENCES Venue ON DELETE RESTRICT);
CREATE TABLE CastList(pid INTEGER REFERENCES Play ON DELETE RESTRICT, actor TEXT);
INSERT INTO Venue VALUES (1); INSERT INTO Play VALUES (3,1); INSERT INTO CastList VALUES (3,'Ali');""",
         variant="DROP TABLE CastList; DROP TABLE Play;",change=True,require=["DROP TABLE","DROP TABLE"]),
    design("C9", 3, 8, "L06–07 · 22/23 Q3b", "Two roles · associative tables · optional verdict",
           "A short film jury",
           "Critics and films have unique IDs. Record critic names and film titles. A critic can work on many films and a film can credit many critics. Keep credits separate from jury assignments, another many-to-many relationship. Allow one assignment per critic and film. Its vote is optional until submitted, then 0 or 1 only. Treat conflicts of interest and the minimum jury size as application rules.",
           JURY.schema, JURY.seed, probes=[JURY.change],
           reject=["INSERT INTO Verdict VALUES (4,3,2)", "INSERT INTO Verdict VALUES (4,3,-1)"],
           note="A pair of foreign keys proves both endpoints exist. It cannot count other jury members or prevent a matching Credit row. See S22 for the acceptance query."),
    design("C10", 3, 8, "L06–07 · 23/24 Q3b", "1:M vs M:M · role names · score domain",
           "Design school studios",
           "Each tutor has an ID and a name. Each studio has one tutor as lead. A tutor can lead several studios. A maker belongs to exactly one studio. Several tutors may rate a studio, each at most once. Record a whole score from 0 through 100. Use the first column as identifier for Tutor, Studio and Maker, and the pair of IDs for Rating. The final panel size is checked separately.",
           PANEL.schema, PANEL.seed, probes=[PANEL.change, "INSERT INTO Rating VALUES (2,2,0); UPDATE Rating SET score=100 WHERE sid=2 AND tid=2; DELETE FROM Rating WHERE sid=2 AND tid=2;"],
           reject=["INSERT INTO Rating VALUES (2,2,-1)", "INSERT INTO Rating VALUES (2,2,101)"],
           note="Studio.lead and Rating.tid both reference Tutor. Making lead unique would prevent a tutor from leading several studios. See S23."),
    design("C11", 4, 8, "L06–07 · 24/25 C2", "Business uniqueness · optional placing · M:M",
           "The cycling league",
           "Each club has a unique ID and unique name. Each rider has an ID, a name and exactly one club. A race has an ID and a title. Riders can enter many races and each race accepts many riders. Store one Finish row per entry. Only first, second and third places are recorded as integers. All other riders have an optional NULL placing. No two riders share a recorded place in one race.",
           RACES.schema, RACES.seed, probes=[RACES.change, "INSERT INTO Finish VALUES (6,1,NULL),(6,4,3);"],
           reject=["INSERT INTO Finish VALUES (6,2,4)", "INSERT INTO Finish VALUES (6,2,0)"],
           note="UNIQUE(raceID,place) permits several unplaced riders because NULLs are distinct for uniqueness. See S24."),
    short("C12", 2, 4, "L07 pp.18, 22 · L08 pp.8–10", "SQLite key quirks · INSERT arity · generated values",
          "Three proposed inserts",
          "In ordinary SQLite rowid tables, explain why statement A fails. Does B generate an ID? Can C succeed even though a key is NULL? Give the additional column constraint that prevents this in Badge and explain whether UNIQUE alone would suffice.",
          "A supplies two values for three columns without a column list. B generates an integer ID. C can succeed because SQLite can allow NULL for a text primary key in an ordinary rowid table. Add NOT NULL. UNIQUE alone permits NULL.",
          ("A · value count", "two|2", "three|3"), ("B · key allocation", "generat|assign|auto"),
          ("C · SQLite exception", "can|yes|allow|succeed", "null", "not null", "unique"),
          schema="""CREATE TABLE Desk(id INTEGER PRIMARY KEY, name TEXT, floor INTEGER DEFAULT 1);
CREATE TABLE Badge(code TEXT PRIMARY KEY);
-- A
INSERT INTO Desk VALUES ('West', 2);
-- B
INSERT INTO Desk VALUES (NULL, 'West', 2);
-- C
INSERT INTO Badge VALUES (NULL);"""),
]
