from bank import item, short


def case(path, expected="", *, data=None, status=200, **extras):
    return dict(path=path, expected=expected, data=data, status=status, **extras)


def route(code, level, marks, source, topic, title, prompt, solution, cases, **options):
    prompt += "\nSubmit app.py with imports and a Flask instance called app. Do not start the server. Return the exact text shown unless a template or redirect is requested."
    if options.get("db"):
        prompt += "\nUse sqlite3 with desk.db in the current directory. Bind user values as SQL parameters and close the connection on every path."
    return item(code, level, marks, source, topic, title, prompt, solution,
                kind="flask", cases=cases, **options)


DESK = """CREATE TABLE Pass(passID INTEGER PRIMARY KEY, reader TEXT NOT NULL,
    room TEXT NOT NULL, UNIQUE(reader, room));
INSERT INTO Pass VALUES (1,'Ada','E1'), (2,'Bo','E2'), (3,'Ada','W3'),
    (4,'O''Neil','N9'), (5,'Mia','E1');"""
FORM = """<form action="/check" method="post">
  <label for="id">Name</label><input id="id" name="who">
  <label for="r">Room</label><input id="r" name="where">
  <input type="submit" value="Check">
</form>
Pass(passID, reader, room)"""
BASE = "<main>{% block content %}{% endblock %}</main>"

