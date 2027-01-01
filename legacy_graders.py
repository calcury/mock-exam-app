"""
COMP1048 Mock Exam App — Automated Execution Graders
Covers:
  - HTML (structural, nesting, attribute, accessibility & semantic DOM checks via html.parser)
  - Flask (isolated subprocess execution via Flask test_client + SQLite seeding + SQLi testing)
  - SQL (in-memory sqlite3 with PRAGMA foreign_keys = ON for CREATE, SELECT, UPDATE/DELETE)
"""

from html.parser import HTMLParser
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import textwrap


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
        if tag_l not in VOID_ELEMENTS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        tag_l = tag.lower()
        node = HTMLNode(tag_l, attrs, parent=self.stack[-1])
        self.stack[-1].children.append(node)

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


def grade_html(question_id, code):
    if not code or not code.strip():
        return _result([_check("Non-empty HTML submission", False, "Editor is empty.")])
    b = _parse_html(code)
    checks = []

    if question_id == "h1":
        checks += _check_html_boilerplate(b, expected_title="My Favourite Sports")
        h1 = b.root.find("h1")
        checks.append(_check(
            '<h1> contains "My Favourite Sports"',
            h1 is not None and "my favourite sports" in h1.all_text().lower(),
            f'Got: "{h1.all_text()}"' if h1 else "Missing <h1>"
        ))
        h2s = b.root.find_all("h2")
        checks.append(_check("At least 2 <h2> subheadings", len(h2s) >= 2, f"Found {len(h2s)}"))
        ps = b.root.find_all("p")
        checks.append(_check("Has at least 1 <p> paragraph", len(ps) >= 1, f"Found {len(ps)}"))
        brs = b.root.find_all("br")
        checks.append(_check("Uses <br> line break inside <p>", any(br.has_ancestor("p") for br in brs)))
        bs = b.root.find_all("b") + b.root.find_all("strong")
        checks.append(_check("Uses bold tag (<b> or <strong>)", len(bs) >= 1))
        uls = b.root.find_all("ul")
        ols = b.root.find_all("ol")
        checks.append(_check("Has unordered list <ul> with >= 2 <li>", any(len(u.find_all("li")) >= 2 for u in uls)))
        checks.append(_check("Has ordered list <ol> with >= 2 <li>", any(len(o.find_all("li")) >= 2 for o in ols)))
        links = b.root.find_all("a")
        checks.append(_check(
            "Has external <a href='http...'> link with text",
            any(a.attrs.get("href", "").startswith(("http://", "https://")) and bool(a.all_text()) for a in links)
        ))

    elif question_id == "h2":
        checks += _check_html_boilerplate(b, expected_title="Welcome to UNNC")
        head = b.root.find("head")
        links_css = head.find_all("link") if head else []
        checks.append(_check(
            'External CSS <link rel="stylesheet" href="styles.css"> in <head>',
            any(
                l.attrs.get("rel", "").lower() == "stylesheet"
                and l.attrs.get("href", "").strip() == "styles.css"
                for l in links_css
            )
        ))
        divs = b.root.find_all("div")
        gallery_div = next((d for d in divs if d.attrs.get("id") == "gallery"), None)
        checks.append(_check('Has <div id="gallery">', gallery_div is not None))
        spans = b.root.find_all("span")
        checks.append(_check(
            'Has <span class="highlight"> inside a <p>',
            any(s.has_class("highlight") and s.has_ancestor("p") for s in spans)
        ))
        imgs = b.root.find_all("img")
        target_img = next((i for i in imgs if i.attrs.get("src", "").strip() == "unnc-clock-tower.jpg"), None)
        checks.append(_check(
            'Has <img src="unnc-clock-tower.jpg">',
            target_img is not None,
            f"Found srcs: {[i.attrs.get('src') for i in imgs]}"
        ))
        checks.append(_check(
            "Image has descriptive alt attribute",
            target_img is not None and len(target_img.attrs.get("alt", "").strip()) >= 3,
            f'alt="{target_img.attrs.get("alt", "")}"' if target_img else "Missing target <img>"
        ))
        checks.append(_check(
            "Image has width and height attributes",
            target_img is not None
            and bool(target_img.attrs.get("width", "").strip())
            and bool(target_img.attrs.get("height", "").strip())
        ))
        clickable = False
        if target_img and target_img.parent and target_img.parent.tag == "a":
            href = target_img.parent.attrs.get("href", "").rstrip("/").lower()
            clickable = href == "https://www.nottingham.edu.cn"
        checks.append(_check(
            'Image is wrapped inside <a href="https://www.nottingham.edu.cn">',
            clickable
        ))
        all_a = b.root.find_all("a")
        ols = b.root.find_all("ol")
        checks.append(_check(
            "Has <ol> with at least 3 campus links (<li><a>)",
            any(sum(1 for li in o.find_all("li") if li.find("a") is not None) >= 3 for o in ols)
        ))
        checks.append(_check(
            "Has a mailto: contact link",
            any(a.attrs.get("href", "").lower().startswith("mailto:") for a in all_a)
        ))

    elif question_id == "h3":
        checks += _check_html_boilerplate(b, expected_title="DBI Class Schedule")
        table = b.root.find("table")
        checks.append(_check("Has <table> element", table is not None))
        checks.append(_check(
            '<table> has border="1" attribute',
            table is not None and table.attrs.get("border") == "1"
        ))
        cap = table.find("caption") if table else None
        checks.append(_check("Has non-empty <caption> inside <table>", cap is not None and bool(cap.all_text())))
        thead = table.find("thead") if table else None
        tbody = table.find("tbody") if table else None
        tfoot = table.find("tfoot") if table else None
        checks.append(_check("Has <thead> section", thead is not None))
        checks.append(_check("Has <tbody> section", tbody is not None))
        checks.append(_check("Has <tfoot> section", tfoot is not None))
        ths = thead.find_all("th") if thead else []
        checks.append(_check("<thead> has at least 3 <th> header cells", len(ths) >= 3, f"Found {len(ths)}"))
        tds = tbody.find_all("td") if tbody else []
        checks.append(_check(
            'Uses colspan="2" in <tbody>',
            any(td.attrs.get("colspan") == "2" for td in tds)
        ))
        checks.append(_check(
            'Uses rowspan="2" in <tbody>',
            any(td.attrs.get("rowspan") == "2" for td in tds)
        ))
        checks.append(_check(
            "<tfoot> has at least 1 <tr> with <td> cell(s)",
            tfoot is not None and len(tfoot.find_all("tr")) >= 1 and len(tfoot.find_all("td")) >= 1
        ))
        checks.append(_check(
            "Uses bold (<b> or <strong>) inside a merged cell",
            any(
                (td.attrs.get("colspan") == "2" or td.attrs.get("rowspan") == "2")
                and (td.find("b") is not None or td.find("strong") is not None)
                for td in tds
            )
        ))

    elif question_id == "h4":
        checks += _check_html_boilerplate(b, expected_title="Student Registration")
        forms = b.root.find_all("form")
        reg = next((f for f in forms if f.attrs.get("action") == "/register" and f.attrs.get("method", "").upper() == "POST"), None)
        checks.append(_check('Has <form action="/register" method="POST">', reg is not None))
        if reg:
            inputs = reg.find_all("input")
            labels = reg.find_all("label")
            label_fors = {l.attrs.get("for", "").strip() for l in labels if l.attrs.get("for", "").strip()}
            types = [i.attrs.get("type", "").lower() for i in inputs]
            for req_type in ("text", "password", "number", "submit"):
                checks.append(_check(f'Registration form has <input type="{req_type}">', req_type in types))
            non_submit = [i for i in inputs if i.attrs.get("type", "").lower() != "submit"]
            all_named = len(non_submit) >= 3 and all(bool(i.attrs.get("name", "").strip()) for i in non_submit)
            checks.append(_check("All non-submit inputs have non-empty name attributes", all_named))
            all_labeled = len(non_submit) >= 3 and all(
                bool(i.attrs.get("id", "").strip()) and i.attrs.get("id", "").strip() in label_fors
                for i in non_submit
            )
            checks.append(_check(
                "Every non-submit input has a matching <label for='id'>",
                all_labeled,
                f"label fors={sorted(label_fors)}, input ids={[i.attrs.get('id') for i in non_submit]}"
            ))
            checks.append(_check(
                "At least one input has placeholder attribute",
                any(bool(i.attrs.get("placeholder", "").strip()) for i in non_submit)
            ))
            checks.append(_check(
                "Submit button has non-empty value attribute",
                any(i.attrs.get("type", "").lower() == "submit" and bool(i.attrs.get("value", "").strip()) for i in inputs)
            ))
        else:
            checks.append(_check("Registration form inputs", False, "Fix <form action='/register' method='POST'> first."))
        search = next((f for f in forms if f.attrs.get("action") == "/search" and f.attrs.get("method", "").upper() == "GET"), None)
        checks.append(_check('Has <form action="/search" method="GET">', search is not None))
        checks.append(_check(
            'Search form has an input named "q"',
            search is not None and any(i.attrs.get("name") == "q" for i in search.find_all("input"))
        ))

    elif question_id == "h5":
        checks += _check_html_boilerplate(b, expected_title="COMP1048 Course Portal")
        for sem in ("header", "nav", "section", "article", "aside", "footer"):
            checks.append(_check(f"Uses semantic <{sem}> element", b.root.find(sem) is not None))
        nav = b.root.find("nav")
        checks.append(_check(
            "<nav> contains a nested list (<ul> inside <li>)",
            nav is not None and any(li.find("ul") is not None or li.find("ol") is not None for li in nav.find_all("li"))
        ))
        checks.append(_check(
            "Uses heading hierarchy <h1>, <h2>, <h3>",
            b.root.find("h1") is not None and b.root.find("h2") is not None and b.root.find("h3") is not None
        ))
        checks.append(_check(
            "Uses <div> with class attribute and <span> with id attribute",
            any(bool(d.attrs.get("class", "").strip()) for d in b.root.find_all("div"))
            and any(bool(s.attrs.get("id", "").strip()) for s in b.root.find_all("span"))
        ))
        media = b.root.find_all("audio") + b.root.find_all("video")
        checks.append(_check(
            "Includes HTML5 multimedia tag (<audio> or <video>) with controls",
            any("controls" in m.attrs for m in media)
        ))
        footer = b.root.find("footer")
        checks.append(_check(
            "<footer> contains copyright symbol (© via &copy;)",
            footer is not None and ("©" in footer.all_text() or "&copy;" in code.lower())
        ))
        checks.append(_check(
            "Includes an HTML comment <!-- ... -->",
            len(b.comments) >= 1
        ))

    elif question_id == "h6":
        checks += _check_html_boilerplate(b, expected_title="CSS Selectors and Box Model")
        for lvl in range(1, 7):
            checks.append(_check(f"Has <h{lvl}> heading", b.root.find(f"h{lvl}") is not None))
        head = b.root.find("head")
        style_el = head.find("style") if head else None
        css_text = style_el.all_text() if style_el else ""
        checks.append(_check("Has <style> block inside <head>", style_el is not None and bool(css_text)))
        checks.append(_check("CSS uses class selector (.) and ID selector (#)", bool(re.search(r"\.[a-zA-Z_-][\w-]*\s*\{", css_text)) and bool(re.search(r"#[a-zA-Z_-][\w-]*\s*\{", css_text))))
        checks.append(_check("CSS defines color, padding, border, and margin", all(p in css_text.lower() for p in ("color", "padding", "border", "margin"))))
        checks.append(_check("Has an element with multiple classes (class='a b')", any(len(n.attrs.get("class", "").split()) >= 2 for n in b.root.find_all())))
        checks.append(_check("Has inline <span> inside <p>", any(s.has_ancestor("p") for s in b.root.find_all("span"))))

    elif question_id == "h7":
        checks += _check_html_boilerplate(b, expected_title="Weekly Lab Timetable")
        table = b.root.find("table")
        checks.append(_check('Has <table border="1">', table is not None and table.attrs.get("border") == "1"))
        checks.append(_check("Has <caption>, <thead>, <tbody>, <tfoot>", table is not None and all(table.find(t) is not None for t in ("caption", "thead", "tbody", "tfoot"))))
        thead = table.find("thead") if table else None
        checks.append(_check("<thead> has at least 4 <th> cells", thead is not None and len(thead.find_all("th")) >= 4))
        ths = table.find_all("th") if table else []
        checks.append(_check("Uses scope='col' and scope='row' on <th>", any(th.attrs.get("scope") == "col" for th in ths) and any(th.attrs.get("scope") == "row" for th in ths)))
        tbody = table.find("tbody") if table else None
        tds = tbody.find_all("td") if tbody else []
        checks.append(_check("Uses colspan='3' in <tbody>", any(td.attrs.get("colspan") == "3" for td in tds)))
        checks.append(_check("Uses rowspan='2' in <tbody>", any(td.attrs.get("rowspan") == "2" for td in tds)))
        checks.append(_check("Has at least one <a> link inside a <td>", any(td.find("a") is not None for td in tds)))

    elif question_id == "h8":
        checks += _check_html_boilerplate(b, expected_title="Module Feedback")
        form = next((f for f in b.root.find_all("form") if f.attrs.get("action") == "/feedback" and f.attrs.get("method", "").upper() == "POST"), None)
        checks.append(_check('Has <form action="/feedback" method="POST">', form is not None))
        if form:
            checks.append(_check("Uses <fieldset> with <legend>", form.find("fieldset") is not None and form.find("legend") is not None))
            inputs = form.find_all("input")
            labels = {l.attrs.get("for", "").strip() for l in form.find_all("label") if l.attrs.get("for", "").strip()}
            for t in ("text", "email", "number", "submit"):
                checks.append(_check(f'Has <input type="{t}">', any(i.attrs.get("type", "").lower() == t for i in inputs)))
            radios = [i for i in inputs if i.attrs.get("type", "").lower() == "radio"]
            checks.append(_check("Has >= 2 radio inputs sharing a name", len(radios) >= 2 and len({r.attrs.get("name", "") for r in radios if r.attrs.get("name")}) == 1))
            cbs = [i for i in inputs if i.attrs.get("type", "").lower() == "checkbox"]
            checks.append(_check("Has >= 2 checkbox inputs sharing a name", len(cbs) >= 2 and len({c.attrs.get("name", "") for c in cbs if c.attrs.get("name")}) == 1))
            sel = form.find("select")
            checks.append(_check("Has <select> with >= 2 <option> items", sel is not None and len(sel.find_all("option")) >= 2))
            checks.append(_check("Has <textarea> element", form.find("textarea") is not None))
            non_submit = [i for i in inputs if i.attrs.get("type", "").lower() != "submit"]
            checks.append(_check("Every non-submit input has a matching <label for='id'>", len(non_submit) >= 7 and all(i.attrs.get("id", "").strip() in labels for i in non_submit)))

    elif question_id == "h9":
        checks += _check_html_boilerplate(b, expected_title="UNNC Campus Directory")
        all_a = b.root.find_all("a")
        checks.append(_check("Has in-page anchor <a href='#contact'>", any(a.attrs.get("href") == "#contact" for a in all_a)))
        checks.append(_check("Has element with id='contact'", any(n.attrs.get("id") == "contact" for n in b.root.find_all())))
        checks.append(_check("Has relative link (pages/about.html)", any(a.attrs.get("href", "").strip() == "pages/about.html" for a in all_a)))
        checks.append(_check("Has external https:// link", any(a.attrs.get("href", "").startswith("https://") for a in all_a)))
        checks.append(_check("Has mailto: link", any(a.attrs.get("href", "").lower().startswith("mailto:") for a in all_a)))
        fig = b.root.find("figure")
        img = fig.find("img") if fig else None
        checks.append(_check("Has <figure> containing <img src='campus.jpg'> and <figcaption>", fig is not None and img is not None and img.attrs.get("src") == "campus.jpg" and bool(img.attrs.get("alt", "").strip()) and fig.find("figcaption") is not None))
        has_3_level = False
        for n1 in b.root.find_all("ul") + b.root.find_all("ol"):
            for n2 in n1.find_all("ul") + n1.find_all("ol"):
                if n2.find_all("ul") or n2.find_all("ol"):
                    has_3_level = True
        checks.append(_check("Has 3-level nested list", has_3_level))
        checks.append(_check("Uses <hr> and <br>", b.root.find("hr") is not None and b.root.find("br") is not None))

    elif question_id == "h10":
        checks += _check_html_boilerplate(b, expected_title="DBI Exam Portal")
        head = b.root.find("head")
        style_el = head.find("style") if head else None
        css_text = style_el.all_text() if style_el else ""
        checks.append(_check("Has internal <style> with class (.) and ID (#) selectors", style_el is not None and bool(re.search(r"\.[a-zA-Z_-][\w-]*\s*\{", css_text)) and bool(re.search(r"#[a-zA-Z_-][\w-]*\s*\{", css_text))))
        for sem in ("header", "nav", "main", "section", "article", "aside", "footer"):
            checks.append(_check(f"Uses semantic <{sem}> element", b.root.find(sem) is not None))
        checks.append(_check("Uses headings <h1>, <h2>, and <h3>", all(b.root.find(h) is not None for h in ("h1", "h2", "h3"))))
        checks.append(_check("Has <img> with alt attribute", any(bool(i.attrs.get("alt", "").strip()) for i in b.root.find_all("img"))))
        table = b.root.find("table")
        tds = table.find_all("td") if table else []
        checks.append(_check("Has structured <table> with colspan and rowspan", table is not None and all(table.find(t) is not None for t in ("caption", "thead", "tbody", "tfoot")) and any("colspan" in td.attrs for td in tds) and any("rowspan" in td.attrs for td in tds)))
        form = next((f for f in b.root.find_all("form") if f.attrs.get("action") == "/submit" and f.attrs.get("method", "").upper() == "POST"), None)
        checks.append(_check('Has <form action="/submit" method="POST"> with label + submit', form is not None and form.find("label") is not None and any(i.attrs.get("type", "").lower() == "submit" for i in form.find_all("input"))))
        checks.append(_check("Has <video controls> element", any("controls" in v.attrs for v in b.root.find_all("video"))))
        footer = b.root.find("footer")
        checks.append(_check("<footer> has copyright symbol (&copy;)", footer is not None and ("©" in footer.all_text() or "&copy;" in code.lower())))
        checks.append(_check("Has at least one HTML comment", len(b.comments) >= 1))
    else:
        return _result([_check("Unknown HTML question", False, question_id)])

    return _result(checks)


