"""Each relation set has a printed instance and a second instance for marking."""
from typing import NamedTuple


class Data(NamedTuple):
    schema: str
    seed: str
    change: str


AUDITION = Data(
    """Player(pid, first, last, city, year)
Piece(code, title, minutes)
Attempt(pid, code, mark)  PK (pid, code)
A NULL mark means the audition is pending.""",
    """CREATE TABLE Player(pid INTEGER PRIMARY KEY, first TEXT NOT NULL, last TEXT NOT NULL,
       city TEXT, year INTEGER NOT NULL DEFAULT 1);
CREATE TABLE Piece(code TEXT PRIMARY KEY NOT NULL, title TEXT NOT NULL, minutes INTEGER NOT NULL);
CREATE TABLE Attempt(pid INTEGER REFERENCES Player ON DELETE CASCADE ON UPDATE CASCADE NOT NULL,
    code TEXT REFERENCES Piece ON DELETE RESTRICT NOT NULL, mark INTEGER, PRIMARY KEY(pid,code));
INSERT INTO Player VALUES (1,'Nia','Wu','York',2),(2,'Leo','Ma',NULL,1),
 (3,'Ari','Li','Bath',1),(4,'Nia','Wu','York',3),(5,'Eve','Fox','Bath',2);
INSERT INTO Piece VALUES ('A','River',5),('B','Sand',8),('C','Glass',5),('D','Sky',12);
INSERT INTO Attempt VALUES (1,'A',40),(1,'B',84),(1,'C',71),(2,'A',39),
 (2,'C',95),(3,'B',NULL),(4,'A',60),(4,'B',60);""",
    """UPDATE Attempt SET mark=72 WHERE pid=1 AND code='B';
INSERT INTO Player VALUES (8,'Ari','Li','Bath',2),(10,'Joel','Ng','York',1),(11,'Zo','Yu','Leeds',3),(12,'Dan','Ho',NULL,2);
INSERT INTO Piece VALUES ('F','Piano',8);
INSERT INTO Attempt VALUES (8,'A',80),(8,'C',NULL),(10,'A',35),(10,'B',85),(3,'C',58),(1,'F',18),(11,'A',75),(4,'C',62),(11,'D',90);
""")

STALLS = Data(
    """Stall(sid, name)
Dish(did, dish, price)
Orders(sid, did, qty)  PK (sid, did)
price is per serving. qty is the number sold.""",
    """CREATE TABLE Stall(sid INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE Dish(did INTEGER PRIMARY KEY, dish TEXT, price REAL);
CREATE TABLE Orders(sid INTEGER REFERENCES Stall NOT NULL, did INTEGER REFERENCES Dish NOT NULL,
    qty INTEGER NOT NULL, PRIMARY KEY(sid,did));
INSERT INTO Stall VALUES (1,'Bee'),(2,'Elm'),(3,'Fig'),(4,'Ash');
INSERT INTO Dish VALUES (1,'Soup',4.5),(2,'Rice',2),(3,'Tea',1.5),(4,'Pear',3);
INSERT INTO Orders VALUES (1,1,4),(1,2,8),(2,2,10),(2,3,2),(3,1,12),(3,3,7);""",
    """INSERT INTO Stall VALUES (5,'Elm'),(6,'Yew');
INSERT INTO Orders VALUES (5,3,2),(4,1,3),(4,3,3),(1,3,9); INSERT INTO Dish VALUES (5,'Soda',2);
UPDATE Dish SET price=6.25 WHERE did=2;""")

FESTIVAL = Data(
    """Visitor(vid, name)
Ticket(tid, vid, venue, showName, cost)
Each ticket is one purchase. Venues are identified by code.""",
    """CREATE TABLE Visitor(vid INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE Ticket(tid INTEGER PRIMARY KEY, vid INTEGER REFERENCES Visitor, venue TEXT, showName TEXT, cost INTEGER);
INSERT INTO Visitor VALUES (1,'Jan'),(2,'Kit'),(3,'Moe'),(4,'Sam');
INSERT INTO Ticket VALUES (1,1,'B','Bird',12),(2,1,'A','Lake',20),(3,1,'B','Dance',10),
 (4,2,'B','Dance',10),(5,2,'A','Rain',10),(6,3,'C','Lake',15),(7,3,'C','Bird',5);""",
    """INSERT INTO Visitor VALUES (5,'Jan'),(6,'Jay');
INSERT INTO Ticket VALUES (8,5,'D','Bird',20),(9,2,'C','Glow',22),(10,5,'B','Lake',4);
UPDATE Ticket SET cost=30 WHERE tid=2;""")

