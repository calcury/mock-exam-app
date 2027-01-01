"""
COMP1048 Mock Exam App — Extra 15 Questions (H6-H10, F6-F10, S6-S10)
Brings HTML, Flask, and SQL SELECT each to 10 questions:
  2 Foundation + 2 Exam-style + 3 Hard + 3 Boss = 10 per section.
Total across all 5 sections: 40 questions.
"""

PURCHASE_SEED = """
CREATE TABLE Customer (
    cID INTEGER PRIMARY KEY,
    cName VARCHAR(30) NOT NULL
);
CREATE TABLE Brand (
    bCode VARCHAR(10) PRIMARY KEY,
    bName VARCHAR(50) NOT NULL
);
CREATE TABLE Purchase (
    pID INTEGER PRIMARY KEY,
    cID INTEGER NOT NULL,
    bCode VARCHAR(10) NOT NULL,
    pItem VARCHAR(40) NOT NULL,
    pCost REAL NOT NULL,
    FOREIGN KEY (cID) REFERENCES Customer(cID),
    FOREIGN KEY (bCode) REFERENCES Brand(bCode)
);
INSERT INTO Customer VALUES (1, 'Tom');
INSERT INTO Customer VALUES (2, 'John');
INSERT INTO Customer VALUES (3, 'Mike');
INSERT INTO Customer VALUES (4, 'Nora');
INSERT INTO Brand VALUES ('MSI', 'Micro-Star International');
INSERT INTO Brand VALUES ('ROG', 'Republic of Gamers');
INSERT INTO Brand VALUES ('COR', 'Corsair Gaming');
INSERT INTO Brand VALUES ('HP', 'Hewlett-Packard');
INSERT INTO Purchase VALUES (1, 1, 'ROG', 'Graphic Card', 18000);
INSERT INTO Purchase VALUES (2, 1, 'COR', 'Memory', 800);
INSERT INTO Purchase VALUES (3, 1, 'ROG', 'Monitor', 5500);
INSERT INTO Purchase VALUES (4, 2, 'MSI', 'Graphic Card', 14500);
INSERT INTO Purchase VALUES (5, 2, 'COR', 'Memory', 350);
INSERT INTO Purchase VALUES (6, 3, 'HP', 'Monitor', 3000);
INSERT INTO Purchase VALUES (7, 3, 'COR', 'Keyboard', 400);
INSERT INTO Purchase VALUES (8, 3, 'COR', 'Mouse', 300);
"""

TRANSCRIPT_SEED = """
CREATE TABLE Student (
    sID INTEGER PRIMARY KEY,
    sName VARCHAR(30) NOT NULL
);
CREATE TABLE Module (
    mCode CHAR(8) PRIMARY KEY,
    mTitle VARCHAR(40) NOT NULL,
    credits INTEGER NOT NULL
);
CREATE TABLE Mark (
    sID INTEGER NOT NULL,
    mCode CHAR(8) NOT NULL,
    mark INTEGER NOT NULL,
    PRIMARY KEY (sID, mCode),
    FOREIGN KEY (sID) REFERENCES Student(sID),
    FOREIGN KEY (mCode) REFERENCES Module(mCode)
);
INSERT INTO Student VALUES (1, 'Alice');
INSERT INTO Student VALUES (2, 'Bob');
INSERT INTO Student VALUES (3, 'Carol');
INSERT INTO Student VALUES (4, 'Dave');
INSERT INTO Module VALUES ('DBI', 'Databases', 10);
INSERT INTO Module VALUES ('PGA', 'Programming', 20);
INSERT INTO Module VALUES ('MCS', 'Mathematics', 10);
INSERT INTO Mark VALUES (1, 'DBI', 80);
INSERT INTO Mark VALUES (1, 'PGA', 70);
INSERT INTO Mark VALUES (1, 'MCS', 90);
INSERT INTO Mark VALUES (2, 'DBI', 35);
INSERT INTO Mark VALUES (2, 'PGA', 80);
INSERT INTO Mark VALUES (2, 'MCS', 75);
INSERT INTO Mark VALUES (3, 'DBI', 85);
INSERT INTO Mark VALUES (3, 'PGA', 90);
INSERT INTO Mark VALUES (4, 'DBI', 60);
INSERT INTO Mark VALUES (4, 'PGA', 60);
INSERT INTO Mark VALUES (4, 'MCS', 60);
"""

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