# ---------------------------------------------------------------------------
# Flask Grader (isolated subprocess with Flask test_client)
# ---------------------------------------------------------------------------

FLASK_HARNESS_TEMPLATE = r"""
import importlib.util
import json
import os
import sqlite3
import sys
import traceback

workdir = sys.argv[1]
qid = sys.argv[2]
os.chdir(workdir)

def check(name, passed, detail=""):
    return {"name": name, "passed": bool(passed), "detail": str(detail)}

def _snip(text, limit=220):
    clean = " ".join((text or "").split())
    if not clean:
        return "(empty body)"
    return clean if len(clean) <= limit else clean[:limit] + "…"

def _resp_detail(resp, missing=None):
    parts = [f"Status {resp.status_code}"]
    loc = resp.headers.get("Location")
    if loc:
        parts.append(f"Location={loc!r}")
    if missing:
        parts.append(f"Missing: {', '.join(missing)}")
    parts.append(f"Body: {_snip(resp.get_data(as_text=True))}")
    return " | ".join(parts)

def load_app():
    spec = importlib.util.spec_from_file_location("student_app", os.path.join(workdir, "app.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    app = getattr(mod, "app", None)
    if app is None:
        raise RuntimeError("No Flask instance named `app` found in app.py")
    app.config["TESTING"] = True
    return app

def seed_students_db():
    db_path = os.path.join(workdir, "students.db")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("CREATE TABLE Enrolment (ID INTEGER PRIMARY KEY, studentID TEXT NOT NULL, moduleCode TEXT NOT NULL)")
    cur.executemany(
        "INSERT INTO Enrolment (ID, studentID, moduleCode) VALUES (?, ?, ?)",
        [
            (1, "2024001", "COMP1048"),
            (2, "2024001", "COMP1038"),
            (3, "2024002", "COMP1036"),
        ]
    )
    conn.commit()
    conn.close()

def seed_courses_db():
    db_path = os.path.join(workdir, "courses.db")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("CREATE TABLE Module (mCode TEXT PRIMARY KEY, title TEXT NOT NULL, credits INTEGER NOT NULL)")
    cur.executemany(
        "INSERT INTO Module (mCode, title, credits) VALUES (?, ?, ?)",
        [
            ("COMP1036", "Fundamentals", 20),
            ("COMP1048", "Databases", 10),
        ]
    )
    conn.commit()
    conn.close()

def write_templates():
    tdir = os.path.join(workdir, "templates")
    os.makedirs(tdir, exist_ok=True)
    with open(os.path.join(tdir, "modules.html"), "w", encoding="utf-8") as f:
        f.write('''<!DOCTYPE html>
<html><head><title>Modules</title></head>
<body>
{% with messages = get_flashed_messages() %}
  {% if messages %}
    <ul id="flashes">{% for msg in messages %}<li>{{ msg }}</li>{% endfor %}</ul>
  {% endif %}
{% endwith %}
<ul id="modules">{% for m in modules %}<li>{{ m["mCode"] }} - {{ m["title"] }} ({{ m["credits"] }})</li>{% endfor %}</ul>
</body></html>''')
    with open(os.path.join(tdir, "detail.html"), "w", encoding="utf-8") as f:
        f.write('''<!DOCTYPE html>
<html><head><title>{{ module["mCode"] }}</title></head>
<body>
<h1>{{ module["mCode"] }}: {{ module["title"] }}</h1>
<p>Credits: {{ module["credits"] }}</p>
</body></html>''')

def write_f8_templates():
    tdir = os.path.join(workdir, "templates")
    os.makedirs(tdir, exist_ok=True)
    with open(os.path.join(tdir, "base.html"), "w", encoding="utf-8") as f:
        f.write('''<!DOCTYPE html><html><head><title>{% block title %}{% endblock %}</title><link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}"></head><body>{% block content %}{% endblock %}</body></html>''')
    with open(os.path.join(tdir, "roster.html"), "w", encoding="utf-8") as f:
        f.write('''{% extends "base.html" %}{% block title %}Roster{% endblock %}{% block content %}<ul id="courses">{% for c in courses %}<li>{{ c }}</li>{% endfor %}</ul><ul id="students">{% for name, age in students.items() %}<li>{{ name }}: {{ age }}</li>{% endfor %}</ul>{% endblock %}''')
    with open(os.path.join(tdir, "greeting.html"), "w", encoding="utf-8") as f:
        f.write('''{% extends "base.html" %}{% block title %}Greeting{% endblock %}{% block content %}{% if name == "John" %}<p>Hello John!</p>{% elif name == "Jane" %}<p>Hello Jane!</p>{% else %}<p>Hello {{ name }}!</p>{% endif %}{% endblock %}''')

def seed_school_db():
    db_path = os.path.join(workdir, "school.db")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE Student (sID INTEGER PRIMARY KEY, firstName TEXT NOT NULL, lastName TEXT NOT NULL, year INTEGER NOT NULL)")
    conn.executemany(
        "INSERT INTO Student VALUES (?, ?, ?, ?)",
        [(1, "Alice", "Smith", 1), (2, "Bob", "Jones", 2), (3, "Carol", "Brown", 3), (4, "Alvin", "Lee", 2)]
    )
    conn.commit()
    conn.close()

def seed_inventory_db():
    db_path = os.path.join(workdir, "inventory.db")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE Item (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, qty INTEGER NOT NULL, price REAL NOT NULL)")
    conn.executemany("INSERT INTO Item (name, qty, price) VALUES (?, ?, ?)", [("Keyboard", 10, 49.5), ("Mouse", 25, 19.9)])
    conn.commit()
    conn.close()
    tdir = os.path.join(workdir, "templates")
    os.makedirs(tdir, exist_ok=True)
    with open(os.path.join(tdir, "items.html"), "w", encoding="utf-8") as f:
        f.write('''<!DOCTYPE html><html><head><title>Inventory</title></head><body>{% with msgs = get_flashed_messages() %}{% if msgs %}<ul id="flashes">{% for m in msgs %}<li>{{ m }}</li>{% endfor %}</ul>{% endif %}{% endwith %}<ul id="items">{% for it in items %}<li>{{ it["id"] }}|{{ it["name"] }}|{{ it["qty"] }}|{{ it["price"] }}</li>{% endfor %}</ul></body></html>''')

checks = []
try:
    if qid == "f4":
        seed_students_db()
    elif qid == "f5":
        seed_courses_db()
        write_templates()
    elif qid == "f8":
        write_f8_templates()
    elif qid == "f9":
        seed_school_db()
    elif qid == "f10":
        seed_inventory_db()

    _conn_stats = {"opened": 0, "closed": 0}
    _orig_connect = sqlite3.connect

    class _TrackedConnection(sqlite3.Connection):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._tracked_closed = False
            _conn_stats["opened"] += 1

        def close(self):
            if not self._tracked_closed:
                self._tracked_closed = True
                _conn_stats["closed"] += 1
            return super().close()

    def _tracked_connect(*args, **kwargs):
        kwargs.setdefault("factory", _TrackedConnection)
        return _orig_connect(*args, **kwargs)

    if qid in ("f4", "f5", "f9", "f10"):
        sqlite3.connect = _tracked_connect

    app = load_app()
    client = app.test_client()

    if qid == "f1":
        r = client.post("/add_new_team", data={"team_name": "Nottingham"})
        body = r.get_data(as_text=True).strip()
        checks.append(check("POST /add_new_team with 'Nottingham' returns 200", r.status_code == 200, f"Status {r.status_code}"))
        checks.append(check('Returns "Your team\'s name is: Nottingham"', body == "Your team's name is: Nottingham", f"Got: {body!r}"))

        r2 = client.post("/add_new_team", data={"team_name": ""})
        b2 = r2.get_data(as_text=True).strip()
        checks.append(check('Empty team_name returns "You must give a team name!"', b2 == "You must give a team name!", f"Got: {b2!r}"))

        r3 = client.post("/add_new_team", data={"team_name": "   "})
        b3 = r3.get_data(as_text=True).strip()
        checks.append(check('Whitespace-only team_name returns "You must give a team name!"', b3 == "You must give a team name!", f"Got: {b3!r}"))

        r4 = client.post("/add_new_team", data={})
        b4 = r4.get_data(as_text=True).strip()
        checks.append(check('Missing team_name key returns "You must give a team name!"', b4 == "You must give a team name!", f"Got: {b4!r}"))

        r5 = client.get("/add_new_team")
        checks.append(check("GET /add_new_team returns 405 Method Not Allowed", r5.status_code == 405, f"Status {r5.status_code}"))

    elif qid == "f2":
        cases = [
            ("Alice & 20", {"user_name": "Alice", "user_age": "20"}, 200, "Hello Alice"),
            ("Alice & 18 (boundary)", {"user_name": "Alice", "user_age": "18"}, 200, "Hello Alice"),
            ("Alice & 17", {"user_name": "Alice", "user_age": "17"}, 200, "You must be over 18!"),
            ("Empty name & 21", {"user_name": "", "user_age": "21"}, 200, "Hello there!"),
            ("Both empty", {"user_name": "", "user_age": ""}, 200, "How old are you?"),
            ("Non-numeric age", {"user_name": "Bob", "user_age": "abc"}, 400, "Invalid age!"),
        ]
        for label, data, exp_status, exp_text in cases:
            r = client.post("/process_form", data=data)
            body = r.get_data(as_text=True).strip()
            ok = (r.status_code == exp_status) and (body == exp_text)
            checks.append(check(label, ok, f"Expected ({exp_status}, {exp_text!r}), got ({r.status_code}, {body!r})"))
        rg = client.get("/process_form")
        checks.append(check("GET /process_form returns 405", rg.status_code == 405, f"Status {rg.status_code}"))

    elif qid == "f3":
        checks.append(check("GET / returns 'Home Page'", client.get("/").get_data(as_text=True).strip() == "Home Page"))
        checks.append(check("GET /greet/John returns 'Hello John!'", client.get("/greet/John").get_data(as_text=True).strip() == "Hello John!"))
        checks.append(check("GET /greet/Alice returns 'Hello Stranger!'", client.get("/greet/Alice").get_data(as_text=True).strip() == "Hello Stranger!"))
        checks.append(check("GET /square/7 returns '49'", client.get("/square/7").get_data(as_text=True).strip() == "49"))
        checks.append(check("GET /square/abc returns 404 (int converter)", client.get("/square/abc").status_code == 404))
        rs = client.get("/search?q=flask")
        checks.append(check("GET /search?q=flask returns 'Results for: flask'", rs.status_code == 200 and rs.get_data(as_text=True).strip() == "Results for: flask", f"Got ({rs.status_code}, {rs.get_data(as_text=True)!r})"))
        rs_empty = client.get("/search")
        checks.append(check("GET /search without q returns 400", rs_empty.status_code == 400, f"Status {rs_empty.status_code}"))
        rr = client.get("/go-home", follow_redirects=False)
        checks.append(check("GET /go-home redirects (302) to '/'", rr.status_code in (301, 302) and rr.headers.get("Location", "").endswith("/"), f"Status {rr.status_code}, Location={rr.headers.get('Location')!r}"))
        checks.append(check("GET /item/5 returns 'Item 5'", client.get("/item/5").get_data(as_text=True).strip() == "Item 5"))
        checks.append(check("GET /item/0 aborts with 404", client.get("/item/0").status_code == 404))

    elif qid == "f4":
        r1 = client.post("/enrolled", data={"sid": "2024001", "mcode": "COMP1048"})
        checks.append(check("Enrolled student returns 'Student is enrolled.'", r1.get_data(as_text=True).strip() == "Student is enrolled.", f"Got: {r1.get_data(as_text=True)!r}"))

        r2 = client.post("/enrolled", data={"sid": "2024002", "mcode": "COMP1048"})
        checks.append(check("Not enrolled student returns 'Student not enrolled.'", r2.get_data(as_text=True).strip() == "Student not enrolled.", f"Got: {r2.get_data(as_text=True)!r}"))

        r3 = client.post("/enrolled", data={"sid": "", "mcode": "COMP1048"})
        checks.append(check("Missing sid returns required message", r3.get_data(as_text=True).strip() == "Student ID and Module code must be provided.", f"Got: {r3.get_data(as_text=True)!r}"))

        r4 = client.post("/enrolled", data={"sid": "2024001", "mcode": ""})
        checks.append(check("Missing mcode returns required message", r4.get_data(as_text=True).strip() == "Student ID and Module code must be provided.", f"Got: {r4.get_data(as_text=True)!r}"))

        r_sqli = client.post("/enrolled", data={"sid": "' OR '1'='1", "mcode": "' OR '1'='1"})
        checks.append(check("SQL injection payload is safely rejected ('Student not enrolled.')", r_sqli.get_data(as_text=True).strip() == "Student not enrolled.", f"Got: {r_sqli.get_data(as_text=True)!r}"))

        r_get = client.get("/enrolled")
        checks.append(check("GET /enrolled returns 405", r_get.status_code == 405, f"Status {r_get.status_code}"))

    elif qid == "f5":
        r_idx = client.get("/")
        html = r_idx.get_data(as_text=True)
        missing_idx = [s for s in ("COMP1036", "COMP1048") if s not in html]
        ok_idx = r_idx.status_code == 200 and not missing_idx
        checks.append(check(
            "GET / renders modules.html (200) with COMP1036 and COMP1048",
            ok_idx,
            f"Status {r_idx.status_code}" if ok_idx else _resp_detail(r_idx, missing_idx)
        ))

        r_add = client.post("/add", data={"mcode": "COMP2001", "title": "Algorithms", "credits": "20"}, follow_redirects=False)
        ok_add = r_add.status_code in (301, 302) and r_add.headers.get("Location", "").endswith("/")
        checks.append(check(
            "POST /add redirects to '/'",
            ok_add,
            f"Status {r_add.status_code} → {r_add.headers.get('Location', '')!r}" if ok_add else _resp_detail(r_add)
        ))

        r_after = client.get("/")
        h_after = r_after.get_data(as_text=True)
        missing_after = [s for s in ("COMP2001", "Algorithms") if s not in h_after]
        ok_after = not missing_after
        checks.append(check(
            "New module COMP2001 appears on '/' after POST /add",
            ok_after,
            "" if ok_after else _resp_detail(r_after, missing_after)
        ))
        ok_flash = 'id="flashes"' in h_after
        checks.append(check(
            "Flashed message rendered on '/' after redirect",
            ok_flash,
            "" if ok_flash else _resp_detail(r_after, ['<ul id="flashes"> (did you call flash() and set app.secret_key?)'])
        ))

        r_dup = client.post("/add", data={"mcode": "COMP1048", "title": "Duplicate", "credits": "10"}, follow_redirects=True)
        ok_dup = r_dup.status_code == 200 and 'id="flashes"' in r_dup.get_data(as_text=True)
        checks.append(check(
            "Duplicate mCode handled gracefully (no 500 error) with flash",
            ok_dup,
            f"Status {r_dup.status_code}" if ok_dup else _resp_detail(r_dup, ['<ul id="flashes"> (catch sqlite3.IntegrityError and flash)'])
        ))

        r_bad = client.post("/add", data={"mcode": "COMP9999", "title": "Bad", "credits": "-5"}, follow_redirects=True)
        ok_bad = r_bad.status_code == 200 and "COMP9999" not in r_bad.get_data(as_text=True)
        checks.append(check(
            "Invalid negative credits rejected & not inserted",
            ok_bad,
            "" if ok_bad else _resp_detail(r_bad, ["Should reject credits <= 0 without inserting COMP9999"])
        ))

        r_det = client.get("/module/COMP1048")
        h_det = r_det.get_data(as_text=True)
        missing_det = [s for s in ("Databases",) if s not in h_det]
        ok_det = r_det.status_code == 200 and not missing_det
        checks.append(check(
            "GET /module/COMP1048 renders detail.html",
            ok_det,
            f"Status {r_det.status_code}" if ok_det else _resp_detail(r_det, missing_det)
        ))

        r_404 = client.get("/module/NO_SUCH")
        ok_404 = r_404.status_code == 404
        checks.append(check(
            "GET /module/NO_SUCH returns 404",
            ok_404,
            f"Status {r_404.status_code}" if ok_404 else _resp_detail(r_404)
        ))

    elif qid == "f6":
        rg = client.get("/login")
        gt = rg.get_data(as_text=True).lower()
        ok_g = rg.status_code == 200 and "<form" in gt and "username" in gt and "password" in gt
        checks.append(check("GET /login returns 200 with HTML form", ok_g, "" if ok_g else _resp_detail(rg, ["<form", "username", "password"])))
        rok = client.post("/login", data={"username": "admin", "password": "dbi2027"})
        ok_ok = rok.status_code == 200 and rok.get_data(as_text=True).strip() == "Welcome admin!"
        checks.append(check("Valid POST /login returns 200 'Welcome admin!'", ok_ok, "" if ok_ok else _resp_detail(rok)))
        rbad = client.post("/login", data={"username": "admin", "password": "wrong"})
        ok_bad = rbad.status_code == 401 and rbad.get_data(as_text=True).strip() == "Invalid credentials"
        checks.append(check("Invalid POST /login returns 401 'Invalid credentials'", ok_bad, "" if ok_bad else _resp_detail(rbad)))

    elif qid == "f7":
        r1 = client.post("/topics", data={"topic": ["SQL", "HTML", "Flask"]})
        checks.append(check("POST /topics sorts and joins values", r1.status_code == 200 and r1.get_data(as_text=True).strip() == "Flask, HTML, SQL", _resp_detail(r1)))
        r2 = client.post("/topics", data={})
        ok_r2 = r2.get_data(as_text=True).strip() == "No topics selected."
        checks.append(check("POST /topics with no values returns 'No topics selected.'", ok_r2, "" if ok_r2 else _resp_detail(r2)))
        rb1 = client.get("/bmi/70.0/1.75")
        checks.append(check("GET /bmi/70.0/1.75 returns '22.86'", rb1.status_code == 200 and rb1.get_data(as_text=True).strip() == "22.86", _resp_detail(rb1)))
        rb2 = client.get("/bmi/70.0/0.0")
        checks.append(check("GET /bmi/70.0/0.0 returns 400", rb2.status_code == 400, f"Status {rb2.status_code}"))

    elif qid == "f8":
        rr = client.get("/roster")
        rh = rr.get_data(as_text=True)
        miss_r = [s for s in ("COMP1048", "COMP1038", "Alice: 20", "Bob: 19") if s not in rh]
        ok_r = rr.status_code == 200 and not miss_r
        checks.append(check("GET /roster renders inherited template with courses & students", ok_r, "" if ok_r else _resp_detail(rr, miss_r)))
        rj = client.get("/student/John")
        ok_j = rj.status_code == 200 and "Hello John!" in rj.get_data(as_text=True)
        checks.append(check("GET /student/John renders 'Hello John!'", ok_j, "" if ok_j else _resp_detail(rj, ["Hello John!"])))
        rn = client.get("/student/Bob")
        ok_n = rn.status_code == 200 and "Hello Bob!" in rn.get_data(as_text=True)
        checks.append(check("GET /student/Bob renders 'Hello Bob!'", ok_n, "" if ok_n else _resp_detail(rn, ["Hello Bob!"])))

    elif qid == "f9":
        r_all = client.get("/students")
        data_all = r_all.get_json()
        ok_all = r_all.status_code == 200 and isinstance(data_all, list) and len(data_all) == 4
        checks.append(check("GET /students returns all 4 rows as JSON", ok_all, "" if ok_all else _resp_detail(r_all)))
        r_q = client.get("/students?q=al")
        data_q = r_q.get_json()
        ok_q = r_q.status_code == 200 and isinstance(data_q, list) and len(data_q) == 2 and [d["firstName"] for d in data_q] == ["Alice", "Alvin"]
        checks.append(check("GET /students?q=al matches Alice & Alvin (case-insensitive)", ok_q, f"Got: {data_q}" if not ok_q else ""))
        r_yr = client.get("/students?min_year=2")
        data_yr = r_yr.get_json()
        ok_yr = r_yr.status_code == 200 and isinstance(data_yr, list) and len(data_yr) == 3
        checks.append(check("GET /students?min_year=2 returns 3 rows", ok_yr, "" if ok_yr else _resp_detail(r_yr)))
        r_bad = client.get("/students?min_year=abc")
        checks.append(check("Invalid min_year returns 400", r_bad.status_code == 400, f"Status {r_bad.status_code}"))
        r_sqli = client.get("/students?q=' OR '1'='1")
        ok_sqli = r_sqli.status_code == 200 and r_sqli.get_json() == []
        checks.append(check("SQL injection payload returns empty list safely", ok_sqli, "" if ok_sqli else _resp_detail(r_sqli)))

    elif qid == "f10":
        r0 = client.get("/")
        h0 = r0.get_data(as_text=True)
        miss0 = [s for s in ("Keyboard", "Mouse") if s not in h0]
        checks.append(check("GET / renders initial items Keyboard & Mouse", r0.status_code == 200 and not miss0, "" if (r0.status_code == 200 and not miss0) else _resp_detail(r0, miss0)))
        ra = client.post("/add", data={"name": "Monitor", "qty": "5", "price": "199.99"}, follow_redirects=True)
        ah = ra.get_data(as_text=True)
        missa = [s for s in ("Monitor", 'id="flashes"') if s not in ah]
        checks.append(check("POST /add inserts Monitor and flashes", ra.status_code == 200 and not missa, "" if (ra.status_code == 200 and not missa) else _resp_detail(ra, missa)))
        rbad = client.post("/add", data={"name": "Bad", "qty": "-1", "price": "10"}, follow_redirects=True)
        ok_bad = "Bad" not in rbad.get_data(as_text=True)
        checks.append(check("POST /add rejects negative qty", ok_bad, "" if ok_bad else _resp_detail(rbad, ["Should reject qty < 0"])))
        ru = client.post("/update/1", data={"qty": "99", "price": "55.0"}, follow_redirects=True)
        ok_u = ru.status_code == 200 and "1|Keyboard|99|55.0" in ru.get_data(as_text=True)
        checks.append(check("POST /update/1 updates Keyboard qty to 99", ok_u, "" if ok_u else _resp_detail(ru, ["1|Keyboard|99|55.0"])))
        ru404 = client.post("/update/999", data={"qty": "1", "price": "1.0"})
        checks.append(check("POST /update/999 returns 404", ru404.status_code == 404, f"Status {ru404.status_code}"))
        rd = client.post("/delete/2", follow_redirects=True)
        ok_d = rd.status_code == 200 and "Mouse" not in rd.get_data(as_text=True)
        checks.append(check("POST /delete/2 deletes Mouse", ok_d, "" if ok_d else _resp_detail(rd, ["Mouse should be deleted"])))
        rd404 = client.post("/delete/999")
        checks.append(check("POST /delete/999 returns 404", rd404.status_code == 404, f"Status {rd404.status_code}"))

    if qid in ("f4", "f5", "f9", "f10"):
        opened = _conn_stats["opened"]
        closed = _conn_stats["closed"]
        ok_close = opened > 0 and closed == opened
        checks.append(check(
            "Every sqlite3 connection is properly closed with conn.close()",
            ok_close,
            f"Opened {opened} connection(s), closed {closed}." if ok_close else
            f"Opened {opened} connection(s), closed {closed}. Always call conn.close() (ideally in a finally: block)."
        ))

except Exception as e:
    tb_lines = [ln.strip() for ln in traceback.format_exc().strip().splitlines() if ln.strip()]
    short_tb = " | ".join(tb_lines[-3:])
    checks.append(check("Runtime / execution check", False, short_tb))

print(json.dumps(checks))
"""