JURY = Data(
    """Critic(cid, name)
Film(fid, title)
Credit(fid, cid)
Verdict(fid, cid, vote)  1 = yes, 0 = no, NULL = pending""",
    """CREATE TABLE Critic(cid INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE Film(fid INTEGER PRIMARY KEY, title TEXT NOT NULL);
CREATE TABLE Credit(fid INTEGER NOT NULL REFERENCES Film, cid INTEGER NOT NULL REFERENCES Critic, PRIMARY KEY(fid,cid));
CREATE TABLE Verdict(fid INTEGER NOT NULL REFERENCES Film, cid INTEGER NOT NULL REFERENCES Critic,
 vote INTEGER CHECK(vote IN (0,1)), PRIMARY KEY(fid,cid));""",
    """INSERT INTO Critic VALUES (1,'Jae'),(2,'Aki'),(3,'Liu'),(4,'Max'),(5,'Kay');
INSERT INTO Film VALUES (1,'Upstream'),(2,'Reed'),(3,'Pine'),(4,'Long Night'),(5,'Delta');
INSERT INTO Credit VALUES (1,4),(2,1),(3,1),(4,5),(5,5);
INSERT INTO Verdict VALUES (1,1,1),(1,2,1),(1,3,1),(2,2,1),(2,3,1),(2,4,NULL),
 (3,2,1),(3,3,1),(3,4,0),(4,1,1),(4,2,1);""")

RACES = Data(
    """Club(clubID, name)
Rider(rid, clubID, name)
Race(raceID, title)
Finish(raceID, rid, place)  NULL = no placing""",
    """CREATE TABLE Club(clubID INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE Rider(rid INTEGER PRIMARY KEY, clubID INTEGER NOT NULL REFERENCES Club, name TEXT NOT NULL);
CREATE TABLE Race(raceID INTEGER PRIMARY KEY, title TEXT NOT NULL);
CREATE TABLE Finish(raceID INTEGER NOT NULL REFERENCES Race, rid INTEGER NOT NULL REFERENCES Rider,
 place INTEGER CHECK(place BETWEEN 1 AND 3), PRIMARY KEY(raceID,rid), UNIQUE(raceID,place));""",
    """INSERT INTO Club VALUES (1,'Oak'),(2,'Pine'),(3,'Mint'),(4,'Elm'),(5,'Ash');
INSERT INTO Rider VALUES (1,1,'Li'),(2,2,'An'),(3,3,'Bo'),(4,4,'Wu'),(5,1,'Di');
INSERT INTO Race VALUES (1,'Hill'),(2,'Lake'),(3,'Sea'),(4,'Vale'),(5,'Bay'),(6,'Park');
INSERT INTO Finish VALUES (1,1,1),(1,2,2),(2,5,1),(3,2,1),(4,3,1),(5,4,1),(6,3,NULL);""")

PANEL = Data(
    """Tutor(tid, name)
Studio(sid, lead)
Maker(mid, sid)
Rating(sid, tid, score)  PK (sid, tid)""",
    """CREATE TABLE Tutor(tid INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE Studio(sid INTEGER PRIMARY KEY, lead INTEGER NOT NULL REFERENCES Tutor);
CREATE TABLE Maker(mid INTEGER PRIMARY KEY, sid INTEGER NOT NULL REFERENCES Studio);
CREATE TABLE Rating(sid INTEGER NOT NULL REFERENCES Studio, tid INTEGER NOT NULL REFERENCES Tutor,
 score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100), PRIMARY KEY(sid,tid));""",
    """INSERT INTO Tutor VALUES (1,'Yi'),(2,'Mo'),(3,'Ben');
INSERT INTO Studio VALUES (1,1),(2,2),(3,3);
INSERT INTO Maker VALUES (11,1),(12,1),(21,2),(31,3),(32,3);
INSERT INTO Rating VALUES (1,1,60),(1,2,70),(1,3,80),(2,1,90),(2,3,95),
 (3,1,99),(3,2,50),(3,3,60);""")


def instance(design, change):
    return Data(design.schema, design.seed + "\n" + design.change, change)
