"""Question constructors. Codes remain stable when the display order changes."""

CATEGORIES = {"H": "html", "F": "flask", "C": "sql-create", "S": "sql-select", "D": "sql-dml"}
LEVELS = ("Foundation", "Exam-style", "Hard", "Boss")
FILES = {"html": "index.html", "flask": "app.py", "template": "templates/list.html",
         "sql": "answer.sql", "rows": "result.txt", "short": "answer.txt"}


def item(code, level, marks, source, topic, title, prompt, solution, *, kind="sql", **options):
    return dict(id="dbi2-" + code.lower(), code=code, category=CATEGORIES[code[0]],
                difficulty=LEVELS[level-1], marks=marks, source=source, topic=topic,
                title=title, prompt=prompt.strip(), solution=solution.strip(), kind=kind,
                filename=FILES[kind], **options)


def short(code, level, marks, source, topic, title, prompt, solution, *rubric, **options):
    """One group per idea. Within a group require each expression to match."""
    return item(code, level, marks, source, topic, title, prompt, solution,
                kind="short", rubric=rubric, **options)