def grade_flask(question_id, code):
    if not code or not code.strip():
        return _result([_check("Non-empty Flask code", False, "Editor is empty.")])
    with tempfile.TemporaryDirectory(prefix="comp1048_flask_") as tmpdir:
        app_path = os.path.join(tmpdir, "app.py")
        harness_path = os.path.join(tmpdir, "_harness.py")
        with open(app_path, "w", encoding="utf-8") as f:
            f.write(code)
        with open(harness_path, "w", encoding="utf-8") as f:
            f.write(FLASK_HARNESS_TEMPLATE)

        try:
            proc = subprocess.run(
                [sys.executable, harness_path, tmpdir, question_id],
                capture_output=True,
                text=True,
                timeout=8,
                cwd=tmpdir,
            )
        except subprocess.TimeoutExpired:
            return _result([_check("Execution timeout", False, "Code took longer than 8 seconds (check for infinite loops or blocking app.run()).")])

        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout or "Unknown error").strip()
            return _result([_check("Python execution failed", False, err[-500:])])

        lines = [ln for ln in proc.stdout.strip().splitlines() if ln.strip()]
        if not lines:
            return _result([_check("No test output returned", False, proc.stderr[-400:])])
        try:
            checks = json.loads(lines[-1])
        except json.JSONDecodeError:
            return _result([_check("Invalid grader output", False, proc.stdout[-400:])])

        return _result(checks)