FLASK = [
    short("F1", 1, 3, "L14 pp.5–10, 39 · L15 p.6", "Web application · framework · project structure",
          "A live departure board",
          "Why use a web application instead of a fixed HTML file for live departures? Name the Python framework used in this module and one job it performs. Give the default project paths for a Jinja file board.html and a stylesheet board.css.",
          "The server can query the database and generate a current page for each request. Flask routes URLs to functions. Use templates/board.html and static/board.css.",
          ("Dynamic data", "database|current|live|dynamic|up.to.date|chang"), ("Framework and purpose", "flask", "rout|request|template|url"),
          ("Project layout", "templates/board.html", "static/board.css")),
    short("F2", 1, 3, "L14 pp.10–16", "Python · dynamic types · loops · functions",
          "Trace the ticket counter",
          "Write the printed value, the type of x after the last assignment and the value returned by report, in order. Why can x change type? Name the immutable sequence type used for each pair.",
          "5, str, None. Python is dynamically typed. Each pair is a tuple.",
          ("Trace", r"\b5\b.*\bstr(?:ing)?\b.*\bnone\b"), ("Typing and sequence", "dynamic", "tuple"),
          schema="""def report(rows):
    totals = {}
    for key, n in rows:
        totals[key] = totals.get(key, 0) + n
    x = totals['A']
    while x < 5:
        x += 1
    x = str(x)
    print(x)
report([('A', 1), ('B', 8), ('A', 2)])"""),
    route("F3", 1, 4, "L14 pp.18–23", "GET · query strings · default route",
          "Catalogue search",
          'GET /find reads the query parameter q. Return "Title: X" for non-empty X, otherwise "All titles". POST must receive 405.',
          """from flask import Flask, request
app = Flask(__name__)

@app.route('/find')
def find():
    title = request.args.get('q')
    return 'Title: ' + title if title else 'All titles'""",
          [case("/find", "All titles"), case("/find?q=", "All titles"),
           case("/find?q=The+Sea", "Title: The Sea"), case("/find", data={}, status=405)]),
    route("F4", 2, 7, "L14 pp.21–24 · 22/23 Q1d", "POST · name vs id · missing data",
          "Register a boat",
          'The fragment below is part of a regatta site. Write the POST-only handler. Remove surrounding spaces. Return "Boat: X" for a supplied name X and "Name required." if blank or omitted.',
          """from flask import Flask, request
app = Flask(__name__)

@app.post('/launch')
def launch():
    boat = request.form.get('vessel', '').strip()
    return 'Boat: ' + boat if boat else 'Name required.'""",
          [case("/launch", status=405), case("/launch", "Name required.", data={}),
           case("/launch", "Name required.", data={"vessel": "   "}),
           case("/launch", "Boat: Blue Jay", data={"vessel": " Blue Jay ", "boat": "Red"})],
          schema="""<form action="/launch" method="post">
  <label for="boat">Boat name</label>
  <input id="boat" name="vessel" type="text">
  <input type="submit" value="Enter">
</form>"""),
    route("F5", 2, 7, "L14 pp.12, 21–24 · 23/24 Q1d", "Branch order · integer conversion · validation",
          "Reading room reservations",
          'Write the POST-only route for this form. Trim both values. The seat count is missing, blank or a whole number.\nIf no count is supplied, return "How many seats?". For fewer than 1 or more than 6 return "Choose 1 to 6.".\nOtherwise return "X: N seats" using the name X and integer count N. Use "Guest" for a missing or blank name. Always use the plural.',
          """from flask import Flask, request
app = Flask(__name__)

@app.post('/reserve')
def reserve():
    name = request.form.get('reader', '').strip() or 'Guest'
    raw = request.form.get('seats', '').strip()
    if not raw:
        return 'How many seats?'
    n = int(raw)
    if n < 1 or n > 6:
        return 'Choose 1 to 6.'
    return f'{name}: {n} seats'""",
          [case("/reserve", status=405), case("/reserve", "How many seats?", data={}),
           case("/reserve", "How many seats?", data={"reader":"Jo","seats":""}),
           *[case("/reserve", out, data={"reader":name,"seats":n}) for name,n,out in [
               ("A","0","Choose 1 to 6."), ("","7","Choose 1 to 6."), ("  ","1","Guest: 1 seats"),
               (" Bo ","06","Bo: 6 seats"), ("Li","3","Li: 3 seats")]]],
          schema="""<form action="/reserve" method="post">
  <input type="text" id="who" name="reader">
  <input type="number" id="qty" name="seats">
  <input type="submit" value="Reserve">
</form>"""),
    route("F6", 2, 5, "L14 pp.21–24", "GET and POST · repeated form keys",
          "Choose a walking route",
          'GET /walk returns "Choose stops". On POST to the same URL return all checked stop values in submission order separated by " / ", or "No stops" if none. Ignore any query string on POST.',
          """from flask import Flask, request
app = Flask(__name__)

@app.route('/walk', methods=['GET', 'POST'])
def walk():
    if request.method == 'GET':
        return 'Choose stops'
    return ' / '.join(request.form.getlist('stop')) or 'No stops'""",
          [case("/walk","Choose stops"), case("/walk?stop=Lake","No stops",data={}),
           case("/walk","Pier / Arch",data={"stop":["Pier","Arch"]}), case("/walk","Lake",data={"stop":"Lake"})],
          schema="""<form method="post" action="/walk">
  <input type="checkbox" name="stop" value="Pier">
  <input type="checkbox" name="stop" value="Lake">
  <input type="checkbox" name="stop" value="Arch">
  <input type="submit">
</form>"""),
    route("F7", 2, 5, "L14 pp.18–20", "Path variables · string, int and float converters",
          "Hire charges",
          'GET /hire/<item>/<hours>/<rate> takes one word, a positive integer and a positive decimal with a point, respectively. Return "item costs total" with exactly two decimal places. A fractional hour or a rate without a decimal point should fail routing (404).',
          """from flask import Flask
app = Flask(__name__)

@app.route('/hire/<item>/<int:hours>/<float:rate>')
def hire(item, hours, rate):
    return f'{item} costs {hours * rate:.2f}'""",
          [case("/hire/bike/3/2.5","bike costs 7.50"), case("/hire/boat/2/11.25","boat costs 22.50"),
           case("/hire/bike/1.5/2.0",status=404), case("/hire/bike/3/2",status=404)]),
    route("F8", 2, 5, "L14 pp.25–27", "url_for · redirect · abort",
          "Relocated exhibits",
          'GET /old/<int:n> must redirect with status 302 to the corresponding /exhibit/<int:n> URL built with url_for. The latter returns "Exhibit N" using n for N if n is 1 to 20 inclusive. Otherwise abort with 404.',
          """from flask import Flask, redirect, url_for, abort
app = Flask(__name__)

@app.get('/old/<int:n>')
def old(n):
    return redirect(url_for('show', n=n))

@app.get('/exhibit/<int:n>')
def show(n):
    if not 1 <= n <= 20:
        abort(404)
    return f'Exhibit {n}'""",
          [case("/old/8",status=302,location="/exhibit/8"), case("/old/20",status=302,location="/exhibit/20"),
           case("/exhibit/1","Exhibit 1"), case("/exhibit/20","Exhibit 20"),
           case("/exhibit/0",status=404), case("/exhibit/21",status=404)], calls=["url_for","abort"]),
    item("F9", 3, 6, "L14 pp.25, 29–35, 39 · L15 p.25", "Jinja · extends · block · for · if · static URLs",
         "The reserve list",
         'Submit only templates/list.html. Extend base.html, overriding content. First link to static/map.pdf with text "Map" using url_for. Then display names in order in one unordered list, one list item per name. For an empty list replace the entire list with a paragraph reading "Nobody". Keep HTML escaping enabled.',
         """{% extends "base.html" %}
{% block content %}
<a href="{{ url_for('static', filename='map.pdf') }}">Map</a>
{% if names %}
<ul>{% for name in names %}<li>{{ name }}</li>{% endfor %}</ul>
{% else %}
<p>Nobody</p>
{% endif %}
{% endblock %}""", kind="template", schema="base.html\n"+BASE+"\n\nContext: names is a list of strings.",
         base=BASE),
    route("F10", 3, 6, "L14 pp.26, 36–38", "Session key · flash · redirect · consume once",
          "A one-off receipt",
          'Configure a secret key. POST /send must flash "Request sent" and redirect (302) to /inbox. GET /inbox must render the supplied inbox.html. The notice must appear only on the first visit after sending.',
          """from flask import Flask, flash, render_template, redirect
import secrets
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

@app.post('/send')
def send():
    flash('Request sent')
    return redirect('/inbox')

@app.get('/inbox')
def inbox():
    return render_template('inbox.html')""",
          [case("/inbox","Inbox",template="inbox.html"), case("/send",data={},status=302,location="/inbox"),
           case("/inbox","Inbox Request sent",template="inbox.html"), case("/inbox","Inbox",template="inbox.html")],
          calls=["flash"], templates={"inbox.html":"Inbox{% with messages = get_flashed_messages() %}{% for m in messages %} {{ m }}{% endfor %}{% endwith %}"}),
    route("F11", 3, 7, "L14 pp.23–24 · L15 pp.9–19 · 24/25 A4", "Pair lookup · placeholders · fetchone · SQL injection",
          "Can this reader enter?",
          'Implement the POST-only handler for the form below. Strip spaces from both ends. If either field is absent or blank return "Both values required.". Return "Admit." only when the same row contains both values. Otherwise return "No pass.".',
          """from flask import Flask, request
import sqlite3
app = Flask(__name__)

@app.post('/check')
def check():
    name = request.form.get('who', '').strip()
    room = request.form.get('where', '').strip()
    if not name or not room:
        return 'Both values required.'
    db = sqlite3.connect('desk.db')
    try:
        found = db.execute('SELECT 1 FROM Pass WHERE reader=? AND room=?',
                           (name, room)).fetchone()
        return 'Admit.' if found else 'No pass.'
    finally:
        db.close()""",
          [case("/check",status=405), case("/check","Both values required.",data={"who":"Ada"}),
           case("/check","Both values required.",data={"where":"E1","who":"  "}),
           *[case("/check",answer,data={"who":name,"where":room}, bound=[name.strip(),room.strip()])
             for name,room,answer in [("Ada "," W3","Admit."), ("Bo","E1","No pass."),
                                     ("O'Neil","N9","Admit."), ("Mia","Z4","No pass.")]]],
          schema=FORM, db=DESK),
    route("F12", 3, 7, "L15 pp.9–12, 20–25", "sqlite3.Row · fetchall · render_template",
          "Door list",
          'GET /door/<room> renders door.html with rows containing all matching Pass records, ordered by reader ascending. Supply sqlite3.Row objects so the template can use column names. An unknown room must still render the template.',
          """from flask import Flask, render_template
import sqlite3
app = Flask(__name__)

@app.get('/door/<room>')
def door(room):
    db = sqlite3.connect('desk.db')
    try:
        db.row_factory = sqlite3.Row
        cur = db.cursor()
        cur.execute('SELECT * FROM Pass WHERE room=? ORDER BY reader', (room,))
        rows = cur.fetchall()
        return render_template('door.html', rows=rows)
    finally:
        db.close()""",
          [case("/door/"+r,body,template="door.html",bound=[r],rows=True)
           for r,body in [("E1","<ul><li>Ada</li><li>Mia</li></ul>"),("E2","<ul><li>Bo</li></ul>"),("Z","<ul></ul>")]],
          db=DESK, schema="Pass(passID, reader, room)",
          templates={"door.html":"""<ul>{% for row in rows %}<li>{{ row['reader'] }}</li>{% endfor %}</ul>"""}),
    route("F13", 4, 8, "L15 pp.13–21 · 24/25 A4", "INSERT · commit · rollback · error handling",
          "Issue a room pass",
          'The same form is now posted to /issue instead of /check. Both values are supplied and non-empty. Insert the pair and let SQLite allocate the ID. Commit and return "Issued." on success. On duplicate pairs roll back and return "Already issued." with status 409. For other database errors return "Unavailable." with status 503. Do not expose SQLite messages.',
          """from flask import Flask, request
import sqlite3
app = Flask(__name__)

@app.post('/issue')
def issue():
    db = None
    try:
        db = sqlite3.connect('desk.db')
        with db:
            db.execute('INSERT INTO Pass(reader,room) VALUES (?,?)',
                       (request.form['who'], request.form['where']))
        return 'Issued.'
    except sqlite3.IntegrityError:
        return 'Already issued.', 409
    except sqlite3.DatabaseError:
        return 'Unavailable.', 503
    finally:
        if db is not None:
            db.close()""",
          [case("/issue",status=405),
           case("/issue","Issued.",data={"who":"O'Neil","where":"W3"},bound=["O'Neil","W3"],insert=["O'Neil","W3"]),
           case("/issue","Already issued.",status=409,data={"who":"Ada","where":"E1"}),
           case("/issue","Issued.",data={"who":"Ada","where":"S4"},bound=["Ada","S4"],insert=["Ada","S4"]),
           case("/issue","Unavailable.",status=503,data={"who":"Kim","where":"S4"},unavailable=True)],
          db=DESK, schema=FORM.replace("/check","/issue")+"\nThe pair (reader, room) is unique."),
    short("F14", 2, 3, "L13 p.26 · L14 pp.23–24 · L15 pp.14–20", "Request body · query string · safe SQL",
          "Two conflicting values",
          "For the request shown, give request.args['room'] and request.form['room'] in order. Explain why POST alone does not prevent SQL injection and how to pass the submitted value safely to sqlite3.",
          "E1, W3. POST puts form data in the body, but it is still user input. Bind it as a parameter with a ? placeholder instead of building SQL text.",
          ("Two values in order", r"\bE1\b.*\bW3\b"), ("Transport and trust", "body", "input|user|untrusted|manipulat|change"),
          ("SQL binding", "bind|parameter|placeholder"),
          schema="POST /check?room=E1 HTTP/1.1\nContent-Type: application/x-www-form-urlencoded\n\nroom=W3"),
]
