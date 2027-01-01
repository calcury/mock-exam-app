"""
COMP1048 Mock Exam App — Automated Execution Graders
Covers:
  - HTML (structural, nesting, attribute, accessibility & semantic DOM checks via html.parser)
  - Flask and Jinja (subprocess, test client, bound queries and persisted SQLite rows)
  - SQL (in-memory sqlite3 with PRAGMA foreign_keys = ON for CREATE, SELECT, UPDATE/DELETE)
"""

from html.parser import HTMLParser
import json
import re
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter
from contextlib import closing
from decimal import Decimal
from pathlib import Path

from questions import QUESTIONS

BY_ID = {q["id"]: q for q in QUESTIONS}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _check(name, passed, detail=""):
    return {"name": name, "passed": bool(passed), "detail": str(detail)}


def _result(checks, extra=None):
    total = len(checks)
    passed = sum(1 for c in checks if c["passed"])
    payload = {
        "passed": passed == total and total > 0,
        "score": passed,
        "total": total,
        "checks": checks,
    }
    if extra:
        payload.update(extra)
    return payload


# ---------------------------------------------------------------------------
# HTML Parser & Tree Builder
# ---------------------------------------------------------------------------

VOID_ELEMENTS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class HTMLNode:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag.lower()
        self.attrs = {k.lower(): ("" if v is None else v) for k, v in (attrs or [])}
        self.parent = parent
        self.children = []
        self.text_parts = []
        self.content = []

    def all_text(self):
        parts = list(self.text_parts)
        for child in self.children:
            parts.append(child.all_text())
        return " ".join(" ".join(parts).split())

    def own_text(self):
        return " ".join(" ".join(self.text_parts).split())

    def find_all(self, tag=None):
        tag_l = tag.lower() if tag else None
        out = []
        for child in self.children:
            if tag_l is None or child.tag == tag_l:
                out.append(child)
            out.extend(child.find_all(tag_l))
        return out

    def find(self, tag):
        res = self.find_all(tag)
        return res[0] if res else None

    def has_ancestor(self, tag):
        tag_l = tag.lower()
        p = self.parent
        while p is not None:
            if p.tag == tag_l:
                return True
            p = p.parent
        return False

    def has_class(self, cls):
        return cls in self.attrs.get("class", "").split()


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = HTMLNode("document")
        self.stack = [self.root]
        self.doctype = None
        self.errors = []
        self.comments = []

    def handle_decl(self, decl):
        if decl.strip().lower().startswith("doctype"):
            self.doctype = decl.strip()

    def handle_comment(self, data):
        self.comments.append(data.strip())

    def handle_starttag(self, tag, attrs):
        tag_l = tag.lower()
        node = HTMLNode(tag_l, attrs, parent=self.stack[-1])
        self.stack[-1].children.append(node)
        self.stack[-1].content.append(node)
        if tag_l not in VOID_ELEMENTS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        tag_l = tag.lower()
        node = HTMLNode(tag_l, attrs, parent=self.stack[-1])
        self.stack[-1].children.append(node)
        self.stack[-1].content.append(node)

    def handle_endtag(self, tag):
        tag_l = tag.lower()
        if tag_l in VOID_ELEMENTS:
            return
        if len(self.stack) > 1 and self.stack[-1].tag == tag_l:
            self.stack.pop()
        else:
            # Find matching ancestor
            idx = None
            for i in range(len(self.stack) - 1, 0, -1):
                if self.stack[i].tag == tag_l:
                    idx = i
                    break
            if idx is None:
                self.errors.append(f"Unexpected closing tag </{tag_l}>.")
            else:
                unclosed = [n.tag for n in self.stack[idx + 1:]]
                self.errors.append(
                    f"Misnested or unclosed tag(s) before </{tag_l}>: {', '.join(f'<{t}>' for t in unclosed)}"
                )
                self.stack = self.stack[:idx]

    def handle_data(self, data):
        if data.strip():
            self.stack[-1].text_parts.append(data.strip())
            self.stack[-1].content.append(data.strip())

    def finalize(self):
        if len(self.stack) > 1:
            unclosed = [n.tag for n in self.stack[1:]]
            self.errors.append(
                f"Unclosed tag(s) at end of document: {', '.join(f'<{t}>' for t in unclosed)}"
            )


def _parse_html(code):
    builder = TreeBuilder()
    builder.feed(code)
    builder.close()
    builder.finalize()
    return builder