# ---------------------------------------------------------------------------
# SQL Grader (in-memory SQLite with PRAGMA foreign_keys = ON)
# ---------------------------------------------------------------------------

def _sql_expect_fails(conn, sql, params=()):
    try:
        conn.execute(sql, params)
        return False
    except sqlite3.IntegrityError:
        return True
    except sqlite3.Error:
        return False


def _table_exists(conn, name):
    row = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND LOWER(name)=LOWER(?)",
        (name,)
    ).fetchone()
    return row is not None


def _col_info(conn, table):
    rows = conn.execute(f'PRAGMA table_info("{table}")').fetchall()
    return {r[1].lower(): {"name": r[1], "type": r[2], "notnull": r[3], "dflt": r[4], "pk": r[5]} for r in rows}


def _fk_list(conn, table):
    rows = conn.execute(f'PRAGMA foreign_key_list("{table}")').fetchall()
    return [
        {
            "table": r[2].lower(),
            "from": r[3].lower(),
            "to": r[4].lower() if r[4] else "",
            "on_update": r[5].upper(),
            "on_delete": r[6].upper(),
        }
        for r in rows
    ]


def _normalize_row(row):
    out = []
    for v in row:
        if isinstance(v, float):
            out.append(round(v, 2))
        else:
            out.append(v)
    return tuple(out)


