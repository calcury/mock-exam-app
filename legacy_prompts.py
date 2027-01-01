"""
Detailed, unambiguous exam-paper-style prompts for all 55 original legacy questions
(`h1..h10`, `f1..f10`, `c1..c7`, `s1..s20`, `d1..d8`).

The 80 pulled GitHub questions (`dbi2-*`) are NOT touched by this module.
"""

LEGACY_PROMPTS = {
    # ======================================================================
    # HTML (10 Legacy Questions)
    # ======================================================================
    "h1": (
        "Submit a complete HTML5 document in English (lang=\"en\", UTF-8) with browser title "
        "\"My Favourite Sports\". Include a level-one heading containing \"My Favourite Sports\". "
        "Add a paragraph containing a line break and at least one bold phrase. "
        "Include at least two level-two subheadings: one followed by an unordered list with at least "
        "2 items, and one followed by an ordered list with at least 2 items. "
        "Add a paragraph containing at least one external hyperlink (URL starting with http:// or "
        "https://) with non-empty visible link text. Ensure all tags are properly nested and closed."
    ),
    "h6": (
        "Submit a complete HTML5 document in English (lang=\"en\", UTF-8) with browser title "
        "\"CSS Selectors and Box Model\". Place an internal stylesheet inside the document head "
        "defining: an element selector, at least one class selector, and at least one ID selector; "
        "together your CSS rules must set the color, padding, border, and margin properties. "
        "In the document body, include all six heading levels (level 1 through level 6). "
        "Include a container element carrying at least two class names, and a paragraph containing "
        "an inline span element. Ensure all tags are properly nested and closed."
    ),
    "h2": (
        "Submit a complete HTML5 document in English (lang=\"en\", UTF-8) with browser title "
        "\"Welcome to UNNC\". Link the external stylesheet \"styles.css\" inside the document head "
        "with rel=\"stylesheet\". In the body, create a div container with id=\"gallery\". "
        "Include a paragraph containing an inline span with class=\"highlight\". "
        "Add an image with src=\"unnc-clock-tower.jpg\", descriptive alt text (at least 3 characters), "
        "and explicit width and height attributes; wrap the image directly inside a hyperlink to "
        "\"https://www.nottingham.edu.cn\". Below, add an ordered list containing at least 3 list "
        "items, each containing a hyperlink for a Nottingham campus. Add a contact hyperlink using "
        "the mailto: scheme (for example, mailto:info@nottingham.edu.cn). Ensure all tags are properly "
        "nested and closed."
    ),
    "h3": (
        "Submit a complete HTML5 document in English (lang=\"en\", UTF-8) with browser title "
        "\"DBI Class Schedule\". Create a data table with border=\"1\" and a non-empty caption inside "
        "the table. Divide the table into explicit thead, tbody, and tfoot sections. "
        "In thead, include a header row with at least 3 header cells (for example: Week, Day, Topic). "
        "In tbody, include one data cell with colspan=\"2\" and another data cell with rowspan=\"2\"; "
        "place bold text inside at least one of those merged cells. "
        "In tfoot, include at least one row with at least one data cell. "
        "Ensure all tags are properly nested and closed."
    ),
    "h4": (
        "Submit a complete HTML5 document in English (lang=\"en\", UTF-8) with browser title "
        "\"Student Registration\". Build two forms in the body. "
        "First form: action=\"/register\" and method=\"POST\", containing inputs of type \"text\", "
        "\"password\", \"number\", and \"submit\". Every non-submit input must have a unique id, a "
        "non-empty name attribute, and a matching label whose for attribute equals that input's id. "
        "At least one non-submit input must include a non-empty placeholder attribute, and the submit "
        "button must have a non-empty value attribute. "
        "Second form: action=\"/search\" and method=\"GET\", containing an input with name=\"q\". "
        "Ensure all tags are properly nested and closed."
    ),
    "h7": (
        "Submit a complete HTML5 document in English (lang=\"en\", UTF-8) with browser title "
        "\"Weekly Lab Timetable\". Create a data table with border=\"1\", a non-empty caption, and "
        "explicit thead, tbody, and tfoot sections. In thead, include at least 4 column header cells, "
        "each using scope=\"col\". In tbody, use scope=\"row\" on row header cells, merge one cell "
        "vertically with rowspan=\"2\", merge one cell horizontally with colspan=\"3\", and place at "
        "least one hyperlink inside a tbody data cell. Ensure all tags are properly nested and closed."
    ),
    "h8": (
        "Submit a complete HTML5 document in English (lang=\"en\", UTF-8) with browser title "
        "\"Module Feedback\". Build a form with action=\"/feedback\" and method=\"POST\". "
        "Group its controls inside at least one fieldset with a legend. Include inputs of type "
        "\"text\", \"email\", \"number\", and \"submit\"; at least 2 radio buttons sharing one "
        "non-empty name attribute; and at least 2 checkboxes sharing one non-empty name attribute. "
        "Also include a select dropdown with at least 2 option elements, and a textarea element. "
        "Every non-submit input must have a unique id paired with a matching label (for=\"<id>\"). "
        "Ensure all tags are properly nested and closed."
    ),
    "h5": (
        "Submit a complete HTML5 document in English (lang=\"en\", UTF-8) with browser title "
        "\"COMP1048 Course Portal\". Include an HTML comment and all six semantic landmarks: "
        "header, nav, section, article, aside, and footer. Inside nav, place a nested list "
        "(a ul or ol nested inside an li). Use heading levels 1, 2, and 3 in the document. "
        "Include a div with a non-empty class attribute and a span with a non-empty id attribute. "
        "Add an audio or video element with the controls attribute. "
        "Inside footer, include the copyright symbol using &copy;. "
        "Ensure all tags are properly nested and closed."
    ),
    "h9": (
        "Submit a complete HTML5 document in English (lang=\"en\", UTF-8) with browser title "
        "\"UNNC Campus Directory\". Include four links: an in-page jump link to \"#contact\" "
        "targeting an element in the page with id=\"contact\"; a relative link to \"pages/about.html\"; "
        "an external link starting with \"https://\"; and a contact link using the \"mailto:\" scheme. "
        "Include a figure containing an image with src=\"campus.jpg\", non-empty alt text, width, "
        "and height attributes, paired with a figcaption. Add a 3-level nested list (a list inside "
        "a list inside a list). Include at least one horizontal rule (hr) and at least one line break "
        "(br). Ensure all tags are properly nested and closed."
    ),
    "h10": (
        "Submit a complete HTML5 document in English (lang=\"en\", UTF-8) with browser title "
        "\"DBI Exam Portal\". Include an HTML comment and an internal stylesheet in the head using "
        "at least one class selector and one ID selector. Mark up the page using all seven semantic "
        "landmarks: header, nav, main, section, article, aside, and footer. Use headings of levels "
        "1, 2, and 3. Include an image with non-empty alt text. Include a structured table with "
        "caption, thead, tbody, tfoot, at least one colspan attribute, and at least one rowspan "
        "attribute. Include a form with action=\"/submit\" and method=\"POST\" containing at least "
        "one labelled input and a submit button. Include a video element with the controls attribute. "
        "Include the copyright symbol (&copy;) inside footer. Ensure all tags are properly nested "
        "and closed."
    ),

    # ======================================================================
    # Flask (10 Legacy Questions)
    # ======================================================================
    "f1": (
        "Write a complete Flask application in app.py with a Flask instance named `app`. "
        "Define a POST-only route `/add_new_team` (GET must return HTTP 405 Method Not Allowed). "
        "Read the form field `team_name` and strip leading/trailing whitespace. "
        "If `team_name` is missing, empty, or whitespace-only, return the exact plain text "
        "\"You must give a team name!\" (HTTP 200). "
        "Otherwise return the exact plain text \"Your team's name is: <name>\" (HTTP 200). "
        "Guard `app.run()` inside `if __name__ == \"__main__\":` so importing the module does not block."
    ),
    "f6": (
        "Write a complete Flask application in app.py with a Flask instance named `app`. "
        "Define a single route `/login` accepting both GET and POST. "
        "On GET, return HTTP 200 with an HTML string containing a POST form with fields named "
        "`username` and `password`. "
        "On POST, read `username` (stripped) and `password`: if `username == \"admin\"` and "
        "`password == \"dbi2027\"`, return \"Welcome admin!\" with HTTP 200; otherwise return "
        "\"Invalid credentials\" with HTTP 401. "
        "Guard `app.run()` inside `if __name__ == \"__main__\":`."
    ),
    "f2": (
        "Write a complete Flask application in app.py with a Flask instance named `app`. "
        "Define a POST-only route `/process_form` (GET must return HTTP 405) reading form fields "
        "`user_name` and `user_age` (strip whitespace). Handle all cases in order: "
        "(1) If both fields are empty, return \"How old are you?\" (HTTP 200). "
        "(2) Convert `user_age` to an integer; if conversion fails (non-numeric or blank when a name "
        "is provided), return \"Invalid age!\" with HTTP 400. "
        "(3) If age < 18, return \"You must be over 18!\" (HTTP 200). "
        "(4) If name is non-empty and age >= 18, return \"Hello <name>\" (HTTP 200). "
        "(5) If name is empty and age >= 18, return \"Hello there!\" (HTTP 200). "
        "Guard `app.run()` inside `if __name__ == \"__main__\":`."
    ),
    "f3": (
        "Write a complete Flask application in app.py with a Flask instance named `app` implementing "
        "all six routes: "
        "(1) GET `/` returns \"Home Page\" (HTTP 200). "
        "(2) GET `/greet/<name>` returns \"Hello John!\" if `name == \"John\"`, otherwise "
        "\"Hello Stranger!\". "
        "(3) GET `/square/<int:x>` returns the integer square `x * x` as plain text (non-integer "
        "segments must return HTTP 404). "
        "(4) GET `/search` reads query parameter `q` (stripped); if missing or empty return HTTP 400, "
        "otherwise return \"Results for: <q>\". "
        "(5) GET `/go-home` redirects (HTTP 301 or 302) to `/`. "
        "(6) GET `/item/<int:item_id>` returns HTTP 404 when `item_id == 0`, otherwise returns "
        "\"Item <item_id>\". "
        "Guard `app.run()` inside `if __name__ == \"__main__\":`."
    ),
    "f4": (
        "Write a complete Flask + sqlite3 application in app.py with a Flask instance named `app`. "
        "Define a POST-only route `/enrolled` (GET must return HTTP 405) reading form fields `sid` "
        "and `mcode` (strip whitespace). "
        "If either value is missing or empty, return \"Student ID and Module code must be provided.\" "
        "(HTTP 200). "
        "Otherwise connect to `students.db` in the working directory and query table "
        "`Enrolment(ID, studentID, moduleCode)` using a parameterized query (protecting against SQL "
        "injection payloads such as `' OR '1'='1`). Always close the database connection. "
        "Return \"Student is enrolled.\" if a matching row exists, or \"Student not enrolled.\" otherwise. "
        "Guard `app.run()` inside `if __name__ == \"__main__\":`."
    ),
    "f7": (
        "Write a complete Flask application in app.py with a Flask instance named `app` implementing "
        "two routes: "
        "(1) POST `/topics`: read all submitted values for form field `topic` (multi-select), strip "
        "and discard blank entries, sort alphabetically, and return them joined by \", \" "
        "(e.g., \"Flask, HTML, SQL\"). If none were selected, return \"No topics selected.\". "
        "(2) GET `/bmi/<float:weight>/<float:height>`: if `height <= 0`, return HTTP 400; otherwise "
        "compute `weight / (height * height)` and return it formatted to 2 decimal places as plain "
        "text (e.g., \"22.86\"). "
        "Guard `app.run()` inside `if __name__ == \"__main__\":`."
    ),
    "f8": (
        "Write a complete Flask application in app.py with a Flask instance named `app` using the "
        "provided Jinja2 templates in `templates/` (`base.html`, `roster.html`, `greeting.html`). "
        "(1) GET `/roster`: render `roster.html` passing `courses=[\"COMP1048\", \"COMP1038\"]` and "
        "`students={\"Alice\": 20, \"Bob\": 19}`. "
        "(2) GET `/student/<name>`: render `greeting.html` passing `name=name`. "
        "Guard `app.run()` inside `if __name__ == \"__main__\":`."
    ),
    "f5": (
        "Write a complete Flask + sqlite3 application in app.py with a Flask instance named `app` "
        "and `app.secret_key` configured for `flash()`. Use `courses.db` with table "
        "`Module(mCode TEXT PRIMARY KEY, title TEXT NOT NULL, credits INTEGER NOT NULL)` and the "
        "provided templates `modules.html` (expects `modules` and displays flashed messages) and "
        "`detail.html` (expects `module`). Implement three routes: "
        "(1) GET `/`: query all rows ordered by `mCode` and render `modules.html` with `modules=rows`. "
        "(2) POST `/add`: read `mcode`, `title`, and `credits` (stripped). Require all fields non-empty "
        "and `credits` to be a positive integer (> 0); on invalid input, flash an error message and "
        "redirect to `/`. On valid input, insert using a parameterized query, commit, flash a success "
        "message, and redirect to `/`. Catch duplicate primary key errors (`sqlite3.IntegrityError`), "
        "flash an error message, and redirect to `/` (never HTTP 500). "
        "(3) GET `/module/<mcode>`: fetch the matching row; if absent return HTTP 404, else render "
        "`detail.html` with `module=row`. "
        "Always close database connections and guard `app.run()` inside `if __name__ == \"__main__\":`."
    ),
    "f9": (
        "Write a complete Flask + sqlite3 application in app.py with a Flask instance named `app`. "
        "Serve GET `/students` querying `school.db` table "
        "`Student(sID INTEGER PRIMARY KEY, firstName TEXT, lastName TEXT, year INTEGER)`. "
        "Support two optional query parameters: "
        "(1) `q`: case-insensitive substring match against either `firstName` or `lastName` using "
        "parameterized SQL (SQL injection payloads must safely return `[]`). "
        "(2) `min_year`: integer minimum value for `year`; if provided and not a valid integer, "
        "return a JSON error with HTTP 400. "
        "Return a JSON array of matching student objects ordered by `sID ASC` (keys: `sID`, "
        "`firstName`, `lastName`, `year`). Catch `sqlite3.Error` and return a JSON error with HTTP 500 "
        "without exposing raw tracebacks. Always close the database connection and guard `app.run()` "
        "inside `if __name__ == \"__main__\":`."
    ),
    "f10": (
        "Write a complete Flask + sqlite3 application in app.py with a Flask instance named `app` "
        "and `app.secret_key` configured for `flash()`. Connect to `inventory.db` table "
        "`Item(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, qty INTEGER NOT NULL, "
        "price REAL NOT NULL)` and use template `items.html` (expects `items` and renders flashed "
        "messages). Implement four routes: "
        "(1) GET `/`: fetch all items ordered by `id ASC` and render `items.html` with `items=rows`. "
        "(2) POST `/add`: read `name` (non-empty), `qty` (integer >= 0), and `price` (float > 0). "
        "If invalid, flash an error and redirect to `/` without inserting; otherwise insert with "
        "parameterized SQL, commit, flash a message, and redirect to `/`. "
        "(3) POST `/update/<int:item_id>`: read valid `qty` (>= 0) and `price` (> 0); update that row "
        "and redirect to `/` with a flash message. If no row with `item_id` exists, return HTTP 404. "
        "(4) POST `/delete/<int:item_id>`: delete the row and redirect to `/` with a flash message. "
        "If no row with `item_id` exists, return HTTP 404. "
        "Always close database connections and guard `app.run()` inside `if __name__ == \"__main__\":`."
    ),

    # ======================================================================
    # SQL CREATE (7 Legacy Questions)
    # ======================================================================
    "c1": (
        "Write SQLite DDL to create one table named `Student` with these exact columns and constraints: "
        "`sID` (INTEGER, PRIMARY KEY), "
        "`sName` (VARCHAR(50), NOT NULL), "
        "`sEmail` (VARCHAR(100), UNIQUE, NOT NULL), "
        "`sAddress` (VARCHAR(255), nullable), and "
        "`sYear` (INTEGER, NOT NULL, DEFAULT 1). "
        "Inserting `(sID, sName, sEmail)` must leave `sAddress` as NULL and set `sYear` to 1; "
        "duplicate `sID`, duplicate `sEmail`, and NULL `sName` must all be rejected."
    ),
    "c2": (
        "Enable `PRAGMA foreign_keys = ON;` and create two SQLite tables modelling a one-to-many "
        "relationship: "
        "`Department(dID INTEGER PRIMARY KEY, dName VARCHAR(50) NOT NULL UNIQUE)` and "
        "`Employee(eID INTEGER PRIMARY KEY, eName VARCHAR(50) NOT NULL, salary REAL NOT NULL CHECK "
        "(salary > 0), dID INTEGER)`. "
        "Add a foreign key on `Employee.dID` referencing `Department(dID)` with `ON DELETE SET NULL`. "
        "Keep `Employee.dID` nullable so deleting a department sets its employees' `dID` to NULL; "
        "invalid department references and non-positive salaries (`<= 0`) must be rejected."
    ),
    "c3": (
        "Enable `PRAGMA foreign_keys = ON;` and create three SQLite tables modelling student-module "
        "enrolment: "
        "`Student(sID INTEGER PRIMARY KEY, sName VARCHAR(50) NOT NULL)`, "
        "`Module(mCode CHAR(8) PRIMARY KEY, title VARCHAR(100) NOT NULL, credits INTEGER NOT NULL DEFAULT 10)`, "
        "and `Enrolment(sID INTEGER NOT NULL, mCode CHAR(8) NOT NULL, grade INTEGER CHECK (grade BETWEEN 0 AND 100))`. "
        "Define a composite primary key `(sID, mCode)` on `Enrolment`, and foreign keys from "
        "`Enrolment.sID` to `Student(sID)` and from `Enrolment.mCode` to `Module(mCode)`, both with "
        "`ON UPDATE CASCADE ON DELETE CASCADE`."
    ),
    "c4": (
        "Enable `PRAGMA foreign_keys = ON;` and create four SQLite tables for a computer science "
        "conference: "
        "`Participant(pID INTEGER PRIMARY KEY, pName VARCHAR(60) NOT NULL, email VARCHAR(100) NOT NULL UNIQUE)`, "
        "`Paper(paperID INTEGER PRIMARY KEY, title VARCHAR(150) NOT NULL)`, "
        "`Authorship(paperID INTEGER NOT NULL, pID INTEGER NOT NULL)` with composite primary key "
        "`(paperID, pID)` and foreign keys to `Paper(paperID)` and `Participant(pID)`, and "
        "`Review(paperID INTEGER NOT NULL, reviewerID INTEGER NOT NULL, decision VARCHAR(10) NOT NULL "
        "CHECK (decision IN ('positive', 'negative')))` with composite primary key "
        "`(paperID, reviewerID)` and foreign keys to `Paper(paperID)` and `Participant(pID)`. "
        "Duplicate emails, invalid review decisions, and invalid paper references must be rejected."
    ),
    "c6": (
        "Enable `PRAGMA foreign_keys = ON;` and create three SQLite tables for a university library: "
        "`Member(memberID INTEGER PRIMARY KEY, name VARCHAR(60) NOT NULL, email VARCHAR(100) NOT NULL UNIQUE)`, "
        "`Book(isbn CHAR(13) PRIMARY KEY, title VARCHAR(120) NOT NULL, copies INTEGER NOT NULL DEFAULT 1 "
        "CHECK (copies >= 0))`, and "
        "`Loan(loanID INTEGER PRIMARY KEY, memberID INTEGER NOT NULL, isbn CHAR(13) NOT NULL, "
        "dueDate TEXT NOT NULL)`. "
        "Add foreign keys on `Loan.memberID` referencing `Member(memberID)` with `ON DELETE CASCADE`, "
        "and on `Loan.isbn` referencing `Book(isbn)` with `ON DELETE RESTRICT`."
    ),
    "c5": (
        "Enable `PRAGMA foreign_keys = ON;`, then drop any existing tables (`Competition`, `Athlete`, "
        "`Event`, `Nation`, `Sport`) using `DROP TABLE IF EXISTS` in child-before-parent order. "
        "Recreate all five tables: "
        "`Sport(sportID INTEGER PRIMARY KEY, sportName VARCHAR(50) NOT NULL UNIQUE)`, "
        "`Event(eventID INTEGER PRIMARY KEY, eventName VARCHAR(80) NOT NULL, sportID INTEGER NOT NULL)` "
        "referencing `Sport(sportID)`, "
        "`Nation(nationCode CHAR(3) PRIMARY KEY, nationName VARCHAR(60) NOT NULL UNIQUE)`, "
        "`Athlete(athleteID INTEGER PRIMARY KEY, name VARCHAR(60) NOT NULL, gender CHAR(1) NOT NULL "
        "CHECK (gender IN ('M', 'F')), birthDate TEXT, nationCode CHAR(3) NOT NULL)` referencing "
        "`Nation(nationCode)`, and "
        "`Competition(eventID INTEGER NOT NULL, athleteID INTEGER NOT NULL, rank INTEGER NOT NULL "
        "CHECK (rank IN (1, 2, 3)), PRIMARY KEY (eventID, athleteID), UNIQUE (eventID, rank))` "
        "referencing `Event(eventID)` and `Athlete(athleteID)`."
    ),
    "c7": (
        "Enable `PRAGMA foreign_keys = ON;` and create three SQLite tables: "
        "`Employee(empID INTEGER PRIMARY KEY, empName VARCHAR(60) NOT NULL, managerID INTEGER, "
        "salary REAL NOT NULL CHECK (salary > 0))` with a self-referencing foreign key on `managerID` "
        "pointing to `Employee(empID)` using `ON DELETE SET NULL`; "
        "`Project(projID INTEGER PRIMARY KEY, projTitle VARCHAR(100) NOT NULL UNIQUE)`; and "
        "`Assignment(empID INTEGER NOT NULL, projID INTEGER NOT NULL, hours INTEGER NOT NULL CHECK "
        "(hours > 0), PRIMARY KEY (empID, projID))` with foreign keys to `Employee(empID)` and "
        "`Project(projID)`, both using `ON DELETE CASCADE`."
    ),

    # ======================================================================
    # SQL SELECT (20 Legacy Questions)
    # ======================================================================
    "s1": (
        "Query `Student(sID, firstName, lastName, email, year)` for all students with `year >= 2` "
        "and a non-NULL `email` (must use `IS NOT NULL`). Return exactly 3 columns in order: "
        "(1) `firstName || ' ' || UPPER(lastName)` (using `||` and `UPPER()`), "
        "(2) the character length of that combined string using `LENGTH(...)`, and "
        "(3) `email`. Order results by `year DESC, lastName ASC`."
    ),
    "s6": (
        "Query `Grade(sID, mCode, grade)` to return distinct pairs of `(mCode, grade)` where "
        "`grade` is between `50` and `80` inclusive (use `BETWEEN`), `mCode` is in "
        "`('COMP1038', 'COMP1048')`, and `mCode` starts with `'COMP'` (use `LIKE`). "
        "Use `DISTINCT` and order by `mCode ASC, grade DESC`."
    ),
    "s16": (
        "Query `UniStudent(sID, sName, deptID, advisorID, credits)` to find every student who has "
        "`credits >= 90` OR who is in department `deptID = 1` with `credits >= 60`. "
        "Return exactly 3 columns in order: `sID`, `sName`, `credits`. "
        "Order by `credits DESC, sName ASC`."
    ),
    "s2": (
        "Using `LEFT JOIN` starting from `Student`, list every student (including students with no "
        "matching rows in `Grade`) together with their grade rows. Return exactly 5 columns in order: "
        "`sID`, `firstName`, `lastName`, `mCode`, `grade`. Order by `sID ASC, mCode ASC`."
    ),
    "s3": (
        "Join `Student(sID, sName)` and `Mark(sID, mCode, mark)` and group by student (`sID, sName`). "
        "Include only students who have at least 2 rows in `Mark` AND whose average mark is at least "
        "`50` (filter with `HAVING`). Return exactly 4 columns in order: `sName`, "
        "`ROUND(AVG(mark), 2)`, `MAX(mark) - MIN(mark)`, and `COUNT(*)`. Order by `sName ASC`."
    ),
    "s17": (
        "Using `LEFT JOIN` starting from `Department(deptID, deptName)` to "
        "`Instructor(iID, iName, deptID, salary)`, return each department's `deptName` and its "
        "instructor count (`COUNT(i.iID)` so empty departments report `0`). "
        "Return exactly 2 columns in order: `deptName`, `headcount`. "
        "Order by `headcount DESC, deptName ASC`."
    ),
    "s4": (
        "Query `Grade(sID, mCode, grade)` to return two unioned result sets (using `UNION`): "
        "first, every `mCode` and its `ROUND(AVG(grade), 2)` for modules where NO student scored "
        "below `40` (use a `NOT IN` or `NOT EXISTS` subquery); second, one summary row with literal "
        "`'Overall'` and `ROUND(AVG(grade), 2)` across all rows in `Grade`. Return exactly 2 columns; "
        "row order does not matter."
    ),
    "s7": (
        "Using `LEFT JOIN` from `Student` to `Grade` and then `Module`, list every student including "
        "those with no grades. Return exactly 5 columns in order: `sID`, `firstName`, `lastName`, "
        "module `title` (replaced with `'None'` when NULL using `IFNULL` or `COALESCE`), and `grade` "
        "(replaced with `0` when NULL using `IFNULL` or `COALESCE`). Order by `sID ASC, title ASC`."
    ),
    "s8": (
        "Query `Module(mCode, title, credits)` and `Grade(sID, mCode, grade)` to list modules that "
        "have at least one row in `Grade` (using `EXISTS`) AND have no row with `grade < 50` "
        "(using `NOT EXISTS`). Return exactly 2 columns in order: `mCode`, `title`. "
        "Order by `mCode ASC`."
    ),
    "s11": (
        "Query `Employee(eID, eName, managerID)` to find every employee who does NOT appear as any "
        "other employee's `managerID` (leaf employees with no subordinates). Note that `managerID` "
        "contains NULL. Return exactly 2 columns in order: `eID`, `eName`. Order by `eID ASC`."
    ),
    "s12": (
        "Using `LEFT JOIN` from `Artist(artistID, artistName)` to `Album(albumID, title, artistID)` "
        "and `Track(trackID, tName, albumID, genreID, bytes)`, return every artist's `artistName` "
        "and their count of distinct genres using `COUNT(DISTINCT genreID)` so artists with no albums "
        "or tracks report `0`. Return exactly 2 columns in order: `artistName`, `genreCount`. "
        "Order by `genreCount DESC, artistName ASC`."
    ),
    "s18": (
        "Join `UniStudent(sID, sName, deptID, advisorID, credits)` with "
        "`Department(deptID, deptName)` to list every student whose `advisorID IS NULL`. "
        "Return exactly 2 columns in order: `sName`, `deptName`. Order by `deptName ASC, sName ASC`."
    ),
    "s19": (
        "Query `Grade(sID, mCode, grade)` and classify each row into a band using `CASE WHEN`: "
        "`'First'` when `grade >= 70`, `'Merit'` when `grade >= 60`, `'Pass'` when `grade >= 40`, "
        "otherwise `'Fail'`. Group by band and return exactly 2 columns in order: `band` and "
        "`COUNT(*)` (only for bands present in the data). Order by `gradeCount DESC, band ASC`."
    ),
    "s5": (
        "Join `Seller(sID, sName)`, `Sale(sID, pID, quantity)`, and "
        "`Product(pID, pName, category, price)` to find the top 2 sellers by total sales revenue "
        "(`SUM(quantity * price)`). Group by seller (`sID, sName`), return exactly 3 columns in "
        "order: `sName`, total revenue (`SUM(quantity * price)`), and total units sold "
        "(`SUM(quantity)`). Order by total revenue DESC, `sName DESC`, and use `LIMIT 2`."
    ),
    "s9": (
        "Join `Customer(cID, cName)` and `Purchase(pID, cID, bCode, pItem, pCost)` to find, for each "
        "customer who has made at least one purchase, the brand code `bCode` on which they spent the "
        "highest total `SUM(pCost)` across all their purchases. Exclude customers with no purchases. "
        "Return exactly 3 columns in order: `cName`, `bCode`, and total spend for that brand. "
        "Order by `cName ASC`."
    ),
    "s10": (
        "Join `Student(sID, sName)`, `Mark(sID, mCode, mark)`, and `Module(mCode, mTitle, credits)` "
        "to find all students who have taken EVERY module in `Module` (use `HAVING COUNT(DISTINCT "
        "mCode) = (SELECT COUNT(*) FROM Module)`) AND have minimum mark `>= 40`. "
        "Return exactly 4 columns in order: `sName`, credit-weighted average "
        "`ROUND(SUM(mark * credits) * 1.0 / SUM(credits), 2)`, `MIN(mark)`, and `MAX(mark)`. "
        "Order by weighted average DESC, then `sName ASC`."
    ),
    "s13": (
        "Query `Playlist(playlistID, pName)`, `PlaylistTrack(playlistID, trackID)`, "
        "`Track(trackID, tName, albumID, genreID, bytes)`, and `Genre(genreID, gName)` to find all "
        "playlists that contain NO tracks whose genre name is `'Rock'` or `'Metal'` (empty playlists "
        "must also be included). Return exactly 2 columns in order: `playlistID`, `pName`. "
        "Order by `playlistID ASC`."
    ),
    "s14": (
        "Using `Customer(cID, cName, country)` and `Invoice(invID, cID, total)`: first compute each "
        "purchasing customer's average invoice total (`AVG(total)` grouped by customer; ignore "
        "customers with no invoices). Then group those customer averages by `country` and compute "
        "each country's `ROUND(AVG(custAvg), 2)`. Return exactly 2 columns in order: `country`, "
        "`avgCustomerMean`. Order by `avgCustomerMean DESC, country ASC`."
    ),
    "s15": (
        "Using `Album(albumID, title, artistID)` and `Track(trackID, tName, albumID, genreID, bytes)`, "
        "compute total track `bytes` per album (`SUM(bytes)`). Compare every pair of distinct albums "
        "where `album1 < album2` alphabetically and find the single pair with the smallest "
        "`ABS(size1 - size2)`. Return exactly 1 row with 3 columns in order: `album1`, `album2`, "
        "and `sizeDiff`. Break ties by `album1 ASC, album2 ASC`."
    ),
    "s20": (
        "Join `Genre(genreID, gName)` and `Track(trackID, tName, albumID, genreID, bytes)` to find "
        "the genre(s) whose average track size `AVG(bytes)` equals the maximum average track size "
        "across all genres (use a `HAVING` clause with a subquery computing `MAX(...)` so ties are "
        "preserved). Return exactly 2 columns in order: `gName`, `ROUND(AVG(bytes), 2)`. "
        "Order by `gName ASC`."
    ),

    # ======================================================================
    # SQL UPDATE / DELETE (8 Legacy Questions)
    # ======================================================================
    "d1": (
        "Execute an `UPDATE` statement on `Student(sID, firstName, lastName, email, year)` to set "
        "`firstName = 'Jonathan'` and `lastName = 'Creek'` for the single row where `sID = 1`. "
        "All other rows and columns in `Student` must remain unchanged."
    ),
    "d2": (
        "Execute a `DELETE FROM Grade` statement to remove all rows in `Grade(sID, mCode, grade)` "
        "where `sID = 3`. All other rows in `Grade` and all rows in `Student` must remain unchanged."
    ),
    "d3": (
        "Execute an `UPDATE Grade SET` statement to increase `grade` by `10` (`grade = grade + 10`) "
        "only for rows where `mCode = 'COMP1048'` AND `grade <= 90`. All other rows in `Grade` must "
        "remain unchanged."
    ),
    "d4": (
        "Execute an `UPDATE Product SET` statement using an `IN (...)` subquery to set "
        "`price = ROUND(price * 1.1, 2)` for every product whose total sold quantity across `Sale` "
        "(`SUM(quantity)` grouped by `pID`) is strictly greater than `50`. Do not modify `Sale` or "
        "any other products."
    ),
    "d6": (
        "Execute a single `UPDATE Grade SET` statement using `CASE WHEN` to adjust every row in "
        "`Grade`: add `5` if `grade < 40`, add `2` if `grade` is between `40` and `69` inclusive, "
        "and leave `grade >= 70` unchanged."
    ),
    "d5": (
        "With `PRAGMA foreign_keys = ON;`, execute a `DELETE FROM Student` statement using a "
        "`NOT IN` or `NOT EXISTS` subquery to remove every student who has NO rows in `Grade`. "
        "Students with at least one grade and all rows in `Grade` must remain unchanged."
    ),
    "d7": (
        "Execute a `DELETE FROM Sale` statement using a subquery to remove every row in `Sale` "
        "where `quantity < 10` AND the referenced product in `Product` has `category = 'Stationery'`. "
        "All other rows in `Sale` and all rows in `Product` must remain unchanged."
    ),
    "d8": (
        "Write two SQL statements executed in order: "
        "(1) `UPDATE Product` to set `price = ROUND(price * 1.15, 2)` for every product whose total "
        "revenue `SUM(Sale.quantity * Product.price)` exceeds `1000`; "
        "(2) `DELETE FROM Product` to remove every product whose `pID` never appears in `Sale`. "
        "All rows in `Sale` must remain unchanged."
    ),
}
