"""
COMP1048 Mock Exam App — Complete Question Bank (25 Questions)
  - HTML: 5 questions (100% coverage of W09 Lecture 13 + Past Exams)
  - Flask: 5 questions (W10 Lecture 14 + W11 Lecture 15 + Past Exams)
  - SQL CREATE: 5 questions
  - SQL SELECT: 5 questions
  - SQL UPDATE & DELETE: 5 questions
Total: 25 executable, auto-graded questions.
"""

HTML_COVERAGE = [
    {"topic": "Document Structure", "tags": "<!DOCTYPE html>, <html lang>, <head>, <meta charset='utf-8'>, <title>, <body>", "questions": "H1–H5"},
    {"topic": "Headings & Text", "tags": "<h1>, <h2>, <h3>, <p>, <br>, <b> / <strong>", "questions": "H1, H3, H5"},
    {"topic": "Lists & Nesting", "tags": "<ul>, <ol>, <li>, nested lists", "questions": "H1, H2, H5"},
    {"topic": "Hyperlinks", "tags": "<a href='...'>, external URLs, mailto:", "questions": "H1, H2, H5"},
    {"topic": "Images & Accessibility", "tags": "<img src alt width height>, clickable image <a><img></a>", "questions": "H2"},
    {"topic": "Tables", "tags": "<table border='1'>, <caption>, <thead>, <tbody>, <tfoot>, <tr>, <th>, <td>, colspan, rowspan", "questions": "H3"},
    {"topic": "Grouping & Global Attrs", "tags": "<div>, <span>, id, class", "questions": "H2, H5"},
    {"topic": "Forms & Labels", "tags": "<form action method='GET|POST'>, <label for>, <input type='text|password|number|submit' name id value placeholder>", "questions": "H4"},
    {"topic": "External CSS Link", "tags": "<link rel='stylesheet' href='styles.css'>", "questions": "H2"},
    {"topic": "Semantic HTML5", "tags": "<header>, <nav>, <section>, <article>, <aside>, <footer>", "questions": "H5"},
    {"topic": "Entities, Comments & Media", "tags": "&copy;, <!-- comment -->, <audio>/<video controls>", "questions": "H5"},
]

STUDENT_MODULE_GRADE_SEED = """
CREATE TABLE Student(
    sID INTEGER PRIMARY KEY,
    firstName VARCHAR(20) NOT NULL,
    lastName VARCHAR(20) NOT NULL,
    email VARCHAR(60),
    year INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE Module(
    mCode CHAR(8) PRIMARY KEY,
    title VARCHAR(30) NOT NULL,
    credits INTEGER NOT NULL
);
CREATE TABLE Grade(
    sID INTEGER NOT NULL,
    mCode CHAR(8) NOT NULL,
    grade INTEGER NOT NULL,
    PRIMARY KEY (sID, mCode),
    FOREIGN KEY (sID) REFERENCES Student(sID),
    FOREIGN KEY (mCode) REFERENCES Module(mCode)
);
INSERT INTO Student VALUES (1, 'John', 'Smith', 'john@unnc.edu.cn', 1);
INSERT INTO Student VALUES (2, 'Jane', 'Doe', 'jane@unnc.edu.cn', 2);
INSERT INTO Student VALUES (3, 'Mary', 'Jones', NULL, 2);
INSERT INTO Student VALUES (4, 'David', 'Brown', 'david@unnc.edu.cn', 3);
INSERT INTO Module VALUES ('COMP1036', 'Fundamentals', 20);
INSERT INTO Module VALUES ('COMP1048', 'Databases', 10);
INSERT INTO Module VALUES ('COMP1038', 'Programming', 20);
INSERT INTO Grade VALUES (1, 'COMP1036', 35);
INSERT INTO Grade VALUES (1, 'COMP1048', 50);
INSERT INTO Grade VALUES (2, 'COMP1048', 65);
INSERT INTO Grade VALUES (2, 'COMP1038', 70);
INSERT INTO Grade VALUES (3, 'COMP1036', 35);
INSERT INTO Grade VALUES (3, 'COMP1038', 65);
"""

SELLER_SALE_SEED = """
CREATE TABLE Seller (
    sID INTEGER PRIMARY KEY,
    sName VARCHAR(30) NOT NULL
);
CREATE TABLE Product (
    pID INTEGER PRIMARY KEY,
    pName VARCHAR(30) NOT NULL,
    category VARCHAR(20) NOT NULL,
    price REAL NOT NULL
);
CREATE TABLE Sale (
    sID INTEGER NOT NULL,
    pID INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    PRIMARY KEY (sID, pID),
    FOREIGN KEY (sID) REFERENCES Seller(sID),
    FOREIGN KEY (pID) REFERENCES Product(pID)
);
INSERT INTO Seller VALUES (1, 'Alan');
INSERT INTO Seller VALUES (2, 'Bob');
INSERT INTO Seller VALUES (3, 'Carl');
INSERT INTO Seller VALUES (4, 'Dana');
INSERT INTO Product VALUES (1, 'Desk', 'Furniture', 100.0);
INSERT INTO Product VALUES (2, 'Eraser', 'Stationery', 5.0);
INSERT INTO Product VALUES (3, 'Monitor', 'Electronics', 250.0);
INSERT INTO Sale VALUES (1, 1, 10);
INSERT INTO Sale VALUES (1, 3, 2);
INSERT INTO Sale VALUES (2, 2, 100);
INSERT INTO Sale VALUES (2, 3, 12);
INSERT INTO Sale VALUES (3, 1, 1);
INSERT INTO Sale VALUES (3, 2, 2);
INSERT INTO Sale VALUES (4, 3, 20);
"""

MARK_SEED = """
CREATE TABLE Student (
    sID INTEGER PRIMARY KEY,
    sName VARCHAR(30) NOT NULL
);
CREATE TABLE Module (
    mCode CHAR(8) PRIMARY KEY,
    mTitle VARCHAR(40) NOT NULL
);
CREATE TABLE Mark (
    sID INTEGER NOT NULL,
    mCode CHAR(8) NOT NULL,
    mark INTEGER NOT NULL,
    PRIMARY KEY (sID, mCode),
    FOREIGN KEY (sID) REFERENCES Student(sID),
    FOREIGN KEY (mCode) REFERENCES Module(mCode)
);
INSERT INTO Student VALUES (1, 'Tom');
INSERT INTO Student VALUES (2, 'John');
INSERT INTO Student VALUES (3, 'Mike');
INSERT INTO Student VALUES (4, 'Sara');
INSERT INTO Module VALUES ('DBI', 'Databases and Interfaces');
INSERT INTO Module VALUES ('PGA', 'Programming and Algorithms');
INSERT INTO Module VALUES ('MCS', 'Mathematics for CS');
INSERT INTO Mark VALUES (1, 'DBI', 30);
INSERT INTO Mark VALUES (1, 'PGA', 60);
INSERT INTO Mark VALUES (1, 'MCS', 80);
INSERT INTO Mark VALUES (2, 'DBI', 60);
INSERT INTO Mark VALUES (2, 'MCS', 45);
INSERT INTO Mark VALUES (3, 'DBI', 71);
INSERT INTO Mark VALUES (3, 'PGA', 35);
INSERT INTO Mark VALUES (3, 'MCS', 60);
INSERT INTO Mark VALUES (4, 'DBI', 90);
"""


