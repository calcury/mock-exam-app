from bank import item, short
from bank.data import AUDITION, STALLS, Data

WALLETS = Data("Wallet(wid, owner, balance)\nBalances are whole credits and cannot be negative.",
               """CREATE TABLE Wallet(wid INTEGER PRIMARY KEY, owner TEXT, balance INTEGER CHECK(balance>=0));
INSERT INTO Wallet VALUES (1,'Aki',120),(2,'Mia',40),(3,'Bo',60);""",
               "UPDATE Wallet SET balance=balance+5; INSERT INTO Wallet VALUES (5,'Ana',110);")


def change(code, level, marks, source, topic, title, data, prompt, solution, **options):
    return item(code, level, marks, source, topic, title,
                prompt+"\nUse SQLite with foreign keys enabled. Preserve all other data and table definitions.",
                solution, schema=data.schema, seedSql=data.seed, variant=data.change, change=True, **options)


DML = [
    change("D1", 1, 3, "L08 pp.5–10, 23", "INSERT · omitted columns · generated keys · DEFAULT",
           "Late registrations", AUDITION,
           "Register two players in this order using one INSERT. They are Jo Tan from York and Mei Su with no known city. Let SQLite generate each integer primary key and apply the default year of 1. Omit both pid and year from the column list.",
           """INSERT INTO Player(first,last,city)
VALUES ('Jo','Tan','York'), ('Mei','Su',NULL);""", require=["INSERT INTO"], singleInsert=True),
    change("D2", 1, 2, "L10 pp.32–33", "UPDATE · several assignments",
           "Correct the register", AUDITION,
           "Player 4 has moved. Set this player's city to Bristol and year to 2 in a single UPDATE. Do not use the name to identify the player.",
           "UPDATE Player SET city='Bristol', year=2 WHERE pid=4;",require=["UPDATE"]),
    change("D3", 1, 2, "L10 pp.34–35", "UPDATE all rows · expressions",
           "Longer performances", AUDITION,
           "Double the running time of every piece and add one minute for the introduction after doubling.",
           "UPDATE Piece SET minutes=2*minutes+1;",require=["UPDATE"]),
    change("D4", 1, 2, "L10 pp.37–38", "Conditional DELETE · NULL",
           "Cancel unmarked auditions", AUDITION,
           "Delete only pending attempts for piece B. Keep the players and pieces.",
           "DELETE FROM Attempt WHERE code='B' AND mark IS NULL;",require=["DELETE FROM"]),
    short("D5", 2, 3, "L10 pp.45–50 · 23/24 Q2d", "Transaction · ACID · failure",
          "A transfer cut short",
          "Define a transaction and expand ACID. A transfer debits one wallet then fails before crediting another. Explain what the application should do and why.",
          "A transaction groups operations into one unit. ACID means atomicity, consistency, isolation and durability. Roll back both changes so that the debit cannot stand alone.",
          ("Logical unit", "unit|together|group|all.or.nothing"), ("Four properties", "atomicity","consistency","isolation","durability"),
          ("Failure handling", "roll ?back|undo|revert", "debit|both|partial|money|balance|credit"),
          note="Atomicity rules out partial completion. Consistency preserves invariants. Isolation controls interference between concurrent transactions. Durability preserves committed changes after failure."),
    change("D6", 2, 4, "L09 pp.15, 21 · L10 pp.32–35", "UPDATE via subquery · boundaries",
           "A moderation decision", AUDITION,
           "Add 5 to recorded marks strictly below 40 on five-minute pieces only. Leave missing marks unchanged.",
           """UPDATE Attempt SET mark=mark+5
WHERE mark<40 AND code IN (SELECT code FROM Piece WHERE minutes=5);""",require=["UPDATE"]),
    change("D7", 2, 4, "L09 pp.17–18 · L10 pp.37–40", "DELETE · no matching row",
           "Unused menu entries", STALLS,
           "Delete dishes which have never been ordered by any stall. Do not remove stalls.",
           "DELETE FROM Dish WHERE NOT EXISTS (SELECT 1 FROM Orders WHERE Orders.did=Dish.did);",
           require=["DELETE FROM"]),
    change("D8", 2, 4, "L07 pp.32–33 · L10 pp.40–44", "Parent deletion · RESTRICT · CASCADE",
           "Withdraw a player and a piece", AUDITION,
           "Deleting a Player cascades to Attempt. Deleting a referenced Piece is restricted. Withdraw player 1 and retire piece A including all its attempts. Use the cascade for the player. Do not disable foreign keys.",
           """DELETE FROM Player WHERE pid=1;
DELETE FROM Attempt WHERE code='A';
DELETE FROM Piece WHERE code='A';""",require=["DELETE FROM"],cascade=True),
    change("D9", 3, 5, "L10 pp.45–49", "BEGIN · COMMIT · atomic transfer",
           "Pay the entry fee", WALLETS,
           "Transfer 25 credits from wallet 1 to wallet 2 using two UPDATE statements in one explicit transaction. Commit the change. Both wallets exist and the sender has sufficient credit.",
           """BEGIN TRANSACTION;
UPDATE Wallet SET balance=balance-25 WHERE wid=1;
UPDATE Wallet SET balance=balance+25 WHERE wid=2;
COMMIT;""",transaction="COMMIT"),
    change("D10", 3, 5, "L10 pp.45–50", "ROLLBACK · transaction boundaries",
           "A cancelled rehearsal", WALLETS,
           "In one transaction temporarily add 10 credits to every wallet. Roll that transaction back. Then in a second transaction deduct 5 credits from wallet 3 only and commit. Write the entire script including the rehearsal.",
           """BEGIN;
UPDATE Wallet SET balance=balance+10;
ROLLBACK;
BEGIN;
UPDATE Wallet SET balance=balance-5 WHERE wid=3;
COMMIT;""",transaction="ROLLBACK"),
    change("D11", 4, 6, "L08 pp.5–10 · L10 pp.32–35, 45–49", "Dependent inserts · update cascade · transaction",
           "A replacement registration number", AUDITION,
           "In a single explicit transaction change pid 2 to 20. Attempt references Player with ON UPDATE CASCADE. Register a new pending attempt for this player on piece D. Commit both changes. Assume 20 is free and the player has not attempted D.",
           """BEGIN;
UPDATE Player SET pid=20 WHERE pid=2;
INSERT INTO Attempt(pid,code,mark) VALUES (20,'D',NULL);
COMMIT;""",transaction="COMMIT"),
]
