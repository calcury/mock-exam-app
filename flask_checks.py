"""Runs in a temporary working directory, once per submitted Flask answer.

As in the original app, this runs Python. Only accept trusted submissions.
"""
import ast
import importlib.util
import json
from pathlib import Path
import re
import sqlite3
import sys
from contextlib import closing

from flask import Flask, render_template, template_rendered
from jinja2 import nodes

checks = []


def check(label, passed, detail=""):
    checks.append([label, bool(passed), detail if not passed else ""])


def template_checks(options):
    root = Path.cwd() / "templates"
    (root / "base.html").write_text(options["base"], encoding="utf-8")
    app = Flask(__name__, template_folder=str(root))
    tree = app.jinja_env.parse((root / "list.html").read_text(encoding="utf-8"))
    check("Extend the base template", tree.find(nodes.Extends))
    check("Generate the static link with url_for",
          any(isinstance(c.node, nodes.Name) and c.node.name=="url_for" for c in tree.find_all(nodes.Call)))
    with app.test_request_context():
        for names, expected in [([], "<p>Nobody</p>"),
                                (["Kim"], "<ul><li>Kim</li></ul>"),
                                (["Bo", "A & B"], "<ul><li>Bo</li><li>A &amp; B</li></ul>")]:
            html = render_template("list.html", names=names).strip()
            html = re.sub(r">\s+<", "><", html)
            html = re.sub(r"""\s*href\s*=\s*['"]/static/map\.pdf['"]""", ' href="/static/map.pdf"',html)
            html = re.sub(r">\s+([^<>]*?)\s*<",r">\1<",html)
            target = '<main><a href="/static/map.pdf">Map</a>'+expected+'</main>'
            check(f"Rendered list for {len(names)} visitors", html==target, html[:250])


connect = sqlite3.connect
connections = []
parameters = []
unavailable = False


class TestCursor(sqlite3.Cursor):
    def execute(self, sql, values=()):
        parameters.append(list(values.values()) if isinstance(values,dict) else list(values))
        return super().execute(sql,values)


class TestConnection(sqlite3.Connection):
    closed = False

    def cursor(self, factory=TestCursor):
        return super().cursor(factory)

    def execute(self, sql, parameters=()):
        return self.cursor().execute(sql,parameters)

    def close(self):
        self.closed = True
        super().close()


def tracked_connect(*args, **kwargs):
    if unavailable:
        raise sqlite3.OperationalError("Test database unavailable")
    kwargs["factory"] = TestConnection
    conn = connect(*args, **kwargs)
    connections.append(conn)
    return conn


def stored():
    with closing(connect("desk.db")) as db:
        return db.execute("SELECT reader,room FROM Pass ORDER BY passID").fetchall()


def route_checks(options):
    global unavailable
    for name, body in options.get("templates", {}).items():
        (Path("templates") / name).write_text(body,encoding="utf-8")
    if options.get("db"):
        with closing(connect("desk.db")) as db:
            db.executescript(options["db"])
        expected_rows = stored()
        sqlite3.connect = tracked_connect

    spec = importlib.util.spec_from_file_location("app", Path.cwd() / "app.py")
    submission = importlib.util.module_from_spec(spec)
    sys.modules["app"] = submission
    spec.loader.exec_module(submission)
    app = submission.app
    app.testing = True
    client = app.test_client()
    tree = ast.parse(Path("app.py").read_text(encoding="utf-8"))
    calls = [getattr(n.func,"id",getattr(n.func,"attr",None)) for n in ast.walk(tree) if isinstance(n,ast.Call)]
    for name in options.get("calls",()):
        check("Use "+name+"()", name in calls)

    renders = []

    def on_render(sender, template, context, **extra):
        renders.append((template.name, context))

    template_rendered.connect(on_render, app)
    for i, test in enumerate(options["cases"],1):
        renders.clear()
        parameters.clear()
        unavailable = test.get("unavailable",False)
        method = "GET" if test["data"] is None else "POST"
        label = f'{i}. {method} {test["path"]}'
        if test["data"] is not None:
            label += " "+str(test["data"])
        if unavailable:
            label += " (database unavailable)"
        try:
            response = client.open(test["path"], method=method, data=test["data"])
            status = response.status_code
            body = response.get_data(as_text=True).strip()
            matches = status==test["status"]
            if test.get("location"):
                matches = matches and response.location==test["location"]
            if test["expected"]:
                matches = matches and body==test["expected"]
            check(label,matches,f"Expected {test['status']} {test.get('location',test['expected'])}. Got {status} {response.location or body[:150]}")
            if test.get("template"):
                check("Render "+test["template"],renders and renders[-1][0]==test["template"])
            if test.get("rows"):
                rows = renders[-1][1].get("rows") if renders else None
                check("Pass sqlite3.Row records", rows is not None and all(isinstance(r,sqlite3.Row) for r in rows))
            if test.get("bound"):
                check("Bind submitted values as SQL parameters",
                      any(all(v in args for v in test["bound"]) for args in parameters))
            if options.get("db"):
                if "insert" in test:
                    expected_rows.append(tuple(test["insert"]))
                check("Committed pass records",stored()==expected_rows)
                check("Close all opened connections",all(db.closed for db in connections))
        except Exception as exc:
            check(label,False,f"{type(exc).__name__}: {str(exc)[:300]}")


if __name__ == "__main__":
    options = json.load(sys.stdin)
    if options["kind"]=="template":
        template_checks(options)
    else:
        route_checks(options)
    print(json.dumps(checks))