EXTRA_HTML = [
    {
        "id": "h6",
        "code": "H6",
        "category": "html",
        "difficulty": "Foundation",
        "filename": "headings_css.html",
        "title": "Heading Hierarchy, Internal CSS & Box Model",
        "source": "W09 Lecture 13 Slides 12, 30-36",
        "prompt": "Write a complete HTML5 document with page title 'CSS Selectors and Box Model'. Demonstrate all six heading levels (1 through 6). Include internal styling in the document head using an element selector, a class selector, and an ID selector, configuring color, padding, border, and margin properties. Apply multiple classes to a single block container and include an inline styled phrase inside a paragraph.",
        "solution": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>CSS Selectors and Box Model</title>
  <style>
    h1 { color: #1d4ed8; }
    .card {
      padding: 12px;
      border: 1px solid #cbd5e1;
      margin: 10px;
    }
    .featured { background-color: #f8fafc; }
    #intro { color: #334155; }
  </style>
</head>
<body>
  <h1>Heading Level 1</h1>
  <div class="card featured">
    <p id="intro">Demonstrating the <span class="featured">CSS box model</span>.</p>
    <h2>Heading Level 2</h2>
    <h3>Heading Level 3</h3>
    <h4>Heading Level 4</h4>
    <h5>Heading Level 5</h5>
    <h6>Heading Level 6</h6>
  </div>
</body>
</html>""",
    },
    {
        "id": "h7",
        "code": "H7",
        "category": "html",
        "difficulty": "Hard",
        "filename": "timetable.html",
        "title": "Complex University Timetable",
        "source": "W09 Lecture 13 Slides 18-19 (Extended)",
        "prompt": "Write a complete HTML5 document with page title 'Weekly Lab Timetable'. Display a bordered table (border '1') with a caption, header, body, and footer sections. Include at least 4 header columns, merge a full-row break across 3 columns, merge a lab session vertically across 2 rows, mark column/row headers with scope attributes, and embed at least one hyperlink inside a data cell.",
        "solution": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Weekly Lab Timetable</title>
</head>
<body>
  <table border="1">
    <caption>Autumn Lab Timetable</caption>
    <thead>
      <tr>
        <th scope="col">Time</th>
        <th scope="col">Monday</th>
        <th scope="col">Tuesday</th>
        <th scope="col">Wednesday</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row">09:00</th>
        <td rowspan="2">COMP1048 Lab</td>
        <td>SQL Lecture</td>
        <td><a href="https://moodle.nottingham.ac.uk">Moodle Quiz</a></td>
      </tr>
      <tr>
        <th scope="row">10:00</th>
        <td>HTML Workshop</td>
        <td>Flask Clinic</td>
      </tr>
      <tr>
        <th scope="row">12:00</th>
        <td colspan="3">Lunch Break</td>
      </tr>
    </tbody>
    <tfoot>
      <tr>
        <td colspan="4">Updated for Autumn Semester</td>
      </tr>
    </tfoot>
  </table>
</body>
</html>""",
    },
    {
        "id": "h8",
        "code": "H8",
        "category": "html",
        "difficulty": "Hard",
        "filename": "feedback.html",
        "title": "Multi-Control Accessible Feedback Form",
        "source": "W09 Lecture 13 + W10 Lecture 14 (getlist)",
        "prompt": "Write a complete HTML5 document with page title 'Module Feedback'. Build a POST form submitting to '/feedback' organized with grouped fieldsets and legends. Include properly labelled text, email, and number fields, a pair of radio buttons sharing a name, at least two checkboxes sharing a name (for multi-select topics), a dropdown menu with at least 2 options, a multi-line comment box, and a submit button.",
        "solution": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Module Feedback</title>
</head>
<body>
  <h1>Module Feedback</h1>
  <form action="/feedback" method="POST">
    <fieldset>
      <legend>Student Details</legend>
      <label for="sname">Name:</label>
      <input type="text" id="sname" name="name"><br>
      <label for="semail">Email:</label>
      <input type="email" id="semail" name="email"><br>
      <label for="srating">Rating (1-5):</label>
      <input type="number" id="srating" name="rating">
    </fieldset>
    <fieldset>
      <legend>Course Experience</legend>
      <input type="radio" id="mode-in" name="mode" value="in-person">
      <label for="mode-in">In-person</label>
      <input type="radio" id="mode-on" name="mode" value="online">
      <label for="mode-on">Online</label><br>

      <input type="checkbox" id="t-html" name="topic" value="HTML">
      <label for="t-html">HTML</label>
      <input type="checkbox" id="t-sql" name="topic" value="SQL">
      <label for="t-sql">SQL</label><br>

      <label for="week">Favourite Week:</label>
      <select id="week" name="week">
        <option value="9">Week 9: HTML</option>
        <option value="10">Week 10: Flask</option>
      </select><br>

      <label for="comments">Comments:</label><br>
      <textarea id="comments" name="comments"></textarea>
    </fieldset>
    <input type="submit" value="Send Feedback">
  </form>
</body>
</html>""",
    },
    {
        "id": "h9",
        "code": "H9",
        "category": "html",
        "difficulty": "Boss",
        "filename": "directory.html",
        "title": "Campus Directory, Anchors & 3-Level Lists",
        "source": "W09 Lecture 13 Slides 13-17 (Complete Linking & Structure)",
        "prompt": "Write a complete HTML5 document with page title 'UNNC Campus Directory'. Include an in-page jump link targeting a contact section with matching id 'contact', a relative link to a local page ('pages/about.html'), an external https link, and a mailto contact link. Display an image ('campus.jpg', with alt text, width, and height) inside a figure with a caption, a 3-level nested list, a horizontal divider, and a line break.",
        "solution": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>UNNC Campus Directory</title>
</head>
<body>
  <h1>UNNC Campus Directory</h1>
  <p>
    <a href="#contact">Jump to Contact</a> |
    <a href="pages/about.html">About</a> |
    <a href="https://www.nottingham.edu.cn">Official Site</a>
  </p>
  <hr>
  <figure>
    <img src="campus.jpg" alt="UNNC Campus Aerial View" width="480" height="320">
    <figcaption>University of Nottingham Ningbo China</figcaption>
  </figure>
  <ul>
    <li>Faculty of Science
      <ol>
        <li>School of Computer Science
          <ul>
            <li>COMP1048</li>
            <li>COMP1038</li>
          </ul>
        </li>
      </ol>
    </li>
  </ul>
  <hr>
  <section id="contact">
    <h2>Contact</h2>
    <p>Admissions Office<br><a href="mailto:admissions@nottingham.edu.cn">admissions@nottingham.edu.cn</a></p>
  </section>
</body>
</html>""",
    },
    {
        "id": "h10",
        "code": "H10",
        "category": "html",
        "difficulty": "Boss",
        "filename": "capstone_portal.html",
        "title": "Full HTML5 + CSS Exam Portal Capstone",
        "source": "W09 Lecture 13 (All Topics Combined)",
        "prompt": "Write a complete HTML5 document with page title 'DBI Exam Portal' combining: internal CSS rules (element, class, and ID selectors), all major semantic landmarks (header, navigation, main, section, article, aside, and footer containing a copyright symbol), headings of levels 1 to 3, a classed block container and an identified inline element, an accessible image, a structured table using both merged columns and rows, a POST form to '/submit' with labelled inputs and submit button, a video player with controls, and at least one HTML comment.",
        "solution": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>DBI Exam Portal</title>
  <style>
    body { font-family: sans-serif; margin: 0; }
    .card { padding: 10px; border: 1px solid #cbd5e1; margin: 8px 0; }
    #highlight { font-weight: bold; color: #1d4ed8; }
  </style>
</head>
<body>
  <!-- Full HTML5 Capstone Page -->
  <header>
    <h1>DBI Exam Portal</h1>
  </header>
  <nav>
    <ul>
      <li><a href="#schedule">Schedule</a></li>
      <li><a href="#submit-section">Submit</a></li>
    </ul>
  </nav>
  <main>
    <section id="schedule">
      <h2>Exam Overview</h2>
      <article class="card">
        <h3>Key Details</h3>
        <p>Read the <span id="highlight">instructions</span> carefully before starting.</p>
        <img src="unnc-logo.png" alt="UNNC Logo" width="120" height="40">
        <table border="1">
          <caption>Assessment Breakdown</caption>
          <thead>
            <tr><th>Part</th><th>Topic</th><th>Marks</th></tr>
          </thead>
          <tbody>
            <tr><td rowspan="2">A</td><td>HTML</td><td>8</td></tr>
            <tr><td>Flask</td><td>7</td></tr>
            <tr><td colspan="2">Total</td><td>15</td></tr>
          </tbody>
          <tfoot>
            <tr><td colspan="3">Closed-book paper</td></tr>
          </tfoot>
        </table>
      </article>
    </section>
    <section id="submit-section">
      <h2>Submit Answer Sheet</h2>
      <form action="/submit" method="POST">
        <label for="sid">Student ID:</label>
        <input type="text" id="sid" name="sid">
        <input type="submit" value="Upload">
      </form>
      <video controls src="briefing.mp4">Video not supported.</video>
    </section>
  </main>
  <aside>
    <h3>Reminder</h3>
    <p>Validate your markup before submitting.</p>
  </aside>
  <footer>
    <p>&copy; 2027 COMP1048</p>
  </footer>
</body>
</html>""",
    },
]

EXTRA_FLASK = [
    {
        "id": "f6",
        "code": "F6",
        "category": "flask",
        "difficulty": "Foundation",
        "filename": "app.py",
        "title": "Combined GET & POST Login Route",
        "source": "W10 Lecture 14 Slides 17-18",
        "prompt": "Write a complete Flask app with a single route `/login` accepting both GET and POST. On GET, return an HTML string containing a POST form with `username` and `password` inputs. On POST, check if `username` is `'admin'` and `password` is `'dbi2027'`: return `'Welcome admin!'` (200) if valid, or `'Invalid credentials'` (401) otherwise.",
        "solution": """from flask import Flask, request

app = Flask(__name__)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return '''<form method="POST">
            <input type="text" name="username">
            <input type="password" name="password">
            <input type="submit" value="Login">
        </form>'''
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    if username == "admin" and password == "dbi2027":
        return "Welcome admin!", 200
    return "Invalid credentials", 401

if __name__ == "__main__":
    app.run(debug=True)""",
    },
    {
        "id": "f7",
        "code": "F7",
        "category": "flask",
        "difficulty": "Hard",
        "filename": "app.py",
        "title": "Multi-Select Checkboxes & Float URL Converter",
        "source": "W10 Lecture 14 Slides 16 & 19",
        "prompt": "Write a complete Flask app with two routes: POST `/topics` reads multiple values submitted under field `topic` and returns them sorted and joined by `', '` (or `'No topics selected.'` if none were sent); GET `/bmi/<float:weight>/<float:height>` returns the BMI rounded to 2 decimal places as plain text (returning 400 if height <= 0).",
        "solution": """from flask import Flask, request, abort

app = Flask(__name__)

@app.route("/topics", methods=["POST"])
def topics():
    selected = sorted(t.strip() for t in request.form.getlist("topic") if t.strip())
    if not selected:
        return "No topics selected."
    return ", ".join(selected)

@app.route("/bmi/<float:weight>/<float:height>")
def bmi(weight, height):
    if height <= 0:
        abort(400)
    value = round(weight / (height * height), 2)
    return f"{value:.2f}"

if __name__ == "__main__":
    app.run(debug=True)""",
    },
    {
        "id": "f8",
        "code": "F8",
        "category": "flask",
        "difficulty": "Hard",
        "filename": "app.py",
        "title": "Jinja2 Template Inheritance & Control Flow",
        "source": "W10 Lecture 14 Slides 26-30",
        "prompt": "Write a complete Flask app using the provided Jinja templates (`base.html`, `roster.html`, `greeting.html`). GET `/roster` passes `students` (dict mapping `'Alice': 20`, `'Bob': 19`) and `courses` (list `['COMP1048', 'COMP1038']`) to `roster.html`. GET `/student/<name>` passes `name` to `greeting.html`.",
        "schema": """-- Pre-created templates in templates/:
--   base.html      (defines blocks `title` and `content`, links static style.css)
--   roster.html    (extends base.html; loops over `courses` list and `students.items()` dict)
--   greeting.html  (extends base.html; branches on `name` == 'John' / 'Jane' / else)""",
        "solution": """from flask import Flask, render_template

app = Flask(__name__)

@app.route("/roster")
def roster():
    students = {"Alice": 20, "Bob": 19}
    courses = ["COMP1048", "COMP1038"]
    return render_template("roster.html", students=students, courses=courses)

@app.route("/student/<name>")
def student(name):
    return render_template("greeting.html", name=name)

if __name__ == "__main__":
    app.run(debug=True)""",
    },
    {
        "id": "f9",
        "code": "F9",
        "category": "flask",
        "difficulty": "Boss",
        "filename": "app.py",
        "title": "Safe SQLite Multi-Filter Search API",
        "source": "W11 Lecture 15 Slides 12-18",
        "prompt": "Write a complete Flask + sqlite3 app serving GET `/students` against `school.db` (`Student(sID, firstName, lastName, year)`). Support optional query parameters `q` (case-insensitive substring match on `firstName` or `lastName`) and `min_year` (integer minimum year; return 400 if invalid integer). Return a JSON list of matching student dicts ordered by `sID ASC`. Prevent SQL injection, handle database errors without exposing raw tracebacks (500 JSON error), and always close the DB connection.",
        "schema": """-- Database: school.db
CREATE TABLE Student (
    sID INTEGER PRIMARY KEY,
    firstName TEXT NOT NULL,
    lastName TEXT NOT NULL,
    year INTEGER NOT NULL
);""",
        "solution": """from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

@app.route("/students")
def students():
    q = request.args.get("q", "").strip()
    min_year_str = request.args.get("min_year", "").strip()

    clauses = []
    params = []

    if q:
        pattern = f"%{q}%"
        clauses.append("(LOWER(firstName) LIKE LOWER(?) OR LOWER(lastName) LIKE LOWER(?))")
        params.extend([pattern, pattern])

    if min_year_str:
        try:
            min_year = int(min_year_str)
        except ValueError:
            return jsonify({"error": "min_year must be an integer"}), 400
        clauses.append("year >= ?")
        params.append(min_year)

    sql = "SELECT sID, firstName, lastName, year FROM Student"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY sID ASC"

    conn = None
    try:
        conn = sqlite3.connect("school.db")
        conn.row_factory = sqlite3.Row
        rows = conn.execute(sql, tuple(params)).fetchall()
        return jsonify([dict(r) for r in rows])
    except sqlite3.Error:
        return jsonify({"error": "Database error"}), 500
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    app.run(debug=True)""",
    },
    {
        "id": "f10",
        "code": "F10",
        "category": "flask",
        "difficulty": "Boss",
        "filename": "app.py",
        "title": "Full Inventory CRUD App (SQLite + flash)",
        "source": "W10 Lecture 14 + W11 Lecture 15 (Full Stack)",
        "prompt": "Write a complete Flask + sqlite3 CRUD app connected to `inventory.db` (`Item(id, name, qty, price)`). Implement: GET `/` listing all items ordered by `id` via `items.html` (`items`); POST `/add` validating non-empty `name`, non-negative int `qty`, and positive float `price`, inserting safely, flashing feedback, and redirecting to `/`; POST `/update/<int:item_id>` updating `qty` and `price` (404 if item missing) and redirecting to `/`; POST `/delete/<int:item_id>` deleting the item (404 if missing) and redirecting to `/`.",
        "schema": """-- Database: inventory.db
CREATE TABLE Item (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    qty INTEGER NOT NULL,
    price REAL NOT NULL
);

-- Pre-created template in templates/:
--   items.html (expects `items`, displays get_flashed_messages())""",
        "solution": """from flask import Flask, render_template, request, redirect, url_for, flash, abort
import sqlite3

app = Flask(__name__)
app.secret_key = "comp1048-inventory-secret"

def get_db():
    conn = sqlite3.connect("inventory.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    conn = get_db()
    try:
        rows = conn.execute("SELECT * FROM Item ORDER BY id ASC").fetchall()
    finally:
        conn.close()
    return render_template("items.html", items=rows)

@app.route("/add", methods=["POST"])
def add_item():
    name = request.form.get("name", "").strip()
    qty_s = request.form.get("qty", "").strip()
    price_s = request.form.get("price", "").strip()
    if not name:
        flash("Name is required.")
        return redirect(url_for("index"))
    try:
        qty = int(qty_s)
        price = float(price_s)
        if qty < 0 or price <= 0:
            raise ValueError("invalid range")
    except ValueError:
        flash("Invalid quantity or price.")
        return redirect(url_for("index"))

    conn = get_db()
    try:
        conn.execute("INSERT INTO Item (name, qty, price) VALUES (?, ?, ?)", (name, qty, price))
        conn.commit()
        flash(f"Added {name}.")
    except sqlite3.Error:
        flash("Database error.")
    finally:
        conn.close()
    return redirect(url_for("index"))

@app.route("/update/<int:item_id>", methods=["POST"])
def update_item(item_id):
    try:
        qty = int(request.form.get("qty", "").strip())
        price = float(request.form.get("price", "").strip())
        if qty < 0 or price <= 0:
            raise ValueError("invalid range")
    except ValueError:
        flash("Invalid quantity or price.")
        return redirect(url_for("index"))

    conn = get_db()
    try:
        cur = conn.execute("UPDATE Item SET qty = ?, price = ? WHERE id = ?", (qty, price, item_id))
        if cur.rowcount == 0:
            abort(404)
        conn.commit()
        flash(f"Updated item {item_id}.")
    finally:
        conn.close()
    return redirect(url_for("index"))

@app.route("/delete/<int:item_id>", methods=["POST"])
def delete_item(item_id):
    conn = get_db()
    try:
        cur = conn.execute("DELETE FROM Item WHERE id = ?", (item_id,))
        if cur.rowcount == 0:
            abort(404)
        conn.commit()
        flash(f"Deleted item {item_id}.")
    finally:
        conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)""",
    },
]

EXTRA_SQL_SELECT = [
    {
        "id": "s6",
        "code": "S6",
        "category": "sql-select",
        "difficulty": "Foundation",
        "filename": "query_patterns.sql",
        "title": "Distinct Values, LIKE, BETWEEN & IN",
        "source": "W05 Lecture 08 (SELECT Filtering)",
        "prompt": "Return distinct `mCode` values and their `grade` for all rows in `Grade` where `grade` is between 50 and 80 (inclusive), `mCode` is in `('COMP1038', 'COMP1048')`, and `mCode` starts with `'COMP'`. Order by `mCode ASC, grade DESC`.",
        "schema": "Grade(sID, mCode, grade)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": """SELECT DISTINCT mCode, grade
FROM Grade
WHERE grade BETWEEN 50 AND 80
  AND mCode IN ('COMP1038', 'COMP1048')
  AND mCode LIKE 'COMP%'
ORDER BY mCode ASC, grade DESC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses DISTINCT", r"\bDISTINCT\b"),
            ("Uses BETWEEN", r"\bBETWEEN\b"),
            ("Uses LIKE", r"\bLIKE\b"),
        ],
        "solution": """SELECT DISTINCT mCode, grade
FROM Grade
WHERE grade BETWEEN 50 AND 80
  AND mCode IN ('COMP1038', 'COMP1048')
  AND mCode LIKE 'COMP%'
ORDER BY mCode ASC, grade DESC;""",
    },
    {
        "id": "s7",
        "code": "S7",
        "category": "sql-select",
        "difficulty": "Hard",
        "filename": "query_ifnull_credits.sql",
        "title": "All Students with IFNULL Default Grade",
        "source": "W06 Lecture 09 Slide 19 + W07 Lecture 10",
        "prompt": "List every student (including those with no grades) along with their `sID`, `firstName`, `lastName`, module `title` (defaulting to `'None'` if NULL), and `grade` (defaulting to `0` if NULL). Order by `sID ASC, title ASC`.",
        "schema": "Student(sID, firstName, lastName, email, year)\nModule(mCode, title, credits)\nGrade(sID, mCode, grade)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": """SELECT
    s.sID,
    s.firstName,
    s.lastName,
    IFNULL(m.title, 'None') AS title,
    IFNULL(g.grade, 0) AS grade
FROM Student AS s
LEFT JOIN Grade AS g ON s.sID = g.sID
LEFT JOIN Module AS m ON g.mCode = m.mCode
ORDER BY s.sID ASC, title ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses IFNULL or COALESCE", r"\b(IFNULL|COALESCE)\s*\("),
            ("Uses LEFT JOIN", r"LEFT\s+(OUTER\s+)?JOIN"),
        ],
        "solution": """SELECT
    s.sID,
    s.firstName,
    s.lastName,
    IFNULL(m.title, 'None') AS title,
    IFNULL(g.grade, 0) AS grade
FROM Student AS s
LEFT JOIN Grade AS g ON s.sID = g.sID
LEFT JOIN Module AS m ON g.mCode = m.mCode
ORDER BY s.sID ASC, title ASC;""",
    },
    {
        "id": "s8",
        "code": "S8",
        "category": "sql-select",
        "difficulty": "Hard",
        "filename": "query_exists.sql",
        "title": "Modules With All Passing Grades (EXISTS / NOT EXISTS)",
        "source": "W06 Lecture 09 Slides 14-16",
        "prompt": "List the `mCode` and `title` of every module that has at least one recorded grade AND no student scored below 50. Use correlated existence checks and order by `mCode ASC`.",
        "schema": "Module(mCode, title, credits)\nGrade(sID, mCode, grade)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": """SELECT m.mCode, m.title
FROM Module AS m
WHERE EXISTS (
    SELECT 1 FROM Grade AS g WHERE g.mCode = m.mCode
)
AND NOT EXISTS (
    SELECT 1 FROM Grade AS g WHERE g.mCode = m.mCode AND g.grade < 50
)
ORDER BY m.mCode ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses EXISTS", r"\bEXISTS\s*\("),
            ("Uses NOT EXISTS", r"NOT\s+EXISTS\s*\("),
        ],
        "solution": """SELECT m.mCode, m.title
FROM Module AS m
WHERE EXISTS (
    SELECT 1 FROM Grade AS g WHERE g.mCode = m.mCode
)
AND NOT EXISTS (
    SELECT 1 FROM Grade AS g WHERE g.mCode = m.mCode AND g.grade < 50
)
ORDER BY m.mCode ASC;""",
    },
    {
        "id": "s9",
        "code": "S9",
        "category": "sql-select",
        "difficulty": "Boss",
        "filename": "query_top_brand.sql",
        "title": "Highest-Spend Brand Per Customer",
        "source": "2023-24 Past Exam Q2c",
        "prompt": "For each customer who has made at least one purchase, return their `cName`, the `bCode` of the brand they spent the most money on in total, and that `totalSpend`. Exclude customers with no purchases and return one row per customer. Order by `cName ASC`.",
        "schema": "Customer(cID, cName)\nBrand(bCode, bName)\nPurchase(pID, cID, bCode, pItem, pCost)",
        "seedSql": PURCHASE_SEED,
        "expectedSql": """SELECT c.cName, p.bCode, SUM(p.pCost) AS totalSpend
FROM Customer AS c
JOIN Purchase AS p ON c.cID = p.cID
GROUP BY c.cID, c.cName, p.bCode
HAVING SUM(p.pCost) = (
    SELECT MAX(brandTotal)
    FROM (
        SELECT SUM(p2.pCost) AS brandTotal
        FROM Purchase AS p2
        WHERE p2.cID = c.cID
        GROUP BY p2.bCode
    )
)
ORDER BY c.cName ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses GROUP BY", r"GROUP\s+BY"),
            ("Uses SUM(", r"SUM\s*\("),
        ],
        "solution": """SELECT c.cName, p.bCode, SUM(p.pCost) AS totalSpend
FROM Customer AS c
JOIN Purchase AS p ON c.cID = p.cID
GROUP BY c.cID, c.cName, p.bCode
HAVING SUM(p.pCost) = (
    SELECT MAX(brandTotal)
    FROM (
        SELECT SUM(p2.pCost) AS brandTotal
        FROM Purchase AS p2
        WHERE p2.cID = c.cID
        GROUP BY p2.bCode
    )
)
ORDER BY c.cName ASC;""",
    },
    {
        "id": "s10",
        "code": "S10",
        "category": "sql-select",
        "difficulty": "Boss",
        "filename": "query_weighted_division.sql",
        "title": "All-Module Passing Students & Weighted Average",
        "source": "Relational Division + Weighted Aggregation",
        "prompt": "Find all students who have taken EVERY module in the `Module` table AND achieved at least 40 in every module. Return `sName`, credit-weighted average (`ROUND(SUM(mark * credits) * 1.0 / SUM(credits), 2)`), `MIN(mark)`, and `MAX(mark)`. Order by weighted average DESC, then `sName ASC`.",
        "schema": "Student(sID, sName)\nModule(mCode, mTitle, credits)\nMark(sID, mCode, mark)",
        "seedSql": TRANSCRIPT_SEED,
        "expectedSql": """SELECT
    s.sName,
    ROUND(SUM(mk.mark * mo.credits) * 1.0 / SUM(mo.credits), 2) AS weightedAvg,
    MIN(mk.mark) AS minMark,
    MAX(mk.mark) AS maxMark
FROM Student AS s
JOIN Mark AS mk ON s.sID = mk.sID
JOIN Module AS mo ON mk.mCode = mo.mCode
GROUP BY s.sID, s.sName
HAVING COUNT(DISTINCT mk.mCode) = (SELECT COUNT(*) FROM Module)
   AND MIN(mk.mark) >= 40
ORDER BY weightedAvg DESC, s.sName ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses COUNT(", r"COUNT\s*\("),
            ("Uses HAVING", r"\bHAVING\b"),
            ("Uses subquery SELECT COUNT", r"\(\s*SELECT\s+COUNT"),
        ],
        "solution": """SELECT
    s.sName,
    ROUND(SUM(mk.mark * mo.credits) * 1.0 / SUM(mo.credits), 2) AS weightedAvg,
    MIN(mk.mark) AS minMark,
    MAX(mk.mark) AS maxMark
FROM Student AS s
JOIN Mark AS mk ON s.sID = mk.sID
JOIN Module AS mo ON mk.mCode = mo.mCode
GROUP BY s.sID, s.sName
HAVING COUNT(DISTINCT mk.mCode) = (SELECT COUNT(*) FROM Module)
   AND MIN(mk.mark) >= 40
ORDER BY weightedAvg DESC, s.sName ASC;""",
    },
]


# ---------------------------------------------------------------------------
# Extra 5 SQL SELECT Questions (inspired by mock_quiz_app difficulty & traps)
# ---------------------------------------------------------------------------

EMP_MANAGER_SEED = """
CREATE TABLE Employee (
    eID INTEGER PRIMARY KEY,
    eName VARCHAR(40) NOT NULL,
    managerID INTEGER,
    FOREIGN KEY (managerID) REFERENCES Employee(eID)
);
INSERT INTO Employee VALUES (1, 'CEO Alice', NULL);
INSERT INTO Employee VALUES (2, 'VP Bob', 1);
INSERT INTO Employee VALUES (3, 'VP Carol', 1);
INSERT INTO Employee VALUES (4, 'Dev Dave', 2);
INSERT INTO Employee VALUES (5, 'Dev Eve', 2);
INSERT INTO Employee VALUES (6, 'QA Frank', 3);
"""

MUSIC_SEED = """
CREATE TABLE Artist (
    artistID INTEGER PRIMARY KEY,
    artistName VARCHAR(40) NOT NULL
);
CREATE TABLE Album (
    albumID INTEGER PRIMARY KEY,
    title VARCHAR(50) NOT NULL,
    artistID INTEGER NOT NULL,
    FOREIGN KEY (artistID) REFERENCES Artist(artistID)
);
CREATE TABLE Genre (
    genreID INTEGER PRIMARY KEY,
    gName VARCHAR(30) NOT NULL
);
CREATE TABLE Track (
    trackID INTEGER PRIMARY KEY,
    tName VARCHAR(50) NOT NULL,
    albumID INTEGER NOT NULL,
    genreID INTEGER NOT NULL,
    bytes INTEGER NOT NULL,
    FOREIGN KEY (albumID) REFERENCES Album(albumID),
    FOREIGN KEY (genreID) REFERENCES Genre(genreID)
);
CREATE TABLE Playlist (
    playlistID INTEGER PRIMARY KEY,
    pName VARCHAR(40) NOT NULL
);
CREATE TABLE PlaylistTrack (
    playlistID INTEGER NOT NULL,
    trackID INTEGER NOT NULL,
    PRIMARY KEY (playlistID, trackID),
    FOREIGN KEY (playlistID) REFERENCES Playlist(playlistID),
    FOREIGN KEY (trackID) REFERENCES Track(trackID)
);
INSERT INTO Artist VALUES (1, 'Aria');
INSERT INTO Artist VALUES (2, 'Bolt');
INSERT INTO Artist VALUES (3, 'Cobalt');
INSERT INTO Artist VALUES (4, 'Dormant');
INSERT INTO Genre VALUES (1, 'Rock');
INSERT INTO Genre VALUES (2, 'Jazz');
INSERT INTO Genre VALUES (3, 'Metal');
INSERT INTO Genre VALUES (4, 'Classical');
INSERT INTO Album VALUES (10, 'Night Echo', 1);
INSERT INTO Album VALUES (11, 'Thunder', 2);
INSERT INTO Album VALUES (12, 'Blue Mist', 1);
INSERT INTO Album VALUES (13, 'Iron Wave', 3);
INSERT INTO Track VALUES (101, 'Echo 1', 10, 2, 1000);
INSERT INTO Track VALUES (102, 'Echo 2', 10, 4, 2500);
INSERT INTO Track VALUES (103, 'Storm', 11, 1, 3000);
INSERT INTO Track VALUES (104, 'Calm', 12, 2, 3450);
INSERT INTO Track VALUES (105, 'Steel', 13, 3, 5000);
INSERT INTO Track VALUES (106, 'Rust', 13, 1, 4000);
INSERT INTO Playlist VALUES (1, 'Focus');
INSERT INTO Playlist VALUES (2, 'Heavy Mix');
INSERT INTO Playlist VALUES (3, 'Quiet Jazz');
INSERT INTO Playlist VALUES (4, 'Empty List');
INSERT INTO PlaylistTrack VALUES (1, 102);
INSERT INTO PlaylistTrack VALUES (1, 104);
INSERT INTO PlaylistTrack VALUES (2, 101);
INSERT INTO PlaylistTrack VALUES (2, 103);
INSERT INTO PlaylistTrack VALUES (3, 101);
"""

INVOICE_SEED = """
CREATE TABLE Customer (
    cID INTEGER PRIMARY KEY,
    cName VARCHAR(40) NOT NULL,
    country VARCHAR(30) NOT NULL
);
CREATE TABLE Invoice (
    invID INTEGER PRIMARY KEY,
    cID INTEGER NOT NULL,
    total REAL NOT NULL,
    FOREIGN KEY (cID) REFERENCES Customer(cID)
);
INSERT INTO Customer VALUES (1, 'Tom', 'UK');
INSERT INTO Customer VALUES (2, 'Emma', 'UK');
INSERT INTO Customer VALUES (3, 'Liam', 'Canada');
INSERT INTO Customer VALUES (4, 'Noah', 'Canada');
INSERT INTO Customer VALUES (5, 'Mia', 'Germany');
INSERT INTO Customer VALUES (6, 'Idle', 'Germany');
INSERT INTO Invoice VALUES (101, 1, 10.0);
INSERT INTO Invoice VALUES (102, 1, 30.0);
INSERT INTO Invoice VALUES (103, 2, 40.0);
INSERT INTO Invoice VALUES (104, 3, 50.0);
INSERT INTO Invoice VALUES (105, 3, 70.0);
INSERT INTO Invoice VALUES (106, 4, 20.0);
INSERT INTO Invoice VALUES (107, 5, 100.0);
"""

EXTRA_SQL_SELECT.extend([
    {
        "id": "s11",
        "code": "S11",
        "category": "sql-select",
        "difficulty": "Hard",
        "filename": "query_leaf_employees.sql",
        "title": "Non-Manager Employees (NULL Trap)",
        "source": "mock_quiz_app (Exam Group B / Mock 1)",
        "prompt": "Find all employees who do NOT manage any other employee. Return `eID` and `eName`, ordered by `eID ASC`. Watch out for NULL values in `managerID`.",
        "schema": "Employee(eID, eName, managerID)",
        "seedSql": EMP_MANAGER_SEED,
        "expectedSql": """SELECT eID, eName
FROM Employee
WHERE eID NOT IN (
    SELECT managerID FROM Employee WHERE managerID IS NOT NULL
)
ORDER BY eID ASC;""",
        "orderMatters": True,
        "solution": """SELECT eID, eName
FROM Employee
WHERE eID NOT IN (
    SELECT managerID FROM Employee WHERE managerID IS NOT NULL
)
ORDER BY eID ASC;""",
    },
    {
        "id": "s12",
        "code": "S12",
        "category": "sql-select",
        "difficulty": "Hard",
        "filename": "query_zero_preservation.sql",
        "title": "Distinct Genres per Artist (Zero Preservation)",
        "source": "mock_quiz_app (Exam Group B / Mock 1)",
        "prompt": "Return every artist's `artistName` along with the count of distinct genres (`genreCount`) across all of their tracks. Artists with no albums or tracks must still appear with a count of `0`. Order by `genreCount DESC, artistName ASC`.",
        "schema": "Artist(artistID, artistName)\nAlbum(albumID, title, artistID)\nTrack(trackID, tName, albumID, genreID, bytes)",
        "seedSql": MUSIC_SEED,
        "expectedSql": """SELECT a.artistName, COUNT(DISTINCT t.genreID) AS genreCount
FROM Artist AS a
LEFT JOIN Album AS al ON a.artistID = al.artistID
LEFT JOIN Track AS t ON al.albumID = t.albumID
GROUP BY a.artistID, a.artistName
ORDER BY genreCount DESC, a.artistName ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses LEFT JOIN", r"LEFT\s+(OUTER\s+)?JOIN"),
            ("Uses COUNT(DISTINCT", r"COUNT\s*\(\s*DISTINCT"),
        ],
        "solution": """SELECT a.artistName, COUNT(DISTINCT t.genreID) AS genreCount
FROM Artist AS a
LEFT JOIN Album AS al ON a.artistID = al.artistID
LEFT JOIN Track AS t ON al.albumID = t.albumID
GROUP BY a.artistID, a.artistName
ORDER BY genreCount DESC, a.artistName ASC;""",
    },
    {
        "id": "s13",
        "code": "S13",
        "category": "sql-select",
        "difficulty": "Boss",
        "filename": "query_isolated_playlists.sql",
        "title": "Playlists Isolated from Rock and Metal",
        "source": "mock_quiz_app (Mock Exam 2)",
        "prompt": "Find all playlists that contain NO tracks belonging to the genres `'Rock'` or `'Metal'` (empty playlists should also be included). Return `playlistID` and `pName`, ordered by `playlistID ASC`.",
        "schema": "Playlist(playlistID, pName)\nPlaylistTrack(playlistID, trackID)\nTrack(trackID, tName, albumID, genreID, bytes)\nGenre(genreID, gName)",
        "seedSql": MUSIC_SEED,
        "expectedSql": """SELECT p.playlistID, p.pName
FROM Playlist AS p
WHERE p.playlistID NOT IN (
    SELECT pt.playlistID
    FROM PlaylistTrack AS pt
    JOIN Track AS t ON pt.trackID = t.trackID
    JOIN Genre AS g ON t.genreID = g.genreID
    WHERE g.gName IN ('Rock', 'Metal')
)
ORDER BY p.playlistID ASC;""",
        "orderMatters": True,
        "solution": """SELECT p.playlistID, p.pName
FROM Playlist AS p
WHERE p.playlistID NOT IN (
    SELECT pt.playlistID
    FROM PlaylistTrack AS pt
    JOIN Track AS t ON pt.trackID = t.trackID
    JOIN Genre AS g ON t.genreID = g.genreID
    WHERE g.gName IN ('Rock', 'Metal')
)
ORDER BY p.playlistID ASC;""",
    },
    {
        "id": "s14",
        "code": "S14",
        "category": "sql-select",
        "difficulty": "Boss",
        "filename": "query_country_mean_avg.sql",
        "title": "Country Average of Customer Mean Spending",
        "source": "mock_quiz_app (Mock Exam 2)",
        "prompt": "Compute each customer's average invoice total (ignoring customers with no invoices), then compute the average of those customer means per country rounded to 2 decimal places. Return `country` and `avgCustomerMean`, ordered by `avgCustomerMean DESC, country ASC`.",
        "schema": "Customer(cID, cName, country)\nInvoice(invID, cID, total)",
        "seedSql": INVOICE_SEED,
        "expectedSql": """SELECT country, ROUND(AVG(custAvg), 2) AS avgCustomerMean
FROM (
    SELECT c.cID, c.country, AVG(i.total) AS custAvg
    FROM Customer AS c
    JOIN Invoice AS i ON c.cID = i.cID
    GROUP BY c.cID, c.country
)
GROUP BY country
ORDER BY avgCustomerMean DESC, country ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses nested aggregation (AVG)", r"AVG\s*\("),
        ],
        "solution": """SELECT country, ROUND(AVG(custAvg), 2) AS avgCustomerMean
FROM (
    SELECT c.cID, c.country, AVG(i.total) AS custAvg
    FROM Customer AS c
    JOIN Invoice AS i ON c.cID = i.cID
    GROUP BY c.cID, c.country
)
GROUP BY country
ORDER BY avgCustomerMean DESC, country ASC;""",
    },
    {
        "id": "s15",
        "code": "S15",
        "category": "sql-select",
        "difficulty": "Boss",
        "filename": "query_closest_albums.sql",
        "title": "Closest Album Total Size Difference",
        "source": "mock_quiz_app (Exam Group B / Mock 1)",
        "prompt": "Calculate the total track `bytes` for each album, then find the pair of distinct albums with the smallest difference in total bytes (`ABS(size1 - size2)`). Return one row: `album1`, `album2` (with `album1 < album2` alphabetically), and `sizeDiff`.",
        "schema": "Album(albumID, title, artistID)\nTrack(trackID, tName, albumID, genreID, bytes)",
        "seedSql": MUSIC_SEED,
        "expectedSql": """WITH AlbumSizes AS (
    SELECT a.albumID, a.title, SUM(t.bytes) AS totalBytes
    FROM Album AS a
    JOIN Track AS t ON a.albumID = t.albumID
    GROUP BY a.albumID, a.title
)
SELECT
    a1.title AS album1,
    a2.title AS album2,
    ABS(a1.totalBytes - a2.totalBytes) AS sizeDiff
FROM AlbumSizes AS a1
JOIN AlbumSizes AS a2 ON a1.title < a2.title
ORDER BY sizeDiff ASC, album1 ASC, album2 ASC
LIMIT 1;""",
        "orderMatters": True,
        "solution": """WITH AlbumSizes AS (
    SELECT a.albumID, a.title, SUM(t.bytes) AS totalBytes
    FROM Album AS a
    JOIN Track AS t ON a.albumID = t.albumID
    GROUP BY a.albumID, a.title
)
SELECT
    a1.title AS album1,
    a2.title AS album2,
    ABS(a1.totalBytes - a2.totalBytes) AS sizeDiff
FROM AlbumSizes AS a1
JOIN AlbumSizes AS a2 ON a1.title < a2.title
ORDER BY sizeDiff ASC, album1 ASC, album2 ASC
LIMIT 1;""",
    },
])


# ---------------------------------------------------------------------------
# Extra 10 SQL Questions (5 SELECT + 2 CREATE + 3 UPDATE/DELETE) -> 55 Total
# ---------------------------------------------------------------------------

UNIVERSITY_DEPT_SEED = """
CREATE TABLE Department (
    deptID INTEGER PRIMARY KEY,
    deptName VARCHAR(40) NOT NULL
);
CREATE TABLE Instructor (
    iID INTEGER PRIMARY KEY,
    iName VARCHAR(40) NOT NULL,
    deptID INTEGER NOT NULL,
    salary REAL NOT NULL,
    FOREIGN KEY (deptID) REFERENCES Department(deptID)
);
CREATE TABLE Advisor (
    aID INTEGER PRIMARY KEY,
    aName VARCHAR(40) NOT NULL
);
CREATE TABLE UniStudent (
    sID INTEGER PRIMARY KEY,
    sName VARCHAR(40) NOT NULL,
    deptID INTEGER NOT NULL,
    advisorID INTEGER,
    credits INTEGER NOT NULL,
    FOREIGN KEY (deptID) REFERENCES Department(deptID),
    FOREIGN KEY (advisorID) REFERENCES Advisor(aID)
);
INSERT INTO Department VALUES (1, 'Computer Science');
INSERT INTO Department VALUES (2, 'Mathematics');
INSERT INTO Department VALUES (3, 'Philosophy');
INSERT INTO Instructor VALUES (1, 'Dr Pike', 1, 90000);
INSERT INTO Instructor VALUES (2, 'Dr Mao', 1, 88000);
INSERT INTO Instructor VALUES (3, 'Dr Euler', 2, 95000);
INSERT INTO Advisor VALUES (10, 'Prof Ada');
INSERT INTO Advisor VALUES (11, 'Prof Alan');
INSERT INTO UniStudent VALUES (1, 'Alice', 1, 10, 120);
INSERT INTO UniStudent VALUES (2, 'Bob', 1, NULL, 95);
INSERT INTO UniStudent VALUES (3, 'Carol', 2, 11, 110);
INSERT INTO UniStudent VALUES (4, 'Dave', 2, NULL, 60);
INSERT INTO UniStudent VALUES (5, 'Eve', 3, NULL, 80);
"""

EXTRA_PRODUCTS_SEED = """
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
    FOREIGN KEY (pID) REFERENCES Product(pID)
);
INSERT INTO Product VALUES (1, 'Desk', 'Furniture', 100.0);
INSERT INTO Product VALUES (2, 'Eraser', 'Stationery', 5.0);
INSERT INTO Product VALUES (3, 'Monitor', 'Electronics', 250.0);
INSERT INTO Product VALUES (4, 'Obsolete Cable', 'Electronics', 15.0);
INSERT INTO Product VALUES (5, 'Pen', 'Stationery', 2.0);
INSERT INTO Sale VALUES (1, 1, 12);
INSERT INTO Sale VALUES (1, 2, 5);
INSERT INTO Sale VALUES (2, 3, 6);
INSERT INTO Sale VALUES (3, 5, 20);
"""

EXTRA_SQL_SELECT.extend([
    {
        "id": "s16",
        "code": "S16",
        "category": "sql-select",
        "difficulty": "Foundation",
        "filename": "query_senior_students.sql",
        "title": "Senior Students Credit Threshold",
        "source": "mock_quiz_app (Practice Bank)",
        "prompt": "Find all university students in `UniStudent` who have at least `90` credits OR belong to department `1` with at least `60` credits. Return `sID`, `sName`, and `credits`, ordered by `credits DESC, sName ASC`.",
        "schema": "UniStudent(sID, sName, deptID, advisorID, credits)",
        "seedSql": UNIVERSITY_DEPT_SEED,
        "expectedSql": """SELECT sID, sName, credits
FROM UniStudent
WHERE credits >= 90 OR (deptID = 1 AND credits >= 60)
ORDER BY credits DESC, sName ASC;""",
        "orderMatters": True,
        "solution": """SELECT sID, sName, credits
FROM UniStudent
WHERE credits >= 90 OR (deptID = 1 AND credits >= 60)
ORDER BY credits DESC, sName ASC;""",
    },
    {
        "id": "s17",
        "code": "S17",
        "category": "sql-select",
        "difficulty": "Exam-style",
        "filename": "query_dept_headcount.sql",
        "title": "Department Faculty Headcount (Zero Preservation)",
        "source": "mock_quiz_app (Practice Bank)",
        "prompt": "Return every department's `deptName` and the number of instructors (`headcount`) in that department. Departments with zero instructors must still appear with `0`. Order by `headcount DESC, deptName ASC`.",
        "schema": "Department(deptID, deptName)\nInstructor(iID, iName, deptID, salary)",
        "seedSql": UNIVERSITY_DEPT_SEED,
        "expectedSql": """SELECT d.deptName, COUNT(i.iID) AS headcount
FROM Department AS d
LEFT JOIN Instructor AS i ON d.deptID = i.deptID
GROUP BY d.deptID, d.deptName
ORDER BY headcount DESC, d.deptName ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses LEFT JOIN", r"LEFT\s+(OUTER\s+)?JOIN"),
            ("Uses COUNT(", r"COUNT\s*\("),
        ],
        "solution": """SELECT d.deptName, COUNT(i.iID) AS headcount
FROM Department AS d
LEFT JOIN Instructor AS i ON d.deptID = i.deptID
GROUP BY d.deptID, d.deptName
ORDER BY headcount DESC, d.deptName ASC;""",
    },
    {
        "id": "s18",
        "code": "S18",
        "category": "sql-select",
        "difficulty": "Hard",
        "filename": "query_unadvised.sql",
        "title": "Unadvised Students Across Departments",
        "source": "mock_quiz_app (Practice Bank)",
        "prompt": "List all students who currently do NOT have an assigned advisor (`advisorID IS NULL`), returning `sName` and their department's `deptName`. Order by `deptName ASC, sName ASC`.",
        "schema": "UniStudent(sID, sName, deptID, advisorID, credits)\nDepartment(deptID, deptName)",
        "seedSql": UNIVERSITY_DEPT_SEED,
        "expectedSql": """SELECT s.sName, d.deptName
FROM UniStudent AS s
JOIN Department AS d ON s.deptID = d.deptID
WHERE s.advisorID IS NULL
ORDER BY d.deptName ASC, s.sName ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses IS NULL", r"IS\s+NULL"),
        ],
        "solution": """SELECT s.sName, d.deptName
FROM UniStudent AS s
JOIN Department AS d ON s.deptID = d.deptID
WHERE s.advisorID IS NULL
ORDER BY d.deptName ASC, s.sName ASC;""",
    },
    {
        "id": "s19",
        "code": "S19",
        "category": "sql-select",
        "difficulty": "Hard",
        "filename": "query_grade_tiers.sql",
        "title": "Grade Band Classification (CASE WHEN)",
        "source": "mock_quiz_app (Practice Bank)",
        "prompt": "Classify every row in `Grade` into bands: `'First'` (`>= 70`), `'Merit'` (`60–69`), `'Pass'` (`40–59`), or `'Fail'` (`< 40`). Return `band` and `gradeCount` (number of rows in each band present in the data), ordered by `gradeCount DESC, band ASC`.",
        "schema": "Grade(sID, mCode, grade)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": """SELECT
    CASE
        WHEN grade >= 70 THEN 'First'
        WHEN grade >= 60 THEN 'Merit'
        WHEN grade >= 40 THEN 'Pass'
        ELSE 'Fail'
    END AS band,
    COUNT(*) AS gradeCount
FROM Grade
GROUP BY band
ORDER BY gradeCount DESC, band ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses CASE WHEN", r"\bCASE\b[\s\S]*\bWHEN\b"),
        ],
        "solution": """SELECT
    CASE
        WHEN grade >= 70 THEN 'First'
        WHEN grade >= 60 THEN 'Merit'
        WHEN grade >= 40 THEN 'Pass'
        ELSE 'Fail'
    END AS band,
    COUNT(*) AS gradeCount
FROM Grade
GROUP BY band
ORDER BY gradeCount DESC, band ASC;""",
    },
    {
        "id": "s20",
        "code": "S20",
        "category": "sql-select",
        "difficulty": "Boss",
        "filename": "query_max_avg_genre.sql",
        "title": "Genre With Highest Average Track Size (Tie-Safe)",
        "source": "mock_quiz_app (Exam Group B / Mock 1)",
        "prompt": "Find the genre(s) with the highest average track size (`bytes`). Return `gName` and `avgBytes` rounded to 2 decimal places. Handle potential ties using a subquery rather than relying on `LIMIT 1`.",
        "schema": "Genre(genreID, gName)\nTrack(trackID, tName, albumID, genreID, bytes)",
        "seedSql": MUSIC_SEED,
        "expectedSql": """SELECT g.gName, ROUND(AVG(t.bytes), 2) AS avgBytes
FROM Genre AS g
JOIN Track AS t ON g.genreID = t.genreID
GROUP BY g.genreID, g.gName
HAVING AVG(t.bytes) = (
    SELECT MAX(gAvg)
    FROM (
        SELECT AVG(bytes) AS gAvg
        FROM Track
        GROUP BY genreID
    )
)
ORDER BY g.gName ASC;""",
        "orderMatters": True,
        "requiredPatterns": [
            ("Uses HAVING", r"\bHAVING\b"),
            ("Uses subquery MAX", r"SELECT\s+MAX\s*\("),
        ],
        "solution": """SELECT g.gName, ROUND(AVG(t.bytes), 2) AS avgBytes
FROM Genre AS g
JOIN Track AS t ON g.genreID = t.genreID
GROUP BY g.genreID, g.gName
HAVING AVG(t.bytes) = (
    SELECT MAX(gAvg)
    FROM (
        SELECT AVG(bytes) AS gAvg
        FROM Track
        GROUP BY genreID
    )
)
ORDER BY g.gName ASC;""",
    },
])

EXTRA_SQL_CREATE = [
    {
        "id": "c6",
        "code": "C6",
        "category": "sql-create",
        "difficulty": "Hard",
        "filename": "library.sql",
        "title": "University Library Borrowing Schema",
        "source": "W05 Lecture 07 (Extended Constraints)",
        "prompt": "Create a SQLite library schema with `Member(memberID INTEGER PRIMARY KEY, name VARCHAR(60) NOT NULL, email VARCHAR(100) NOT NULL UNIQUE)`, `Book(isbn CHAR(13) PRIMARY KEY, title VARCHAR(120) NOT NULL, copies INTEGER NOT NULL DEFAULT 1 CHECK (copies >= 0))`, and `Loan(loanID INTEGER PRIMARY KEY, memberID INTEGER NOT NULL, isbn CHAR(13) NOT NULL, dueDate TEXT NOT NULL)` referencing `Member(memberID)` (`ON DELETE CASCADE`) and `Book(isbn)` (`ON DELETE RESTRICT`).",
        "solution": """PRAGMA foreign_keys = ON;

CREATE TABLE Member (
    memberID INTEGER PRIMARY KEY,
    name VARCHAR(60) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE Book (
    isbn CHAR(13) PRIMARY KEY,
    title VARCHAR(120) NOT NULL,
    copies INTEGER NOT NULL DEFAULT 1 CHECK (copies >= 0)
);

CREATE TABLE Loan (
    loanID INTEGER PRIMARY KEY,
    memberID INTEGER NOT NULL,
    isbn CHAR(13) NOT NULL,
    dueDate TEXT NOT NULL,
    FOREIGN KEY (memberID) REFERENCES Member(memberID)
        ON DELETE CASCADE,
    FOREIGN KEY (isbn) REFERENCES Book(isbn)
        ON DELETE RESTRICT
);""",
    },
    {
        "id": "c7",
        "code": "C7",
        "category": "sql-create",
        "difficulty": "Boss",
        "filename": "org_projects.sql",
        "title": "Self-Referencing Employees & Projects",
        "source": "W05 Lecture 07 (Self-FK + Junction)",
        "prompt": "Create a SQLite schema with a self-referencing `Employee(empID INTEGER PRIMARY KEY, empName VARCHAR(60) NOT NULL, managerID INTEGER, salary REAL NOT NULL CHECK (salary > 0))` where `managerID` references `Employee(empID)` (`ON DELETE SET NULL`), `Project(projID INTEGER PRIMARY KEY, projTitle VARCHAR(100) NOT NULL UNIQUE)`, and `Assignment(empID INTEGER NOT NULL, projID INTEGER NOT NULL, hours INTEGER NOT NULL CHECK (hours > 0), PRIMARY KEY (empID, projID))` with cascading foreign keys to both `Employee` and `Project`.",
        "solution": """PRAGMA foreign_keys = ON;

CREATE TABLE Employee (
    empID INTEGER PRIMARY KEY,
    empName VARCHAR(60) NOT NULL,
    managerID INTEGER,
    salary REAL NOT NULL CHECK (salary > 0),
    FOREIGN KEY (managerID) REFERENCES Employee(empID)
        ON DELETE SET NULL
);

CREATE TABLE Project (
    projID INTEGER PRIMARY KEY,
    projTitle VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE Assignment (
    empID INTEGER NOT NULL,
    projID INTEGER NOT NULL,
    hours INTEGER NOT NULL CHECK (hours > 0),
    PRIMARY KEY (empID, projID),
    FOREIGN KEY (empID) REFERENCES Employee(empID)
        ON DELETE CASCADE,
    FOREIGN KEY (projID) REFERENCES Project(projID)
        ON DELETE CASCADE
);""",
    },
]

EXTRA_SQL_DML = [
    {
        "id": "d6",
        "code": "D6",
        "category": "sql-dml",
        "difficulty": "Exam-style",
        "filename": "update_tiered.sql",
        "title": "Tiered Grade Adjustment (CASE WHEN)",
        "source": "W07 Lecture 10 (Conditional UPDATE)",
        "prompt": "Apply a single conditional update to `Grade`: add `5` marks if `grade < 40`, add `2` marks if `grade` is between `40` and `69` (inclusive), and leave grades `>= 70` unchanged.",
        "schema": "Grade(sID, mCode, grade)",
        "seedSql": STUDENT_MODULE_GRADE_SEED,
        "expectedSql": """UPDATE Grade
SET grade = CASE
    WHEN grade < 40 THEN grade + 5
    WHEN grade <= 69 THEN grade + 2
    ELSE grade
END;""",
        "verifyTables": ["Grade"],
        "requiredPatterns": [
            ("Uses UPDATE Grade SET", r"UPDATE\s+Grade\s+SET"),
            ("Uses CASE WHEN", r"\bCASE\b[\s\S]*\bWHEN\b"),
        ],
        "solution": """UPDATE Grade
SET grade = CASE
    WHEN grade < 40 THEN grade + 5
    WHEN grade <= 69 THEN grade + 2
    ELSE grade
END;""",
    },
    {
        "id": "d7",
        "code": "D7",
        "category": "sql-dml",
        "difficulty": "Hard",
        "filename": "delete_small_stationery.sql",
        "title": "DELETE Small Stationery Sales (Subquery)",
        "source": "W07 Lecture 10 (DELETE with Subquery)",
        "prompt": "Delete all rows from `Sale` where `quantity < 10` AND the referenced product belongs to category `'Stationery'`.",
        "schema": "Product(pID, pName, category, price)\nSale(sID, pID, quantity)",
        "seedSql": EXTRA_PRODUCTS_SEED,
        "expectedSql": """DELETE FROM Sale
WHERE quantity < 10
  AND pID IN (
      SELECT pID FROM Product WHERE category = 'Stationery'
  );""",
        "verifyTables": ["Sale", "Product"],
        "requiredPatterns": [
            ("Uses DELETE FROM Sale", r"DELETE\s+FROM\s+Sale"),
            ("Uses subquery", r"\bSELECT\b"),
        ],
        "solution": """DELETE FROM Sale
WHERE quantity < 10
  AND pID IN (
      SELECT pID FROM Product WHERE category = 'Stationery'
  );""",
    },
    {
        "id": "d8",
        "code": "D8",
        "category": "sql-dml",
        "difficulty": "Boss",
        "filename": "reprice_and_prune.sql",
        "title": "Reprice Top Products & Delete Unsold Items",
        "source": "W07 Lecture 10 (Multi-Statement DML)",
        "prompt": "Write two SQL statements: (1) increase `price` by 15% (`ROUND(price * 1.15, 2)`) for every `Product` whose total sales revenue (`SUM(quantity * price)`) exceeds `1000`; (2) delete every `Product` that has NEVER appeared in `Sale`.",
        "schema": "Product(pID, pName, category, price)\nSale(sID, pID, quantity)",
        "seedSql": EXTRA_PRODUCTS_SEED,
        "expectedSql": """UPDATE Product
SET price = ROUND(price * 1.15, 2)
WHERE pID IN (
    SELECT p.pID
    FROM Product AS p
    JOIN Sale AS sa ON p.pID = sa.pID
    GROUP BY p.pID
    HAVING SUM(sa.quantity * p.price) > 1000
);
DELETE FROM Product
WHERE pID NOT IN (
    SELECT DISTINCT pID FROM Sale
);""",
        "verifyTables": ["Product", "Sale"],
        "requiredPatterns": [
            ("Uses UPDATE Product", r"UPDATE\s+Product"),
            ("Uses DELETE FROM Product", r"DELETE\s+FROM\s+Product"),
        ],
        "solution": """UPDATE Product
SET price = ROUND(price * 1.15, 2)
WHERE pID IN (
    SELECT p.pID
    FROM Product AS p
    JOIN Sale AS sa ON p.pID = sa.pID
    GROUP BY p.pID
    HAVING SUM(sa.quantity * p.price) > 1000
);
DELETE FROM Product
WHERE pID NOT IN (
    SELECT DISTINCT pID FROM Sale
);""",
    },
]