def _check_html_boilerplate(b, require_lang=True, require_charset=True, expected_title=None):
    checks = []
    checks.append(_check(
        "Has <!DOCTYPE html>",
        b.doctype is not None and b.doctype.lower() == "doctype html",
        f"Found: {b.doctype!r}" if b.doctype else "Missing <!DOCTYPE html>"
    ))
    html = b.root.find("html")
    checks.append(_check("Has <html> root element", html is not None))
    if require_lang:
        checks.append(_check(
            "<html> has lang attribute",
            html is not None and bool(html.attrs.get("lang", "").strip()),
            f'lang="{html.attrs.get("lang", "")}"' if html else "Missing <html>"
        ))
    head = b.root.find("head")
    body = b.root.find("body")
    checks.append(_check("Has <head> inside <html>", head is not None and head.has_ancestor("html")))
    checks.append(_check("Has <body> inside <html>", body is not None and body.has_ancestor("html")))
    if require_charset:
        metas = head.find_all("meta") if head else []
        has_utf8 = any(m.attrs.get("charset", "").lower() == "utf-8" for m in metas)
        checks.append(_check('<meta charset="utf-8"> in <head>', has_utf8))
    title = head.find("title") if head else None
    if expected_title is not None:
        actual = title.all_text() if title else ""
        checks.append(_check(
            f'<title> is "{expected_title}"',
            actual.strip().lower() == expected_title.strip().lower(),
            f'Got: "{actual}"'
        ))
    else:
        checks.append(_check("Non-empty <title> in <head>", title is not None and bool(title.all_text())))
    checks.append(_check(
        "Valid nesting (no unclosed/misnested tags)",
        len(b.errors) == 0,
        "; ".join(b.errors) if b.errors else "Clean nesting"
    ))
    return checks



def grade_answer(question, code):
    if not isinstance(code, str) or not code.strip():
        return _result([_check("Answer provided", False, "The editor is empty.")])
    try:
        kind = question["kind"]
        if kind == "short":
            answer = " ".join(code.split())
            return _result([
                _check(label, all(re.search(pattern, answer, re.I) for pattern in patterns))
                for label, *patterns in question["rubric"]
            ])
        if kind == "rows":
            def parse(text):
                def cell(s):
                    s = s.strip()
                    if re.fullmatch(r"-?\d+(?:\.\d+)?", s):
                        return Decimal(s)
                    return None if s.upper() == "NULL" else s
                return [[cell(s) for s in line.split("|")] for line in text.splitlines() if line.strip()]
            expected = parse(question["solution"])
            actual = parse(code)
            checks = [_check("Number of rows", len(expected) == len(actual), f"Received {len(actual)}")]
            for i, row in enumerate(expected):
                checks.append(_check(f"Row {i+1} including column order", i < len(actual) and actual[i] == row))
            return _result(checks)
        if kind == "html":
            return grade_html(question["id"], code)
        if kind in ("flask", "template"):
            return grade_flask(question["id"], code)
        return grade_sql(question, code)
    except (ValueError, RecursionError, AssertionError, OverflowError, sqlite3.Error) as exc:
        return _result([_check("Could not evaluate answer", False, exc)])


def _css_rules(head):
    rules = {}
    for style in head.find_all("style"):
        text = re.sub(r"/\*.*?\*/", "", style.own_text(), flags=re.S)
        for selector, block in re.findall(r"([^{}]+)\{([^{}]*)\}", text):
            attrs = rules.setdefault(selector.strip(), {})
            for declaration in block.split(";"):
                key, _, value = declaration.partition(":")
                value = " ".join(value.lower().split())
                if key.strip().lower() == "color" and value.replace(" ", "") in ("red", "#f00", "rgb(255,0,0)"):
                    value = "#ff0000"
                if key.strip():
                    attrs[key.strip().lower()] = value
    return rules