def _format_table(headers, rows, limit=12):
    return {
        "headers": list(headers),
        "rows": [list(r) for r in rows[:limit]],
        "truncated": len(rows) > limit,
    }


def grade_sql(question, code):
    qid = question["id"]
    qtype = question["category"]
    if not code or not code.strip():
        return _result([_check("Non-empty SQL submission", False, "Editor is empty.")])

    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    checks = []
    extra = {}

    try:
        # ---- CREATE (DDL) ----
        if qtype == "sql-create":
            try:
                conn.executescript(code)
                conn.execute("PRAGMA foreign_keys = ON;")
                checks.append(_check("SQL DDL executes cleanly without syntax errors", True))
            except sqlite3.Error as e:
                return _result([_check("SQL DDL executes cleanly", False, str(e))])

            if qid == "c1":
                checks.append(_check("Table Student exists", _table_exists(conn, "Student")))
                if _table_exists(conn, "Student"):
                    cols = _col_info(conn, "Student")
                    checks.append(_check("Columns sID, sName, sEmail, sAddress, sYear exist", all(c in cols for c in ("sid", "sname", "semail", "saddress", "syear"))))
                    checks.append(_check("sID is PRIMARY KEY", cols.get("sid", {}).get("pk", 0) >= 1))
                    checks.append(_check("sName is NOT NULL", cols.get("sname", {}).get("notnull", 0) == 1))
                    checks.append(_check("sYear defaults to 1", str(cols.get("syear", {}).get("dflt", "")).strip() == "1", f"Default: {cols.get('syear', {}).get('dflt')}"))
                    conn.execute("INSERT INTO Student (sID, sName, sEmail) VALUES (1, 'Alice', 'a@unnc.edu.cn')")
                    row = conn.execute("SELECT sAddress, sYear FROM Student WHERE sID = 1").fetchone()
                    checks.append(_check("Default sYear=1 & nullable sAddress work on INSERT", row == (None, 1), f"Got {row}"))
                    checks.append(_check("Duplicate sID rejected", _sql_expect_fails(conn, "INSERT INTO Student (sID, sName, sEmail) VALUES (1, 'Bob', 'b@unnc.edu.cn')")))
                    checks.append(_check("Duplicate sEmail rejected (UNIQUE)", _sql_expect_fails(conn, "INSERT INTO Student (sID, sName, sEmail) VALUES (2, 'Bob', 'a@unnc.edu.cn')")))
                    checks.append(_check("NULL sName rejected (NOT NULL)", _sql_expect_fails(conn, "INSERT INTO Student (sID, sName, sEmail) VALUES (3, NULL, 'c@unnc.edu.cn')")))

            elif qid == "c2":
                checks.append(_check("Tables Department and Employee exist", _table_exists(conn, "Department") and _table_exists(conn, "Employee")))
                if _table_exists(conn, "Department") and _table_exists(conn, "Employee"):
                    fks = _fk_list(conn, "Employee")
                    has_fk = any(f["table"] == "department" and f["from"] == "did" and f["to"] == "did" for f in fks)
                    checks.append(_check("Employee.dID references Department.dID", has_fk, f"FKs: {fks}"))
                    checks.append(_check("FK uses ON DELETE SET NULL", any(f["table"] == "department" and f["on_delete"] == "SET NULL" for f in fks)))
                    conn.execute("INSERT INTO Department VALUES (1, 'CS')")
                    conn.execute("INSERT INTO Employee VALUES (10, 'Jane', 50000, 1)")
                    checks.append(_check("Invalid Department FK rejected", _sql_expect_fails(conn, "INSERT INTO Employee VALUES (11, 'Bad', 40000, 999)")))
                    checks.append(_check("Non-positive salary rejected (CHECK salary > 0)", _sql_expect_fails(conn, "INSERT INTO Employee VALUES (12, 'Zero', 0, 1)")))
                    conn.execute("DELETE FROM Department WHERE dID = 1")
                    did_after = conn.execute("SELECT dID FROM Employee WHERE eID = 10").fetchone()[0]
                    checks.append(_check("Deleting Department sets Employee.dID to NULL", did_after is None, f"Got {did_after}"))

            elif qid == "c3":
                checks.append(_check("Tables Student, Module, Enrolment exist", all(_table_exists(conn, t) for t in ("Student", "Module", "Enrolment"))))
                if all(_table_exists(conn, t) for t in ("Student", "Module", "Enrolment")):
                    ecols = _col_info(conn, "Enrolment")
                    pk_count = sum(1 for c in ecols.values() if c["pk"] >= 1)
                    checks.append(_check("Enrolment has composite PRIMARY KEY (sID, mCode)", pk_count == 2 and ecols.get("sid", {}).get("pk", 0) >= 1 and ecols.get("mcode", {}).get("pk", 0) >= 1))
                    fks = _fk_list(conn, "Enrolment")
                    checks.append(_check("Enrolment references Student(sID) & Module(mCode)", any(f["table"] == "student" for f in fks) and any(f["table"] == "module" for f in fks)))
                    checks.append(_check("ON DELETE CASCADE enabled on Enrolment FKs", all(f["on_delete"] == "CASCADE" for f in fks) and len(fks) >= 2))
                    conn.execute("INSERT INTO Student VALUES (1, 'Alice')")
                    conn.execute("INSERT INTO Module (mCode, title) VALUES ('COMP1048', 'Databases')")
                    cred = conn.execute("SELECT credits FROM Module WHERE mCode='COMP1048'").fetchone()[0]
                    checks.append(_check("Module.credits defaults to 10", cred == 10, f"Got {cred}"))
                    conn.execute("INSERT INTO Enrolment VALUES (1, 'COMP1048', 75)")
                    checks.append(_check("Duplicate (sID, mCode) rejected", _sql_expect_fails(conn, "INSERT INTO Enrolment VALUES (1, 'COMP1048', 80)")))
                    checks.append(_check("Grade > 100 rejected (CHECK 0..100)", _sql_expect_fails(conn, "INSERT INTO Enrolment VALUES (1, 'COMP1048', 120)")))
                    conn.execute("DELETE FROM Student WHERE sID = 1")
                    cnt = conn.execute("SELECT COUNT(*) FROM Enrolment").fetchone()[0]
                    checks.append(_check("Deleting Student cascades to delete Enrolment rows", cnt == 0, f"Remaining rows: {cnt}"))

            elif qid == "c4":
                needed = ("Participant", "Paper", "Authorship", "Review")
                checks.append(_check("Tables Participant, Paper, Authorship, Review exist", all(_table_exists(conn, t) for t in needed)))
                if all(_table_exists(conn, t) for t in needed):
                    afks = _fk_list(conn, "Authorship")
                    rfks = _fk_list(conn, "Review")
                    checks.append(_check("Authorship has FKs to Paper and Participant", any(f["table"] == "paper" for f in afks) and any(f["table"] == "participant" for f in afks)))
                    checks.append(_check("Review has FKs to Paper and Participant", any(f["table"] == "paper" for f in rfks) and any(f["table"] == "participant" for f in rfks)))
                    acols = _col_info(conn, "Authorship")
                    rcols = _col_info(conn, "Review")
                    checks.append(_check("Authorship has composite PRIMARY KEY", sum(1 for c in acols.values() if c["pk"] >= 1) == 2))
                    checks.append(_check("Review has composite PRIMARY KEY", sum(1 for c in rcols.values() if c["pk"] >= 1) == 2))
                    conn.execute("INSERT INTO Participant VALUES (1, 'Dr A', 'a@cs.org')")
                    conn.execute("INSERT INTO Participant VALUES (2, 'Dr B', 'b@cs.org')")
                    checks.append(_check("Duplicate Participant email rejected (UNIQUE)", _sql_expect_fails(conn, "INSERT INTO Participant VALUES (3, 'Dr C', 'a@cs.org')")))
                    conn.execute("INSERT INTO Paper VALUES (100, 'DB Design')")
                    conn.execute("INSERT INTO Authorship VALUES (100, 1)")
                    conn.execute("INSERT INTO Review VALUES (100, 2, 'positive')")
                    checks.append(_check("Invalid review decision rejected (CHECK)", _sql_expect_fails(conn, "INSERT INTO Review VALUES (100, 1, 'maybe')")))
                    checks.append(_check("Invalid Paper FK in Review rejected", _sql_expect_fails(conn, "INSERT INTO Review VALUES (999, 2, 'positive')")))

            elif qid == "c5":
                needed = ("Sport", "Event", "Nation", "Athlete", "Competition")
                checks.append(_check("Tables Sport, Event, Nation, Athlete, Competition exist", all(_table_exists(conn, t) for t in needed)))
                if all(_table_exists(conn, t) for t in needed):
                    has_drop = bool(re.search(r"DROP\s+TABLE\s+IF\s+EXISTS", code, re.IGNORECASE))
                    checks.append(_check("Includes DROP TABLE IF EXISTS cleanup", has_drop))
                    cfks = _fk_list(conn, "Competition")
                    checks.append(_check("Competition has FKs to Event and Athlete", any(f["table"] == "event" for f in cfks) and any(f["table"] == "athlete" for f in cfks)))
                    conn.execute("INSERT INTO Sport VALUES (1, 'Swimming')")
                    conn.execute("INSERT INTO Event VALUES (10, '100m Freestyle', 1)")
                    conn.execute("INSERT INTO Nation VALUES ('CHN', 'China')")
                    checks.append(_check("Duplicate Nation name rejected (UNIQUE)", _sql_expect_fails(conn, "INSERT INTO Nation VALUES ('CN2', 'China')")))
                    conn.execute("INSERT INTO Athlete VALUES (1, 'Pan', 'M', '2004-08-04', 'CHN')")
                    conn.execute("INSERT INTO Athlete VALUES (2, 'Kyle', 'M', '1998-06-25', 'CHN')")
                    conn.execute("INSERT INTO Competition VALUES (10, 1, 1)")
                    checks.append(_check("Invalid rank (e.g. 4) rejected by CHECK", _sql_expect_fails(conn, "INSERT INTO Competition VALUES (10, 2, 4)")))
                    checks.append(_check("Duplicate (eventID, rank) rejected by UNIQUE", _sql_expect_fails(conn, "INSERT INTO Competition VALUES (10, 2, 1)")))
                    conn.execute("INSERT INTO Competition VALUES (10, 2, 2)")
                    checks.append(_check("Valid 2nd place medal inserted cleanly", True))

            elif qid == "c6":
                needed = ("Member", "Book", "Loan")
                checks.append(_check("Tables Member, Book, Loan exist", all(_table_exists(conn, t) for t in needed)))
                if all(_table_exists(conn, t) for t in needed):
                    lfks = _fk_list(conn, "Loan")
                    checks.append(_check("Loan.memberID ON DELETE CASCADE", any(f["table"] == "member" and f["on_delete"] == "CASCADE" for f in lfks)))
                    checks.append(_check("Loan.isbn ON DELETE RESTRICT", any(f["table"] == "book" and f["on_delete"] == "RESTRICT" for f in lfks)))
                    conn.execute("INSERT INTO Member VALUES (1, 'Alice', 'a@lib.org')")
                    conn.execute("INSERT INTO Book (isbn, title) VALUES ('9780000000001', 'DB Systems')")
                    copies = conn.execute("SELECT copies FROM Book WHERE isbn='9780000000001'").fetchone()[0]
                    checks.append(_check("Book.copies defaults to 1", copies == 1))
                    checks.append(_check("Negative copies rejected (CHECK)", _sql_expect_fails(conn, "INSERT INTO Book VALUES ('9780000000002', 'Bad', -1)")))
                    conn.execute("INSERT INTO Loan VALUES (10, 1, '9780000000001', '2027-02-01')")
                    checks.append(_check("Deleting borrowed Book blocked (RESTRICT)", _sql_expect_fails(conn, "DELETE FROM Book WHERE isbn='9780000000001'")))
                    conn.execute("DELETE FROM Member WHERE memberID = 1")
                    checks.append(_check("Deleting Member cascades to Loan", conn.execute("SELECT COUNT(*) FROM Loan").fetchone()[0] == 0))

            elif qid == "c7":
                needed = ("Employee", "Project", "Assignment")
                checks.append(_check("Tables Employee, Project, Assignment exist", all(_table_exists(conn, t) for t in needed)))
                if all(_table_exists(conn, t) for t in needed):
                    efks = _fk_list(conn, "Employee")
                    checks.append(_check("Employee.managerID self-references Employee(empID) ON DELETE SET NULL", any(f["table"] == "employee" and f["from"] == "managerid" and f["on_delete"] == "SET NULL" for f in efks)))
                    acols = _col_info(conn, "Assignment")
                    checks.append(_check("Assignment has composite PK (empID, projID)", sum(1 for c in acols.values() if c["pk"] >= 1) == 2))
                    conn.execute("INSERT INTO Employee VALUES (1, 'Boss', NULL, 100000)")
                    conn.execute("INSERT INTO Employee VALUES (2, 'Dev', 1, 60000)")
                    checks.append(_check("Non-positive salary rejected", _sql_expect_fails(conn, "INSERT INTO Employee VALUES (3, 'Zero', 1, 0)")))
                    conn.execute("INSERT INTO Project VALUES (10, 'MockExam')")
                    conn.execute("INSERT INTO Assignment VALUES (2, 10, 20)")
                    checks.append(_check("Non-positive hours rejected", _sql_expect_fails(conn, "INSERT INTO Assignment VALUES (1, 10, 0)")))
                    conn.execute("DELETE FROM Employee WHERE empID = 1")
                    mgr = conn.execute("SELECT managerID FROM Employee WHERE empID = 2").fetchone()[0]
                    checks.append(_check("Deleting manager sets subordinate managerID to NULL", mgr is None))

        # ---- SELECT (Queries) ----
        elif qtype == "sql-select":
            conn.executescript(question["seedSql"])
            try:
                cur = conn.execute(code)
                actual_rows = [_normalize_row(r) for r in cur.fetchall()]
                actual_cols = [d[0] for d in (cur.description or [])]
                checks.append(_check("Query executes without errors", True))
            except sqlite3.Error as e:
                return _result([_check("Query executes without errors", False, str(e))])

            exp_cur = conn.execute(question["expectedSql"])
            exp_rows = [_normalize_row(r) for r in exp_cur.fetchall()]
            exp_cols = [d[0] for d in (exp_cur.description or [])]

            extra["resultTable"] = _format_table(actual_cols, actual_rows)
            extra["expectedTable"] = _format_table(exp_cols, exp_rows)

            col_count_ok = len(actual_cols) == len(exp_cols)
            checks.append(_check(
                f"Returns {len(exp_cols)} column(s)",
                col_count_ok,
                f"Got {len(actual_cols)} column(s): {actual_cols}"
            ))
            if question.get("orderMatters", True):
                rows_ok = actual_rows == exp_rows
                checks.append(_check(
                    "Rows and ordering match expected output",
                    rows_ok,
                    f"Expected {len(exp_rows)} row(s), got {len(actual_rows)} row(s)"
                ))
            else:
                rows_ok = sorted(actual_rows, key=str) == sorted(exp_rows, key=str)
                checks.append(_check(
                    "Returned rows match expected set",
                    rows_ok,
                    f"Expected {len(exp_rows)} row(s), got {len(actual_rows)} row(s)"
                ))

            for req_label, pattern in question.get("requiredPatterns", []):
                checks.append(_check(req_label, bool(re.search(pattern, code, re.IGNORECASE))))

        # ---- UPDATE & DELETE (DML) ----
        elif qtype == "sql-dml":
            conn.executescript(question["seedSql"])
            conn.execute("PRAGMA foreign_keys = ON;")
            try:
                conn.executescript(code)
                checks.append(_check("SQL DML executes without errors", True))
            except sqlite3.Error as e:
                return _result([_check("SQL DML executes without errors", False, str(e))])

            exp_conn = sqlite3.connect(":memory:")
            exp_conn.execute("PRAGMA foreign_keys = ON;")
            exp_conn.executescript(question["seedSql"])
            exp_conn.executescript(question["expectedSql"])

            for tbl in question["verifyTables"]:
                act_cur = conn.execute(f'SELECT * FROM "{tbl}" ORDER BY 1, 2') if tbl in ("Grade", "Sale") else conn.execute(f'SELECT * FROM "{tbl}" ORDER BY 1')
                exp_cur = exp_conn.execute(f'SELECT * FROM "{tbl}" ORDER BY 1, 2') if tbl in ("Grade", "Sale") else exp_conn.execute(f'SELECT * FROM "{tbl}" ORDER BY 1')
                act_rows = [_normalize_row(r) for r in act_cur.fetchall()]
                exp_rows = [_normalize_row(r) for r in exp_cur.fetchall()]
                act_cols = [d[0] for d in act_cur.description]
                checks.append(_check(
                    f"Table {tbl} final state matches expected",
                    act_rows == exp_rows,
                    f"Expected {len(exp_rows)} row(s), got {len(act_rows)} row(s)"
                ))
                if tbl == question["verifyTables"][0]:
                    extra["resultTable"] = _format_table(act_cols, act_rows)
                    extra["expectedTable"] = _format_table(act_cols, exp_rows)
            exp_conn.close()

            for req_label, pattern in question.get("requiredPatterns", []):
                checks.append(_check(req_label, bool(re.search(pattern, code, re.IGNORECASE))))
        else:
            return _result([_check("Unknown SQL category", False, qtype)])
    finally:
        conn.close()

    return _result(checks, extra)