QUESTIONS = [
    # ======================================================================
    # HTML (5 Questions)
    # ======================================================================
    {
        "id": "h1",
        "code": "H1",
        "category": "html",
        "difficulty": "Foundation",
        "filename": "sports.html",
        "title": "My Favourite Sports Page",
        "source": "2022-23 Past Exam Q1c + Lecture 13",
        "tags": ["DOCTYPE", "h1/h2", "p", "br", "b", "ul/ol/li", "a href"],
        "prompt": "Write a complete HTML5 document for a personal page with page title and main heading 'My Favourite Sports'. Include a short paragraph containing a line break and bold emphasis, at least two subheadings, one bulleted list (2+ items), one numbered list (2+ items), and an external link.",
        "requirements": [
            "Include <!DOCTYPE html>, <html lang='en'>, <head>, <meta charset='utf-8'>, <title>My Favourite Sports</title>, and <body>.",
            "Include a level-1 heading <h1> containing 'My Favourite Sports'.",
            "Include at least two <h2> subheadings.",
            "Include a <p> paragraph that uses a <br> line break and bold text (<b> or <strong>).",
            "Include an unordered list <ul> with at least 2 <li> items, and an ordered list <ol> with at least 2 <li> items.",
            "Include at least one external hyperlink <a href='https://...'> with visible link text.",
        ],
        "hint": "Remember to nest <br> inside <p>, and close all tags in reverse order of opening.",
        "solution": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>My Favourite Sports</title>
</head>
<body>
  <h1>My Favourite Sports</h1>
  <p>I enjoy <b>team sports</b>.<br>I play every weekend.</p>
  <h2>Ball Sports</h2>
  <ul>
    <li>Football</li>
    <li>Basketball</li>
  </ul>
  <h2>Top Teams</h2>
  <ol>
    <li>Swansea City</li>
    <li>UNNC FC</li>
  </ol>
  <p>Read more on <a href="https://www.bbc.co.uk/sport">BBC Sport</a>.</p>
</body>
</html>""",
    },
    {
        "id": "h2",
        "code": "H2",
        "category": "html",
        "difficulty": "Exam-style",
        "filename": "unnc.html",
        "title": "Clickable UNNC Campus Gallery",
        "source": "2024-25 Past Exam Section A Q3 + Lecture 13",
        "tags": ["link rel=stylesheet", "div id", "span class", "img alt/width/height", "clickable img", "ol + a", "mailto:"],
        "prompt": "Write a complete HTML5 document with page title 'Welcome to UNNC'. Link the external stylesheet 'styles.css'. Inside a container with id 'gallery', include a paragraph with an inline highlighted phrase (class 'highlight') and a clickable image ('unnc-clock-tower.jpg', with alternative text and dimensions) navigating to 'https://www.nottingham.edu.cn'. Below, include a numbered list of at least 3 campus links and a mailto contact link.",
        "requirements": [
            "Full HTML5 structure with lang='en', <meta charset='utf-8'>, and <title>Welcome to UNNC</title>.",
            "Link an external stylesheet in <head>: <link rel='stylesheet' href='styles.css'>.",
            "Create a <div id='gallery'> container.",
            "Include a <p> containing <span class='highlight'>...</span>.",
            "Inside <a href='https://www.nottingham.edu.cn'>, place <img src='unnc-clock-tower.jpg' alt='...' width='...' height='...'> with descriptive alt text.",
            "Add an ordered list <ol> with at least 3 <li> items containing campus hyperlinks (<a>).",
            "Include a contact link using the mailto: scheme.",
        ],
        "hint": "Wrap the <img> directly inside the <a> element so clicking the image navigates to UNNC's homepage.",
        "solution": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Welcome to UNNC</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <h1>Welcome to UNNC</h1>
  <div id="gallery">
    <p>Visit our <span class="highlight">iconic clock tower</span> below.</p>
    <a href="https://www.nottingham.edu.cn">
      <img src="unnc-clock-tower.jpg" alt="UNNC Clock Tower" width="400" height="300">
    </a>
  </div>
  <ol>
    <li><a href="https://nottingham.ac.uk">UNUK</a></li>
    <li><a href="https://nottingham.edu.cn">UNNC</a></li>
    <li><a href="https://nottingham.edu.my">UNNM</a></li>
  </ol>
  <p>Contact: <a href="mailto:info@nottingham.edu.cn">info@nottingham.edu.cn</a></p>
</body>
</html>""",
    },
    {
        "id": "h3",
        "code": "H3",
        "category": "html",
        "difficulty": "Exam-style",
        "filename": "schedule.html",
        "title": "Module Schedule Table",
        "source": "Lecture 13 Slides 18-19 (Tables)",
        "tags": ["table border", "caption", "thead/tbody/tfoot", "th/td", "colspan", "rowspan"],
        "prompt": "Write a complete HTML5 document with page title 'DBI Class Schedule'. Display a bordered data table (border '1') with a descriptive caption, separate header (3+ columns), body, and footer sections. In the table body, demonstrate merging cells both horizontally (2 columns) and vertically (2 rows), with bold text inside at least one merged cell.",
        "requirements": [
            "Full HTML5 document with <title>DBI Class Schedule</title>.",
            "A <table border='1'> with a non-empty <caption>.",
            "Divide the table into <thead>, <tbody>, and <tfoot> sections.",
            "<thead> must contain at least 3 <th> header cells (e.g., Week, Day, Topic).",
            "<tbody> must use BOTH colspan='2' and rowspan='2' on data cells (<td>).",
            "Use bold (<b> or <strong>) inside at least one merged cell (colspan='2' or rowspan='2').",
            "<tfoot> must contain at least one <tr> with <td> cell(s).",
        ],
        "hint": "Remember that when a cell has rowspan='2', the following row needs one fewer <td> cell.",
        "solution": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>DBI Class Schedule</title>
</head>
<body>
  <table border="1">
    <caption>DBI Class Schedule</caption>
    <thead>
      <tr>
        <th>Week</th>
        <th>Day</th>
        <th>Topic</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td rowspan="2"><b>1</b></td>
        <td>Monday</td>
        <td>Introduction to Databases</td>
      </tr>
      <tr>
        <td>Wednesday</td>
        <td>Relational Model</td>
      </tr>
      <tr>
        <td>2</td>
        <td colspan="2"><b>Holiday</b></td>
      </tr>
    </tbody>
    <tfoot>
      <tr>
        <td>Updated</td>
        <td colspan="2">Autumn Semester</td>
      </tr>
    </tfoot>
  </table>
</body>
</html>""",
    },
    {
        "id": "h4",
        "code": "H4",
        "category": "html",
        "difficulty": "Hard",
        "filename": "register.html",
        "title": "Accessible Registration & Search Forms",
        "source": "Lecture 13 Slides 21-23 + Past Exams Q1d",
        "tags": ["form POST/GET", "label for", "text/password/number/submit", "id/name/placeholder/value"],
        "prompt": "Write a complete HTML5 document with page title 'Student Registration'. Include a POST form submitting to '/register' with properly labelled text, password, and number fields (each with id, name, matching label; at least one placeholder) plus a submit button. Also include a GET search form submitting to '/search' with a field named 'q'.",
        "requirements": [
            "Full HTML5 document with <title>Student Registration</title>.",
            "First form: <form action='/register' method='POST'>.",
            "Registration form must include inputs of type 'text', 'password', 'number', and 'submit'.",
            "Every non-submit input must have a unique id, a non-empty name, and a matching <label for='...'>.",
            "At least one non-submit input must have a placeholder attribute; submit input must have a value attribute.",
            "Second form: <form action='/search' method='GET'> containing an <input> with name='q'.",
        ],
        "hint": "The for attribute of <label> must match the id attribute of its <input> (not the name attribute).",
        "solution": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Student Registration</title>
</head>
<body>
  <h1>Student Registration</h1>
  <form action="/register" method="POST">
    <label for="username">Username:</label><br>
    <input type="text" id="username" name="username" placeholder="Enter username"><br>
    <label for="password">Password:</label><br>
    <input type="password" id="password" name="password" placeholder="Enter password"><br>
    <label for="age">Age:</label><br>
    <input type="number" id="age" name="age" placeholder="18"><br>
    <input type="submit" value="Register">
  </form>
  <h2>Search Modules</h2>
  <form action="/search" method="GET">
    <label for="query">Keyword:</label>
    <input type="text" id="query" name="q" placeholder="Search...">
    <input type="submit" value="Search">
  </form>
</body>
</html>""",
    },
    {
        "id": "h5",
        "code": "H5",
        "category": "html",
        "difficulty": "Boss",
        "filename": "portal.html",
        "title": "Semantic HTML5 Course Portal",
        "source": "Lecture 13 Slides 6 & 24 (Semantic HTML5 + Multimedia)",
        "tags": ["header", "nav", "section", "article", "aside", "footer", "nested list", "audio/video", "&copy;", "comment"],
        "prompt": "Write a complete HTML5 document with page title 'COMP1048 Course Portal'. Structure the page with standard semantic landmarks (header, navigation with a nested list, section, article, aside, and footer with a copyright symbol), headings of levels 1 to 3, a classed block container and an identified inline container, an audio or video player with controls, and at least one comment.",
        "requirements": [
            "Full HTML5 document with <title>COMP1048 Course Portal</title>.",
            "Include all six semantic elements: <header>, <nav>, <section>, <article>, <aside>, <footer>.",
            "Inside <nav>, include a nested list (a <ul> or <ol> inside an <li>).",
            "Use heading levels <h1>, <h2>, and <h3>.",
            "Include a <div> with a class attribute and a <span> with an id attribute.",
            "Include an HTML5 <audio controls> or <video controls> element.",
            "Include a copyright symbol (&copy;) inside <footer> and at least one HTML comment <!-- ... -->.",
        ],
        "hint": "Keep <nav> clean with nested <ul> inside a parent <li>, and put &copy; 2027 COMP1048 in <footer>.",
        "solution": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>COMP1048 Course Portal</title>
</head>
<body>
  <!-- Semantic layout for COMP1048 -->
  <header>
    <h1>COMP1048 Course Portal</h1>
  </header>
  <nav>
    <ul>
      <li><a href="index.html">Home</a></li>
      <li>Weeks
        <ul>
          <li><a href="week9.html">Week 9: HTML</a></li>
          <li><a href="week10.html">Week 10: Flask</a></li>
        </ul>
      </li>
    </ul>
  </nav>
  <section>
    <h2>Latest Lecture</h2>
    <article>
      <h3>HTML5 Semantics</h3>
      <div class="summary">
        <p>Learn about <span id="key-term">semantic tags</span> and accessibility.</p>
      </div>
      <audio controls src="lecture9.mp3">Your browser does not support audio.</audio>
    </article>
  </section>
  <aside>
    <h3>Quick Links</h3>
    <p><a href="https://validator.w3.org/">W3C Validator</a></p>
  </aside>
  <footer>
    <p>&copy; 2027 COMP1048 Databases and Interfaces</p>
  </footer>
</body>
</html>""",
    },

    # ======================================================================
    # Flask (5 Questions)
    # ======================================================================
    {
        "id": "f1",
        "code": "F1",
        "category": "flask",
        "difficulty": "Foundation",
        "filename": "app.py",
        "title": "Team Name Form Handler",
        "source": "2022-23 Past Exam Q1d",
        "tags": ["@app.route", "methods=['POST']", "request.form.get", "validation"],
        "prompt": "Write a complete Flask app (instance named `app`) with a POST-only route `/add_new_team` reading form field `team_name` (ignoring leading/trailing whitespace). If missing or blank, return: \"You must give a team name!\". Otherwise return: \"Your team's name is: <name>\". Guard `app.run()` so importing the module does not block.",
        "requirements": [
            "Route `/add_new_team` must accept POST only (GET should return 405).",
            "Retrieve `team_name` using `request.form.get('team_name', '')` and `.strip()` whitespace.",
            "If `team_name` is missing, empty, or whitespace-only, return: \"You must give a team name!\"",
            "Otherwise, return: \"Your team's name is: <name>\" (note the exact spacing and colon).",
            "Do NOT call `app.run()` at top level (wrap it in `if __name__ == '__main__':`).",
        ],
        "hint": "Always guard `app.run()` with `if __name__ == '__main__':` so importing `app` in tests doesn't block.",
        "solution": """from flask import Flask, request

app = Flask(__name__)

@app.route("/add_new_team", methods=["POST"])
def add_new_team():
    team_name = request.form.get("team_name", "").strip()
    if not team_name:
        return "You must give a team name!"
    return f"Your team's name is: {team_name}"

if __name__ == "__main__":
    app.run(debug=True)""",
    },
    {
        "id": "f2",
        "code": "F2",
        "category": "flask",
        "difficulty": "Exam-style",
        "filename": "app.py",
        "title": "Age Verification & Greeting",
        "source": "2023-24 Past Exam Q1d (extended)",
        "tags": ["POST form", "type conversion", "try/except ValueError", "HTTP 400"],
        "prompt": "Write a complete Flask app with a POST-only route `/process_form` reading `user_name` and `user_age`. Return: \"How old are you?\" if both are empty; \"Invalid age!\" with status 400 if age is not a valid integer; \"You must be over 18!\" if age < 18; \"Hello <name>\" if name is provided and age >= 18; or \"Hello there!\" if name is empty and age >= 18.",
        "requirements": [
            "If BOTH `user_name` and `user_age` are empty (after stripping), return \"How old are you?\" (200).",
            "Convert `user_age` to `int`; if conversion fails (non-numeric or empty when name is given), return \"Invalid age!\" with HTTP status 400.",
            "If age < 18, return \"You must be over 18!\" (200).",
            "If name is non-empty and age >= 18, return \"Hello <name>\" (200).",
            "If name is empty and age >= 18, return \"Hello there!\" (200).",
        ],
        "hint": "Check `if not name and not age_str:` first before calling `int(age_str)`.",
        "solution": """from flask import Flask, request

app = Flask(__name__)

@app.route("/process_form", methods=["POST"])
def process_form():
    name = request.form.get("user_name", "").strip()
    age_str = request.form.get("user_age", "").strip()

    if not name and not age_str:
        return "How old are you?"

    try:
        age = int(age_str)
    except ValueError:
        return "Invalid age!", 400

    if age < 18:
        return "You must be over 18!"
    if name:
        return f"Hello {name}"
    return "Hello there!"

if __name__ == "__main__":
    app.run(debug=True)""",
    },
    {
        "id": "f3",
        "code": "F3",
        "category": "flask",
        "difficulty": "Exam-style",
        "filename": "app.py",
        "title": "Dynamic URLs, Query Params, Redirect & Abort",
        "source": "W10 Lecture 14 Slides 16-23",
        "tags": ["<name>", "<int:x>", "request.args", "redirect", "url_for", "abort"],
        "prompt": "Write a complete Flask app with these endpoints: GET `/` returns \"Home Page\"; GET `/greet/<name>` returns \"Hello John!\" for John or \"Hello Stranger!\" otherwise; GET `/square/<int:x>` returns the squared value as text; GET `/search` reads query parameter `q` (returning 400 if missing/blank, else \"Results for: <q>\"); GET `/go-home` redirects to `/`; GET `/item/<int:item_id>` returns 404 when `item_id` is 0, else \"Item <item_id>\".",
        "requirements": [
            "`GET /` returns \"Home Page\".",
            "`GET /greet/<name>` returns \"Hello John!\" if name is \"John\", otherwise \"Hello Stranger!\".",
            "`GET /square/<int:x>` returns `str(x * x)` (non-int paths automatically 404).",
            "`GET /search` reads query parameter `q` using `request.args.get('q', '').strip()`; if missing/empty call `abort(400)`, else return `f\"Results for: {q}\"`.",
            "`GET /go-home` returns `redirect(url_for('home'))` pointing to the `/` endpoint.",
            "`GET /item/<int:item_id>` calls `abort(404)` when `item_id == 0`, else returns `f\"Item {item_id}\"`.",
        ],
        "hint": "Import `redirect`, `url_for`, `abort`, and `request` from `flask`.",
        "solution": """from flask import Flask, request, redirect, url_for, abort

app = Flask(__name__)

@app.route("/")
def home():
    return "Home Page"

@app.route("/greet/<name>")
def greet(name):
    if name == "John":
        return "Hello John!"
    return "Hello Stranger!"

@app.route("/square/<int:x>")
def square(x):
    return str(x * x)

@app.route("/search")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        abort(400)
    return f"Results for: {q}"

@app.route("/go-home")
def go_home():
    return redirect(url_for("home"))

@app.route("/item/<int:item_id>")
def item(item_id):
    if item_id == 0:
        abort(404)
    return f"Item {item_id}"

if __name__ == "__main__":
    app.run(debug=True)""",
    },
    {
        "id": "f4",
        "code": "F4",
        "category": "flask",
        "difficulty": "Hard",
        "filename": "app.py",
        "title": "Enrolment Checker with SQLite & SQLi Protection",
        "source": "2024-25 Past Exam Section A Q4 + W11 Lecture 15",
        "tags": ["sqlite3", "row_factory", "parameterized ?", "SQL injection", "close()"],
        "prompt": "Write a complete Flask + sqlite3 app with a POST-only route `/enrolled` reading `sid` and `mcode`. If either is missing/blank, return \"Student ID and Module code must be provided.\". Query `students.db` safely (protecting against SQL injection) and return \"Student is enrolled.\" or \"Student not enrolled.\". Ensure the database connection is always closed.",
        "schema": """-- Database: students.db (in same directory)
CREATE TABLE Enrolment (
    ID INTEGER PRIMARY KEY,
    studentID TEXT NOT NULL,
    moduleCode TEXT NOT NULL
);""",
        "requirements": [
            "Route `/enrolled` accepts POST only (GET returns 405).",
            "Read `sid` and `mcode` from `request.form.get(..., '').strip()`.",
            "If either is empty/missing, return: \"Student ID and Module code must be provided.\"",
            "Connect to `students.db`, set `conn.row_factory = sqlite3.Row`, and query `Enrolment` using a parameterized query (`?` placeholders — NEVER f-strings!).",
            "Close the database connection in a `finally:` block.",
            "Return \"Student is enrolled.\" if a matching row exists, otherwise \"Student not enrolled.\"",
        ],
        "hint": "Use `cur.execute('SELECT 1 FROM Enrolment WHERE studentID = ? AND moduleCode = ?', (sid, mcode))` and `cur.fetchone()`.",
        "solution": """from flask import Flask, request
import sqlite3

app = Flask(__name__)

@app.route("/enrolled", methods=["POST"])
def enrolled():
    sid = request.form.get("sid", "").strip()
    mcode = request.form.get("mcode", "").strip()

    if not sid or not mcode:
        return "Student ID and Module code must be provided."

    conn = None
    try:
        conn = sqlite3.connect("students.db")
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM Enrolment WHERE studentID = ? AND moduleCode = ?",
            (sid, mcode),
        )
        row = cur.fetchone()
    finally:
        if conn:
            conn.close()

    if row is not None:
        return "Student is enrolled."
    return "Student not enrolled."

if __name__ == "__main__":
    app.run(debug=True)""",
    },
    {
        "id": "f5",
        "code": "F5",
        "category": "flask",
        "difficulty": "Boss",
        "filename": "app.py",
        "title": "Mini Module Manager (SQLite + Jinja + flash)",
        "source": "W10 Lecture 14 + W11 Lecture 15",
        "tags": ["render_template", "flash", "secret_key", "INSERT", "IntegrityError", "abort(404)"],
        "prompt": "Write a complete Flask + sqlite3 app connected to `courses.db`: GET `/` lists all modules ordered by `mCode` using `modules.html` (variable `modules`); POST `/add` accepts `mcode`, `title`, `credits` (positive int), inserts safely, handles duplicates without 500 errors, flashes feedback, and redirects to `/`; GET `/module/<mcode>` renders `detail.html` (variable `module`) or returns 404 if not found.",
        "schema": """-- Database: courses.db
CREATE TABLE Module (
    mCode TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    credits INTEGER NOT NULL
);

-- Pre-created templates in templates/:
--   modules.html  (expects variable `modules` = rows with mCode, title, credits; displays get_flashed_messages())
--   detail.html   (expects variable `module` = single row with mCode, title, credits)""",
        "requirements": [
            "Set `app.secret_key` so `flash()` works.",
            "`GET /` queries `SELECT * FROM Module ORDER BY mCode` using `sqlite3.Row` and renders `modules.html` with `modules=rows`.",
            "`POST /add` reads `mcode`, `title`, `credits`. Reject empty fields or non-positive integer credits (flash an error and redirect to `url_for('index')`).",
            "On valid `POST /add`, insert using `?` placeholders, commit, flash a success message, and redirect to `/`. Catch `sqlite3.IntegrityError` for duplicate `mCode` and flash an error instead of crashing.",
            "`GET /module/<mcode>` fetches one module; if not found call `abort(404)`, else render `detail.html` with `module=row`.",
        ],
        "hint": "Always close the connection in `finally:` and remember `conn.commit()` after `INSERT`.",
        "solution": """from flask import Flask, render_template, request, redirect, url_for, flash, abort
import sqlite3

app = Flask(__name__)
app.secret_key = "comp1048-mock-secret"

def get_db():
    conn = sqlite3.connect("courses.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    conn = get_db()
    try:
        rows = conn.execute("SELECT * FROM Module ORDER BY mCode").fetchall()
    finally:
        conn.close()
    return render_template("modules.html", modules=rows)

@app.route("/add", methods=["POST"])
def add():
    mcode = request.form.get("mcode", "").strip()
    title = request.form.get("title", "").strip()
    credits_str = request.form.get("credits", "").strip()

    if not mcode or not title or not credits_str:
        flash("All fields are required.")
        return redirect(url_for("index"))

    try:
        credits = int(credits_str)
        if credits <= 0:
            raise ValueError("must be positive")
    except ValueError:
        flash("Credits must be a positive integer.")
        return redirect(url_for("index"))

    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO Module (mCode, title, credits) VALUES (?, ?, ?)",
            (mcode, title, credits),
        )
        conn.commit()
        flash(f"Added module {mcode}.")
    except sqlite3.IntegrityError:
        flash(f"Module {mcode} already exists.")
    finally:
        conn.close()
    return redirect(url_for("index"))

@app.route("/module/<mcode>")
def detail(mcode):
    conn = get_db()
    try:
        row = conn.execute("SELECT * FROM Module WHERE mCode = ?", (mcode,)).fetchone()
    finally:
        conn.close()
    if row is None:
        abort(404)
    return render_template("detail.html", module=row)

if __name__ == "__main__":
    app.run(debug=True)""",
    },

    # ======================================================================
    # SQL: CREATE (5 Questions)
    # ======================================================================
    {
        "id": "c1",
        "code": "C1",
        "category": "sql-create",
        "difficulty": "Foundation",
        "filename": "student.sql",
        "title": "Student Table with Constraints & Default",
        "source": "W05 Lecture 07 Slides 12-16",
        "tags": ["CREATE TABLE", "PRIMARY KEY", "NOT NULL", "UNIQUE", "DEFAULT"],
        "prompt": "Write SQLite DDL to create the `Student` table with proper data types and column constraints.",
        "requirements": [
            "Table name: `Student`.",
            "`sID`: INTEGER, PRIMARY KEY.",
            "`sName`: VARCHAR(50), NOT NULL.",
            "`sEmail`: VARCHAR(100), UNIQUE, NOT NULL.",
            "`sAddress`: VARCHAR(255), optional (nullable).",
            "`sYear`: INTEGER, NOT NULL, DEFAULT 1.",
        ],
        "hint": "Don't forget the semicolon `;` at the end and no trailing comma after the last column.",
        "solution": """CREATE TABLE Student (
    sID INTEGER PRIMARY KEY,
    sName VARCHAR(50) NOT NULL,
    sEmail VARCHAR(100) UNIQUE NOT NULL,
    sAddress VARCHAR(255),
    sYear INTEGER NOT NULL DEFAULT 1
);""",
    },
    {
        "id": "c2",
        "code": "C2",
        "category": "sql-create",
        "difficulty": "Exam-style",
        "filename": "department.sql",
        "title": "Department & Employee (1:M + SET NULL)",
        "source": "W05 Lecture 07 Slides 25-28",
        "tags": ["FOREIGN KEY", "ON DELETE SET NULL", "CHECK", "UNIQUE"],
        "prompt": "Create two tables modeling a one-to-many relationship between `Department` and `Employee`, ensuring positive salaries and `ON DELETE SET NULL` referential integrity.",
        "requirements": [
            "`Department(dID INTEGER PRIMARY KEY, dName VARCHAR(50) NOT NULL UNIQUE)`.",
            "`Employee(eID INTEGER PRIMARY KEY, eName VARCHAR(50) NOT NULL, salary REAL NOT NULL CHECK (salary > 0), dID INTEGER)`.",
            "Foreign key: `Employee.dID` references `Department(dID)` with `ON DELETE SET NULL`.",
            "Enable `PRAGMA foreign_keys = ON;` at the top.",
        ],
        "hint": "Make sure `Employee.dID` does NOT have `NOT NULL` because `ON DELETE SET NULL` needs to set it to NULL.",
        "solution": """PRAGMA foreign_keys = ON;

CREATE TABLE Department (
    dID INTEGER PRIMARY KEY,
    dName VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE Employee (
    eID INTEGER PRIMARY KEY,
    eName VARCHAR(50) NOT NULL,
    salary REAL NOT NULL CHECK (salary > 0),
    dID INTEGER,
    CONSTRAINT fk_emp_dept
        FOREIGN KEY (dID) REFERENCES Department(dID)
        ON DELETE SET NULL
);""",
    },
    {
        "id": "c3",
        "code": "C3",
        "category": "sql-create",
        "difficulty": "Exam-style",
        "filename": "enrolment.sql",
        "title": "Student-Module-Enrolment (M:M + CASCADE)",
        "source": "W05 Lecture 07 Slides 22-28",
        "tags": ["composite PK", "named FK", "ON UPDATE/DELETE CASCADE", "DEFAULT", "CHECK"],
        "prompt": "Implement the classic Student–Module–Enrolment many-to-many schema using a junction table with a composite primary key and cascading foreign keys.",
        "requirements": [
            "`Student(sID INTEGER PRIMARY KEY, sName VARCHAR(50) NOT NULL)`.",
            "`Module(mCode CHAR(8) PRIMARY KEY, title VARCHAR(100) NOT NULL, credits INTEGER NOT NULL DEFAULT 10)`.",
            "`Enrolment(sID INTEGER NOT NULL, mCode CHAR(8) NOT NULL, grade INTEGER CHECK (grade BETWEEN 0 AND 100))`.",
            "Composite `PRIMARY KEY (sID, mCode)` on `Enrolment`.",
            "Foreign keys on `Enrolment.sID` → `Student(sID)` and `Enrolment.mCode` → `Module(mCode)`, both with `ON UPDATE CASCADE ON DELETE CASCADE`.",
        ],
        "hint": "Create `Student` and `Module` BEFORE `Enrolment` so the referenced tables exist.",
        "solution": """PRAGMA foreign_keys = ON;

CREATE TABLE Student (
    sID INTEGER PRIMARY KEY,
    sName VARCHAR(50) NOT NULL
);

CREATE TABLE Module (
    mCode CHAR(8) PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    credits INTEGER NOT NULL DEFAULT 10
);

CREATE TABLE Enrolment (
    sID INTEGER NOT NULL,
    mCode CHAR(8) NOT NULL,
    grade INTEGER CHECK (grade BETWEEN 0 AND 100),
    PRIMARY KEY (sID, mCode),
    CONSTRAINT en_fk1
        FOREIGN KEY (sID) REFERENCES Student(sID)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT en_fk2
        FOREIGN KEY (mCode) REFERENCES Module(mCode)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);""",
    },
    {
        "id": "c4",
        "code": "C4",
        "category": "sql-create",
        "difficulty": "Hard",
        "filename": "conference.sql",
        "title": "Conference Paper & Review Schema",
        "source": "2022-23 Past Exam Q3b",
        "tags": ["M:M junction", "composite PK", "CHECK IN", "UNIQUE", "FK constraints"],
        "prompt": "Translate the CS conference ERD into SQLite DDL with participants, papers, authorship (M:M), and reviews restricting decisions to `'positive'` or `'negative'`.",
        "requirements": [
            "`Participant(pID INTEGER PRIMARY KEY, pName VARCHAR(60) NOT NULL, email VARCHAR(100) NOT NULL UNIQUE)`.",
            "`Paper(paperID INTEGER PRIMARY KEY, title VARCHAR(150) NOT NULL)`.",
            "`Authorship(paperID INTEGER NOT NULL, pID INTEGER NOT NULL)` with composite PK and FKs to `Paper(paperID)` and `Participant(pID)`.",
            "`Review(paperID INTEGER NOT NULL, reviewerID INTEGER NOT NULL, decision VARCHAR(10) NOT NULL CHECK (decision IN ('positive', 'negative')))` with composite PK and FKs to `Paper(paperID)` and `Participant(pID)`.",
        ],
        "hint": "Use `CHECK (decision IN ('positive', 'negative'))` to enforce the allowed review values.",
        "solution": """PRAGMA foreign_keys = ON;

CREATE TABLE Participant (
    pID INTEGER PRIMARY KEY,
    pName VARCHAR(60) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE Paper (
    paperID INTEGER PRIMARY KEY,
    title VARCHAR(150) NOT NULL
);

CREATE TABLE Authorship (
    paperID INTEGER NOT NULL,
    pID INTEGER NOT NULL,
    PRIMARY KEY (paperID, pID),
    CONSTRAINT auth_fk_paper
        FOREIGN KEY (paperID) REFERENCES Paper(paperID)
        ON DELETE CASCADE,
    CONSTRAINT auth_fk_part
        FOREIGN KEY (pID) REFERENCES Participant(pID)
        ON DELETE CASCADE
);

CREATE TABLE Review (
    paperID INTEGER NOT NULL,
    reviewerID INTEGER NOT NULL,
    decision VARCHAR(10) NOT NULL CHECK (decision IN ('positive', 'negative')),
    PRIMARY KEY (paperID, reviewerID),
    CONSTRAINT rev_fk_paper
        FOREIGN KEY (paperID) REFERENCES Paper(paperID)
        ON DELETE CASCADE,
    CONSTRAINT rev_fk_part
        FOREIGN KEY (reviewerID) REFERENCES Participant(pID)
        ON DELETE RESTRICT
);""",
    },
    {
        "id": "c5",
        "code": "C5",
        "category": "sql-create",
        "difficulty": "Boss",
        "filename": "olympics.sql",
        "title": "Olympic Games Schema + Drop Order",
        "source": "2024-25 Past Exam Section C Q2",
        "tags": ["DROP TABLE IF EXISTS", "multi-table FK", "UNIQUE(eventID, rank)", "CHECK IN (1,2,3)"],
        "prompt": "Write a complete SQLite script that safely drops any existing Olympic tables in dependency order, enables foreign keys, and creates `Sport`, `Event`, `Nation`, `Athlete`, and `Competition` with strict medal constraints.",
        "requirements": [
            "Start with `PRAGMA foreign_keys = ON;` and `DROP TABLE IF EXISTS` for all 5 tables in child-before-parent order.",
            "`Sport(sportID INTEGER PRIMARY KEY, sportName VARCHAR(50) NOT NULL UNIQUE)`.",
            "`Event(eventID INTEGER PRIMARY KEY, eventName VARCHAR(80) NOT NULL, sportID INTEGER NOT NULL)` referencing `Sport(sportID)`.",
            "`Nation(nationCode CHAR(3) PRIMARY KEY, nationName VARCHAR(60) NOT NULL UNIQUE)`.",
            "`Athlete(athleteID INTEGER PRIMARY KEY, name VARCHAR(60) NOT NULL, gender CHAR(1) NOT NULL CHECK (gender IN ('M', 'F')), birthDate TEXT, nationCode CHAR(3) NOT NULL)` referencing `Nation(nationCode)`.",
            "`Competition(eventID INTEGER NOT NULL, athleteID INTEGER NOT NULL, rank INTEGER NOT NULL CHECK (rank IN (1, 2, 3)), PRIMARY KEY (eventID, athleteID), UNIQUE (eventID, rank))` with FKs to `Event` and `Athlete`.",
        ],
        "hint": "Notice `UNIQUE (eventID, rank)` prevents two athletes from sharing the same gold/silver/bronze medal in one event.",
        "solution": """PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Competition;
DROP TABLE IF EXISTS Athlete;
DROP TABLE IF EXISTS Event;
DROP TABLE IF EXISTS Nation;
DROP TABLE IF EXISTS Sport;

CREATE TABLE Sport (
    sportID INTEGER PRIMARY KEY,
    sportName VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE Event (
    eventID INTEGER PRIMARY KEY,
    eventName VARCHAR(80) NOT NULL,
    sportID INTEGER NOT NULL,
    FOREIGN KEY (sportID) REFERENCES Sport(sportID)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE Nation (
    nationCode CHAR(3) PRIMARY KEY,
    nationName VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE Athlete (
    athleteID INTEGER PRIMARY KEY,
    name VARCHAR(60) NOT NULL,
    gender CHAR(1) NOT NULL CHECK (gender IN ('M', 'F')),
    birthDate TEXT,
    nationCode CHAR(3) NOT NULL,
    FOREIGN KEY (nationCode) REFERENCES Nation(nationCode)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE Competition (
    eventID INTEGER NOT NULL,
    athleteID INTEGER NOT NULL,
    rank INTEGER NOT NULL CHECK (rank IN (1, 2, 3)),
    PRIMARY KEY (eventID, athleteID),
    UNIQUE (eventID, rank),
    FOREIGN KEY (eventID) REFERENCES Event(eventID)
        ON DELETE CASCADE,
    FOREIGN KEY (athleteID) REFERENCES Athlete(athleteID)
        ON DELETE CASCADE
);""",
    },

    # ======================================================================
    # SQL: SELECT (5 Questions)
    # ======================================================================
    {
        "id": "s1",
        "code": "S1",
        "category": "sql-select",
        "difficulty": "Foundation",
        "filename": "query_students.sql",
        "title": "Filtering, String Functions & NULL Check",
        "source": "W06 Lecture 09 Slides 18-27",
        "tags": ["WHERE", "IS NOT NULL", "||", "UPPER", "LENGTH", "ORDER BY"],
        "prompt": "Select all students in year 2 or higher whose `email` is NOT NULL. Return 3 columns: formatted full name (`firstName || ' ' || UPPER(lastName)`), character length of that full name, and `email`. Sort by `year DESC, lastName ASC`.",
        "schema": "Student(sID, firstName, lastName, email, year)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": """SELECT
    firstName || ' ' || UPPER(lastName) AS 'Full Name',
    LENGTH(firstName || ' ' || UPPER(lastName)) AS 'Length',
    email
FROM Student
WHERE year >= 2 AND email IS NOT NULL
ORDER BY year DESC, lastName ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses IS NOT NULL", r"IS\s+NOT\s+NULL"),
            ("Uses string concatenation ||", r"\|\|"),
            ("Uses UPPER()", r"UPPER\s*\("),
        ],
        "requirements": [
            "Filter `year >= 2` and `email IS NOT NULL` (do NOT use `!= NULL`).",
            "Return 3 columns: `firstName || ' ' || UPPER(lastName)`, `LENGTH(...)`, and `email`.",
            "Order by `year DESC, lastName ASC`.",
        ],
        "hint": "In SQLite, `||` concatenates strings and `LENGTH()` counts characters including the space.",
        "solution": """SELECT
    firstName || ' ' || UPPER(lastName) AS 'Full Name',
    LENGTH(firstName || ' ' || UPPER(lastName)) AS 'Length',
    email
FROM Student
WHERE year >= 2 AND email IS NOT NULL
ORDER BY year DESC, lastName ASC;""",
    },
    {
        "id": "s2",
        "code": "S2",
        "category": "sql-select",
        "difficulty": "Exam-style",
        "filename": "query_left_join.sql",
        "title": "All Students Including Unenrolled (LEFT JOIN)",
        "source": "W07 Lecture 10 Slides 16-18",
        "tags": ["LEFT JOIN", "multi-table", "NULL", "ORDER BY"],
        "prompt": "List ALL students — including students who have NO grades recorded yet — showing `sID`, `firstName`, `lastName`, `mCode`, and `grade`. Order by `sID ASC, mCode ASC`.",
        "schema": "Student(sID, firstName, lastName, email, year)\nGrade(sID, mCode, grade)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": """SELECT s.sID, s.firstName, s.lastName, g.mCode, g.grade
FROM Student AS s
LEFT JOIN Grade AS g ON s.sID = g.sID
ORDER BY s.sID ASC, g.mCode ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses LEFT JOIN", r"LEFT\s+(OUTER\s+)?JOIN"),
        ],
        "requirements": [
            "Use `LEFT JOIN` starting from `Student` so David Brown (sID 4) appears with NULL `mCode` and NULL `grade`.",
            "Return 5 columns: `sID`, `firstName`, `lastName`, `mCode`, `grade`.",
            "Order by `sID ASC, mCode ASC`.",
        ],
        "hint": "An `INNER JOIN` would drop David Brown; use `LEFT JOIN` instead.",
        "solution": """SELECT s.sID, s.firstName, s.lastName, g.mCode, g.grade
FROM Student AS s
LEFT JOIN Grade AS g ON s.sID = g.sID
ORDER BY s.sID ASC, g.mCode ASC;""",
    },
    {
        "id": "s3",
        "code": "S3",
        "category": "sql-select",
        "difficulty": "Exam-style",
        "filename": "query_group_having.sql",
        "title": "Student Average, Range & Count",
        "source": "2022-23 Past Exam Q2c + W06 Lecture 09",
        "tags": ["JOIN", "GROUP BY", "HAVING", "ROUND", "AVG", "MAX - MIN", "COUNT"],
        "prompt": "Using `Student` and `Mark`, return each student's `sName`, rounded average mark (`ROUND(AVG(mark), 2)`), range of marks (`MAX(mark) - MIN(mark)`), and number of modules taken (`COUNT(*)`). Only include students who took at least 2 modules AND have an average mark >= 50. Order by `sName ASC`.",
        "schema": "Student(sID, sName)\nMark(sID, mCode, mark)",
        "seedSql": MARK_SEED,
        "expectedSql": """SELECT
    s.sName,
    ROUND(AVG(m.mark), 2) AS 'Average',
    MAX(m.mark) - MIN(m.mark) AS 'Range',
    COUNT(*) AS 'Modules'
FROM Student AS s
JOIN Mark AS m ON s.sID = m.sID
GROUP BY s.sID, s.sName
HAVING COUNT(*) >= 2 AND AVG(m.mark) >= 50
ORDER BY s.sName ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses GROUP BY", r"GROUP\s+BY"),
            ("Uses HAVING", r"HAVING"),
        ],
        "requirements": [
            "Return 4 columns: `sName`, `ROUND(AVG(mark), 2)`, `MAX(mark) - MIN(mark)`, `COUNT(*)`.",
            "Group by student (`sID, sName`).",
            "Filter groups with `HAVING COUNT(*) >= 2 AND AVG(mark) >= 50`.",
            "Order by `sName ASC`.",
        ],
        "hint": "Use `WHERE` for filtering rows before grouping, and `HAVING` for filtering aggregate conditions after grouping.",
        "solution": """SELECT
    s.sName,
    ROUND(AVG(m.mark), 2) AS 'Average',
    MAX(m.mark) - MIN(m.mark) AS 'Range',
    COUNT(*) AS 'Modules'
FROM Student AS s
JOIN Mark AS m ON s.sID = m.sID
GROUP BY s.sID, s.sName
HAVING COUNT(*) >= 2 AND AVG(m.mark) >= 50
ORDER BY s.sName ASC;""",
    },
    {
        "id": "s4",
        "code": "S4",
        "category": "sql-select",
        "difficulty": "Hard",
        "filename": "query_subquery_union.sql",
        "title": "Passing Modules & Overall Average (Subquery + UNION)",
        "source": "2022-23 Past Exam Q2b + W06 Lecture 09 Slide 33",
        "tags": ["NOT IN / NOT EXISTS", "GROUP BY", "UNION", "ROUND", "AVG"],
        "prompt": "Return `mCode` and `ROUND(AVG(grade), 2)` for every module where NO student scored below 40, combined via `UNION` with a final summary row `('Overall', ROUND(AVG(grade), 2))` covering ALL rows in `Grade`.",
        "schema": "Module(mCode, title, credits)\nGrade(sID, mCode, grade)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": """SELECT mCode, ROUND(AVG(grade), 2) AS 'Average Grade'
FROM Grade
WHERE mCode NOT IN (
    SELECT mCode FROM Grade WHERE grade < 40
)
GROUP BY mCode
UNION
SELECT 'Overall', ROUND(AVG(grade), 2)
FROM Grade;""",
        "orderMatters": False,
        "requiredPatterns": [
            ("Uses UNION", r"\bUNION\b"),
            ("Uses subquery (NOT IN or NOT EXISTS)", r"(NOT\s+IN|NOT\s+EXISTS)\s*\("),
        ],
        "requirements": [
            "First SELECT: `mCode` and `ROUND(AVG(grade), 2)` for modules with no grade `< 40`.",
            "Second SELECT: literal `'Overall'` and `ROUND(AVG(grade), 2)` over the entire `Grade` table.",
            "Combine both with `UNION`.",
        ],
        "hint": "Both SELECTs in a `UNION` must return the exact same number of columns (2).",
        "solution": """SELECT mCode, ROUND(AVG(grade), 2) AS 'Average Grade'
FROM Grade
WHERE mCode NOT IN (
    SELECT mCode FROM Grade WHERE grade < 40
)
GROUP BY mCode
UNION
SELECT 'Overall', ROUND(AVG(grade), 2)
FROM Grade;""",
    },
    {
        "id": "s5",
        "code": "S5",
        "category": "sql-select",
        "difficulty": "Boss",
        "filename": "query_top_sellers.sql",
        "title": "Top 2 Sellers by Total Revenue",
        "source": "2024-25 Past Exam Section B Q3 & Section C Q3",
        "tags": ["multi-table JOIN", "SUM(qty*price)", "GROUP BY", "ORDER BY DESC", "LIMIT"],
        "prompt": "Find the top 2 sellers by total sales revenue (`SUM(quantity * price)`). Return `sName`, `totalRevenue`, and `totalItems` (`SUM(quantity)`), ordered by `totalRevenue DESC, sName DESC` with `LIMIT 2`.",
        "schema": "Seller(sID, sName)\nProduct(pID, pName, category, price)\nSale(sID, pID, quantity)",
        "seedSql": SELLER_SALE_SEED,
        "expectedSql": """SELECT
    s.sName,
    SUM(sa.quantity * p.price) AS totalRevenue,
    SUM(sa.quantity) AS totalItems
FROM Seller AS s
JOIN Sale AS sa ON s.sID = sa.sID
JOIN Product AS p ON sa.pID = p.pID
GROUP BY s.sID, s.sName
ORDER BY totalRevenue DESC, s.sName DESC
LIMIT 2;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses JOIN", r"\bJOIN\b"),
            ("Uses LIMIT 2", r"LIMIT\s+2"),
            ("Uses SUM(", r"SUM\s*\("),
        ],
        "requirements": [
            "Join `Seller`, `Sale`, and `Product`.",
            "Return 3 columns: `sName`, `SUM(quantity * price)`, `SUM(quantity)`.",
            "Group by `sID, sName`.",
            "Order by total revenue descending, then `sName` descending, and limit to 2 rows.",
        ],
        "hint": "Revenue for each sale row is `quantity * price`; sum that expression inside `SUM(...)`.",
        "solution": """SELECT
    s.sName,
    SUM(sa.quantity * p.price) AS totalRevenue,
    SUM(sa.quantity) AS totalItems
FROM Seller AS s
JOIN Sale AS sa ON s.sID = sa.sID
JOIN Product AS p ON sa.pID = p.pID
GROUP BY s.sID, s.sName
ORDER BY totalRevenue DESC, s.sName DESC
LIMIT 2;""",
    },

    # ======================================================================
    # SQL: UPDATE & DELETE (5 Questions)
    # ======================================================================
    {
        "id": "d1",
        "code": "D1",
        "category": "sql-dml",
        "difficulty": "Foundation",
        "filename": "update_student.sql",
        "title": "Update a Single Student Record",
        "source": "W07 Lecture 10 Slide 26",
        "tags": ["UPDATE", "SET", "WHERE"],
        "prompt": "Update the `Student` table so that the student with `sID = 1` has `firstName = 'Jonathan'` and `lastName = 'Creek'`. Do not modify any other student.",
        "schema": "Student(sID, firstName, lastName, email, year)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": "UPDATE Student SET firstName = 'Jonathan', lastName = 'Creek' WHERE sID = 1;",
        "verifyTables": ["Student"],
        "requiredPatterns": [("Uses UPDATE ... SET", r"UPDATE\s+Student\s+SET")],
        "requirements": [
            "Update `firstName` to `'Jonathan'` and `lastName` to `'Creek'` for `sID = 1`.",
            "Include a `WHERE sID = 1` clause so other rows remain unchanged.",
        ],
        "hint": "Separate multiple column assignments in `SET` with a comma `,`.",
        "solution": """UPDATE Student
SET firstName = 'Jonathan', lastName = 'Creek'
WHERE sID = 1;""",
    },
    {
        "id": "d2",
        "code": "D2",
        "category": "sql-dml",
        "difficulty": "Foundation",
        "filename": "delete_grades.sql",
        "title": "Delete a Student's Grades",
        "source": "W07 Lecture 10 Slide 30",
        "tags": ["DELETE FROM", "WHERE"],
        "prompt": "Delete all rows in the `Grade` table belonging to student `sID = 3`, leaving all other grades and the `Student` table untouched.",
        "schema": "Grade(sID, mCode, grade)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": "DELETE FROM Grade WHERE sID = 3;",
        "verifyTables": ["Grade", "Student"],
        "requiredPatterns": [("Uses DELETE FROM", r"DELETE\s+FROM\s+Grade")],
        "requirements": [
            "Delete all rows from `Grade` where `sID = 3`.",
            "Do NOT delete student 3 from `Student`.",
        ],
        "hint": "Always double-check your `WHERE` clause before executing `DELETE`!",
        "solution": """DELETE FROM Grade
WHERE sID = 3;""",
    },
    {
        "id": "d3",
        "code": "D3",
        "category": "sql-dml",
        "difficulty": "Exam-style",
        "filename": "update_bonus.sql",
        "title": "Arithmetic Multi-Row UPDATE",
        "source": "W07 Lecture 10 Slide 27",
        "tags": ["UPDATE", "arithmetic", "compound WHERE"],
        "prompt": "Award a 10-mark bonus (`grade = grade + 10`) to all `Grade` rows in module `'COMP1048'` whose current grade is `<= 90`.",
        "schema": "Grade(sID, mCode, grade)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": "UPDATE Grade SET grade = grade + 10 WHERE mCode = 'COMP1048' AND grade <= 90;",
        "verifyTables": ["Grade"],
        "requiredPatterns": [("Uses UPDATE Grade SET", r"UPDATE\s+Grade\s+SET")],
        "requirements": [
            "Increase `grade` by 10 only for rows matching `mCode = 'COMP1048'` and `grade <= 90`.",
            "All other modules must remain unchanged.",
        ],
        "hint": "You can reference the existing column value on the right-hand side: `SET grade = grade + 10`.",
        "solution": """UPDATE Grade
SET grade = grade + 10
WHERE mCode = 'COMP1048' AND grade <= 90;""",
    },
    {
        "id": "d4",
        "code": "D4",
        "category": "sql-dml",
        "difficulty": "Exam-style",
        "filename": "update_price.sql",
        "title": "UPDATE Using a Subquery",
        "source": "W06 Lecture 09 + W07 Lecture 10",
        "tags": ["UPDATE", "ROUND", "subquery IN", "GROUP BY / HAVING"],
        "prompt": "Increase the `price` by 10% (`ROUND(price * 1.1, 2)`) for every `Product` whose total quantity sold across all `Sale` rows exceeds 50 units.",
        "schema": "Product(pID, pName, category, price)\nSale(sID, pID, quantity)",
        "seedSql": SELLER_SALE_SEED,
        "expectedSql": """UPDATE Product
SET price = ROUND(price * 1.1, 2)
WHERE pID IN (
    SELECT pID FROM Sale
    GROUP BY pID
    HAVING SUM(quantity) > 50
);""",
        "verifyTables": ["Product", "Sale"],
        "requiredPatterns": [
            ("Uses UPDATE Product SET", r"UPDATE\s+Product\s+SET"),
            ("Uses subquery", r"IN\s*\("),
        ],
        "requirements": [
            "Use `ROUND(price * 1.1, 2)` for the new price.",
            "Only update products with total `SUM(quantity) > 50` in `Sale`.",
        ],
        "hint": "Use `WHERE pID IN (SELECT pID FROM Sale GROUP BY pID HAVING SUM(quantity) > 50)`.",
        "solution": """UPDATE Product
SET price = ROUND(price * 1.1, 2)
WHERE pID IN (
    SELECT pID
    FROM Sale
    GROUP BY pID
    HAVING SUM(quantity) > 50
);""",
    },
    {
        "id": "d5",
        "code": "D5",
        "category": "sql-dml",
        "difficulty": "Hard",
        "filename": "delete_inactive.sql",
        "title": "DELETE Students with No Grades",
        "source": "W06 Lecture 09 + W07 Lecture 10",
        "tags": ["DELETE", "NOT IN / NOT EXISTS", "foreign key safety"],
        "prompt": "With `PRAGMA foreign_keys = ON;`, delete all students from `Student` who have NO entries in the `Grade` table. Students with at least one grade must remain untouched.",
        "schema": "Student(sID, firstName, lastName, email, year)\nGrade(sID, mCode, grade)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": """DELETE FROM Student
WHERE sID NOT IN (
    SELECT sID FROM Grade
);""",
        "verifyTables": ["Student", "Grade"],
        "requiredPatterns": [
            ("Uses DELETE FROM Student", r"DELETE\s+FROM\s+Student"),
            ("Uses NOT IN or NOT EXISTS", r"(NOT\s+IN|NOT\s+EXISTS)"),
        ],
        "requirements": [
            "Remove only students who have no matching row in `Grade` (here: sID 4, David Brown).",
            "Do not violate foreign keys and do not modify `Grade`.",
        ],
        "hint": "Using `WHERE NOT EXISTS (SELECT 1 FROM Grade g WHERE g.sID = Student.sID)` or `NOT IN (SELECT sID FROM Grade)` both work cleanly here.",
        "solution": """DELETE FROM Student
WHERE sID NOT IN (
    SELECT sID FROM Grade
);""",
    },
]

from extra_questions import (
    EXTRA_HTML,
    EXTRA_FLASK,
    EXTRA_SQL_CREATE,
    EXTRA_SQL_SELECT,
    EXTRA_SQL_DML,
)

_DIFF_ORDER = {"Foundation": 0, "Exam-style": 1, "Hard": 2, "Boss": 3}
_CODE_PREFIX = {
    "html": "H",
    "flask": "F",
    "sql-create": "C",
    "sql-select": "S",
    "sql-dml": "D",
}

def _merge_ordered(base, html_extra, flask_extra, create_extra, select_extra, dml_extra):
    groups = {"html": [], "flask": [], "sql-create": [], "sql-select": [], "sql-dml": []}
    for q in base:
        groups[q["category"]].append(q)
    groups["html"].extend(html_extra)
    groups["flask"].extend(flask_extra)
    groups["sql-create"].extend(create_extra)
    groups["sql-select"].extend(select_extra)
    groups["sql-dml"].extend(dml_extra)

    ordered = []
    for cat in ("html", "flask", "sql-create", "sql-select", "sql-dml"):
        sorted_qs = sorted(groups[cat], key=lambda q: _DIFF_ORDER.get(q["difficulty"], 9))
        prefix = _CODE_PREFIX[cat]
        for idx, q in enumerate(sorted_qs, start=1):
            q["code"] = f"{prefix}{idx}"
        ordered.extend(sorted_qs)
    return ordered

QUESTIONS = _merge_ordered(QUESTIONS, EXTRA_HTML, EXTRA_FLASK, EXTRA_SQL_CREATE, EXTRA_SQL_SELECT, EXTRA_SQL_DML)

HTML_COVERAGE.extend([
    {"topic": "Internal CSS & Selectors", "tags": "<style>, element, .class, #id, multiple classes, box model (padding/border/margin)", "questions": "H6, H10"},
    {"topic": "All Heading Levels", "tags": "<h1>, <h2>, <h3>, <h4>, <h5>, <h6>", "questions": "H6"},
    {"topic": "Advanced Table Semantics", "tags": "scope='col|row', links in cells, colspan='3', rowspan='2'", "questions": "H7"},
    {"topic": "Rich Form Controls", "tags": "<fieldset>, <legend>, radio, checkbox, email, <select>/<option>, <textarea>", "questions": "H8"},
    {"topic": "Anchors, Figures & Dividers", "tags": "<a href='#id'>, relative path, <figure>, <figcaption>, 3-level list, <hr>", "questions": "H9"},
    {"topic": "Capstone Landmarks", "tags": "<main>, <header>, <nav>, <section>, <article>, <aside>, <footer>, <video controls>", "questions": "H10"},
])