def _compare_body(actual, expected, path="body"):
    """Match the requested structure in document order, ignoring layout whitespace."""
    if isinstance(expected, str):
        if not isinstance(actual, str) or " ".join(actual.split()) != " ".join(expected.split()):
            return f"{path} should contain the text “{expected}” here."
        return ""
    if isinstance(actual, str) or actual.tag != expected.tag and {actual.tag, expected.tag} != {"b", "strong"}:
        return f"{path} should be a <{expected.tag}> element."
    for key, want in expected.attrs.items():
        got = actual.attrs.get(key, "")
        if key in ("method", "type"):
            got = got.lower() or {"method": "get", "type": "text"}[key]
        if key == "class" and actual.has_class(want):
            continue
        if key in ("src", "href"):
            got = got.removeprefix("./")
        if want != got:
            return f'Check {key} on <{actual.tag}> at {path}.'
    # Layout breaks between form controls do not change the form contract.
    content = actual.content
    if expected.tag == "form":
        content = [n for n in content if isinstance(n, str) or n.tag != "br"]
    for i, child in enumerate(expected.content):
        if i >= len(content):
            return f"Missing content in {path} at position {i+1}."
        diff = _compare_body(content[i], child, f"{path} / {i+1}")
        if diff:
            return diff
    if len(content) != len(expected.content):
        return f"Extra content in {path}. Check the nesting."
    return ""


def grade_html(question_id, code):
    q = BY_ID[question_id]
    target = _parse_html(q["solution"])
    submitted = _parse_html(code)
    checks = _check_html_boilerplate(submitted, expected_title=q["tab"])
    html = submitted.root.find("html")
    head = submitted.root.find("head")
    body = submitted.root.find("body")
    checks.append(_check("English document, head followed by body",
                         html and html.attrs.get("lang","").lower().split("-")[0] == "en"
                         and submitted.root.content == [html] and html.content == [head, body]))
    if head:
        for link in target.root.find_all("link"):
            checks.append(_check("External stylesheet in head",
                                 any(n.attrs.get("rel","").lower()=="stylesheet" and
                                     n.attrs.get("href","").removeprefix("./")==link.attrs["href"]
                                     for n in head.find_all("link"))))
        rules = _css_rules(head)
        for selector, properties in _css_rules(target.root.find("head")).items():
            checks.append(_check(f"Declarations for {selector}",
                                 properties.items() <= rules.get(selector, {}).items()))
    if body:
        diff = _compare_body(body, target.root.find("body"))
        checks.append(_check("Body structure, text and required attributes", not diff, diff))
    return _result(checks)


def grade_flask(question_id, code):
    q = BY_ID[question_id]
    with tempfile.TemporaryDirectory(prefix="dbi_flask_") as directory:
        root = Path(directory)
        (root / "templates").mkdir()
        (root / q["filename"]).write_text(code, encoding="utf-8")
        options = {k:q[k] for k in ("kind","cases","db","base","templates","calls") if k in q}
        try:
            proc = subprocess.run([sys.executable, str(Path(__file__).with_name("flask_checks.py").resolve())],
                                  input=json.dumps(options), text=True, capture_output=True,
                                  cwd=directory, timeout=8, errors="replace")
        except subprocess.TimeoutExpired:
            return _result([_check("Execution timeout", False, "Check for app.run() or an infinite loop.")])
        if proc.returncode:
            return _result([_check("Python execution", False, proc.stderr[-650:])])
        try:
            checks = json.loads(proc.stdout.strip().splitlines()[-1])
            return _result([_check(*row) for row in checks])
        except (IndexError, TypeError, ValueError):
            return _result([_check("No valid test output", False, proc.stderr[-500:])])


def _database(seed="", enable=True):
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("PRAGMA foreign_keys=" + ("ON" if enable else "OFF"))
    db.executescript(seed)
    return db


def _tables(db):
    return sorted(row[0].lower() for row in db.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"))


def _schema(db, name, exact=False):
    """Compare keys and affinities independently of constraint names and DDL layout."""
    def affinity(t):
        if exact:
            return re.sub(r"\s+", "", t.upper())
        t = t.upper()
        if "INT" in t:
            return "INTEGER"
        if any(s in t for s in ("CHAR","CLOB","TEXT")):
            return "TEXT"
        if "BLOB" in t or not t:
            return "BLOB"
        if any(s in t for s in ("REAL","FLOA","DOUB")):
            return "REAL"
        return "NUMERIC"

    cols = db.execute("SELECT * FROM pragma_table_info(?)", (name,)).fetchall()
    pk = tuple(c[1].lower() for c in sorted(cols, key=lambda c:c[5]) if c[5])
    fields = {}
    for _, col, t, required, default, key in cols:
        auto = bool(key and len(pk)==1 and t.upper()=="INTEGER")
        default = "" if default is None or default.upper()=="NULL" else default.strip("'\"()")
        fields[col.lower()] = (affinity(t), bool(required or auto), default, auto)
    unique = set()
    for _, idx, is_unique, origin, partial in db.execute("SELECT * FROM pragma_index_list(?)", (name,)):
        if is_unique and origin != "pk" and not partial:
            unique.add(tuple(sorted((r[2] or "").lower() for r in db.execute("SELECT * FROM pragma_index_info(?)", (idx,)))))
    groups = {}
    for key, seq, parent, col, ref, update, delete, _ in db.execute("SELECT * FROM pragma_foreign_key_list(?)", (name,)):
        if ref is None:
            keys = db.execute("SELECT name FROM pragma_table_info(?) WHERE pk=?",(parent,seq+1)).fetchone()
            ref = keys[0] if keys else ""
        groups.setdefault(key, []).append((parent.lower(), col.lower(), ref.lower(), update, delete))
    return {"columns, types, nullability and defaults":fields, "primary key":sorted(pk),
            "uniqueness":unique, "foreign keys and actions":sorted(sorted(g) for g in groups.values())}


def _snapshot(db, table):
    columns = sorted(row[1] for row in db.execute("SELECT * FROM pragma_table_info(?)",(table,)))
    names = ", ".join('"'+c.replace('"','""')+'"' for c in columns)
    return Counter(db.execute(f'SELECT {names} FROM "{table}"'))


def _name_probe_columns(ref, sql):
    """Test inserts use the printed order, even if the submitted DDL reorders fields."""
    def insert(match):
        table = match.group(1)
        cols = [r[1] for r in ref.execute("SELECT * FROM pragma_table_info(?)", (table,))]
        return f"INSERT INTO {table}({', '.join(cols)}) VALUES"
    return re.sub(r"INSERT INTO (\w+) VALUES", insert, sql, flags=re.I)


def _ddl(q, db, ref):
    checks = []
    if q.get("enable"):
        checks.append(_check("Foreign key enforcement enabled", db.execute("PRAGMA foreign_keys").fetchone()[0]))
    same = _tables(db)==_tables(ref)
    checks.append(_check("Required tables",same,", ".join(_tables(db))))
    if not same:
        return checks
    for table in _tables(ref):
        actual = _schema(db, table, q.get("exactTypes"))
        for label, desired in _schema(ref, table, q.get("exactTypes")).items():
            checks.append(_check(f"{table} · {label}", actual[label]==desired))
        checks.append(_check(f"{table} starts empty", not _snapshot(db,table)))
    if not all(c["passed"] for c in checks):
        return checks
    for step in q.get("probes",()):
        ref.executescript(step)
        db.executescript(_name_probe_columns(ref, step))
        checks.append(_check("Valid data and referential actions",
                             all(_snapshot(ref,t)==_snapshot(db,t) for t in _tables(ref)),step))
    for statement in q.get("reject",()):
        try:
            db.execute(_name_probe_columns(ref, statement))
        except sqlite3.IntegrityError:
            checks.append(_check("Invalid data rejected",True,statement))
        else:
            checks.append(_check("Invalid data rejected",False,statement))
    return checks


def _statements(code):
    start = 0
    for i, char in enumerate(code):
        if char==";" and sqlite3.complete_statement(code[start:i+1]):
            yield code[start:i+1]
            start = i+1
    if code[start:].strip():
        yield code[start:]


def _keywords(sql):
    # Omit comments and string literals before checking explicitly requested constructs.
    sql = re.sub(r"""'(?:''|[^'])*'|--[^\n]*|/\*.*?\*/""", " ", sql, flags=re.S)
    sql = re.sub(r'["\[\]\x60]', "", sql)
    return " ".join(sql.upper().split()).replace("LEFT OUTER JOIN","LEFT JOIN")


def _execute(db, code, q):
    statements = []
    before_rollback = None
    for statement in _statements(code):
        words = _keywords(statement).strip(" ;")
        if not words:
            continue
        if words.startswith("ROLLBACK") and q.get("transaction")=="ROLLBACK" and "wallet" in _tables(db):
            before_rollback = _snapshot(db,"wallet")
        db.execute(statement)
        statements.append(words)
    return statements, before_rollback


def _table(headers, rows):
    return dict(headers=headers, rows=[[str(v) if isinstance(v,bytes) else v for v in row] for row in rows[:20]])


def _changes(q, db, ref, code, checks, extra, label):
    statements, rehearsal = _execute(db,code,q)
    expected, target = _execute(ref,q["solution"],q)
    checks.append(_check(label+" · tables preserved as requested",_tables(db)==_tables(ref)))
    if db.in_transaction:
        checks.append(_check("Complete the transaction",False))
    def verbs(seq):
        return ["COMMIT" if s.split()[0]=="END" else s.split()[0] for s in seq]
    if q.get("transaction"):
        checks.append(_check(label+" · transaction boundaries and operations",verbs(statements)==verbs(expected)))
        if target is not None:
            checks.append(_check(label+" · state immediately before rollback", rehearsal==target))
    if q.get("singleInsert"):
        checks.append(_check("One insert, implicit key and default year",
                             len(statements)==1 and not re.search(r"\b(PID|YEAR)\b", statements[0])))
    if q["code"]=="D2":
        checks.append(_check("One UPDATE", verbs(statements)==["UPDATE"]))
    if q.get("cascade"):
        checks.append(_check("Rely on the player cascade", verbs(statements).count("DELETE")==3))
    for table in _tables(ref):
        if table not in _tables(db):
            continue
        same = _schema(ref,table)==_schema(db,table)
        if same:
            actual, wanted = _snapshot(db,table), _snapshot(ref,table)
            same = actual==wanted
            if not same and label=="Printed data" and not extra:
                headers = sorted(row[1] for row in ref.execute("SELECT * FROM pragma_table_info(?)",(table,)))
                extra.update(resultTable=_table(headers,list(actual.elements())), expectedTable=_table(headers,list(wanted.elements())))
        checks.append(_check(f"{label} · {table} definition and rows",same))


def _query(db, sql):
    cur = db.execute(sql)
    columns = [c[0] for c in cur.description or []]
    rows = [tuple(round(v,8) if isinstance(v,float) else v for v in row) for row in cur.fetchmany(1001)]
    return columns, rows


def _guard(db):
    def authorize(action, arg, val, database, trigger):
        if action in (sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH):
            return sqlite3.SQLITE_DENY
        if action==sqlite3.SQLITE_PRAGMA and val is not None:
            if arg.lower().startswith(("table_","index_","foreign_key_list")):
                return sqlite3.SQLITE_OK
            if arg.lower()!="foreign_keys" or val.upper() not in ("1","ON","TRUE"):
                return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK
    db.set_authorizer(authorize)
    steps = iter(range(2000))
    db.set_progress_handler(lambda: next(steps,None) is None,1000)


def grade_sql(q, code):
    checks, extra = [], {}
    try:
        words = _keywords(code)
        for term, n in Counter(q.get("require",())).items():
            checks.append(_check(f"Use {term}" + (f" × {n}" if n>1 else ""),
                                 len(re.findall(r"\b"+re.escape(term.upper())+r"\b",words))>=n))
        for i, delta in enumerate(["",q["variant"]] if q.get("variant") else [""]):
            seed = q.get("seedSql","")+"\n"+delta
            label = "Additional data" if i else "Printed data"
            with closing(_database(seed, not q.get("enable"))) as db, closing(_database(seed)) as ref:
                if q["category"]=="sql-select":
                    db.execute("PRAGMA query_only=ON")
                _guard(db)
                if q.get("change"):
                    _changes(q,db,ref,code,checks,extra,label)
                elif q["category"]=="sql-create":
                    db.executescript(code)
                    ref.executescript(q["solution"])
                    checks.extend(_ddl(q,db,ref))
                else:
                    columns, rows = _query(db,code)
                    headers, expected = _query(ref,q["solution"])
                    if not i:
                        extra.update(resultTable=_table(columns,rows), expectedTable=_table(headers,expected))
                    if not i and q["ordered"]:
                        checks.append(_check("Explicit ordering", bool(re.search(r"\bORDER BY\b", words))))
                    if q["aliases"]:
                        checks.append(_check("Column headings",columns==headers))
                    match = rows==expected if q["ordered"] else Counter(rows)==Counter(expected)
                    checks.append(_check(label+" · columns, rows and order",len(columns)==len(headers) and match,
                                         f"Received {len(rows)} rows, expected {len(expected)}."))
    except sqlite3.Error as exc:
        checks.append(_check("SQLite execution", False, str(exc)))
    return _result(checks,extra)
