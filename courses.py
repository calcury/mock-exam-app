"""
Course Registry for the Modular Mock Exam App.
Each course is completely isolated (questions, coverage checklist, graders,
user progress, and leaderboard). To add a new course later, add an entry here.

COMP 1048 combines:
  - The rebuilt 80-question practice bank (`dbi2-*`) from `questions.py`
  - The original 55-question legacy bank (`L-H*`, `L-F*`, `L-C*`, `L-S*`, `L-D*`)
    from `legacy_questions.py` so no existing questions or user progress are lost.
"""

from cf_graders import grade_cf
from cf_questions import CF_COVERAGE, CF_QUESTIONS
from graders import grade_answer
from legacy_graders import (
    grade_flask as legacy_grade_flask,
    grade_html as legacy_grade_html,
    grade_sql as legacy_grade_sql,
)
from legacy_questions import HTML_COVERAGE as LEGACY_HTML_COVERAGE
from legacy_questions import QUESTIONS as LEGACY_RAW_QUESTIONS
from legacy_prompts import LEGACY_PROMPTS
from questions import QUESTIONS as NEW_QUESTIONS

_MARKS_BY_DIFF = {
    "Foundation": 4,
    "Exam-style": 6,
    "Hard": 8,
    "Boss": 10,
}

_CAT_ORDER = ("html", "flask", "sql-create", "sql-select", "sql-dml")


def _prepare_legacy_questions():
    prepared = []
    for raw in LEGACY_RAW_QUESTIONS:
        q = dict(raw)
        q["_topic_inferred"] = "topic" not in q
        if not q["code"].startswith("L-"):
            q["code"] = f"L-{q['code']}"
        if q["id"] in LEGACY_PROMPTS:
            q["prompt"] = LEGACY_PROMPTS[q["id"]]
        q.setdefault("topic", q.get("source", "Legacy Practice"))
        q.setdefault("marks", _MARKS_BY_DIFF.get(q.get("difficulty"), 6))
        q.setdefault("kind", "html" if q["category"] == "html" else ("flask" if q["category"] == "flask" else "sql"))
        prepared.append(q)
    return prepared


LEGACY_QUESTIONS = _prepare_legacy_questions()


def _combine_by_category(new_qs, legacy_qs):
    grouped = {cat: [] for cat in _CAT_ORDER}
    for q in new_qs:
        grouped[q["category"]].append(q)
    for q in legacy_qs:
        grouped[q["category"]].append(q)
    out = []
    for cat in _CAT_ORDER:
        out.extend(grouped[cat])
    return out


ALL_QUESTIONS = _combine_by_category(NEW_QUESTIONS, LEGACY_QUESTIONS)


def _grade_combined(q, code):
    if q["id"].startswith("dbi2-"):
        return grade_answer(q, code)
    if q["category"] == "html":
        return legacy_grade_html(q["id"], code)
    if q["category"] == "flask":
        return legacy_grade_flask(q["id"], code)
    return legacy_grade_sql(q, code)


COMBINED_COVERAGE = [
    {"topic": q["topic"], "tags": q["source"], "questions": q["code"]}
    for q in NEW_QUESTIONS
    if q["category"] == "html"
] + LEGACY_HTML_COVERAGE


COURSES = [
    {
        "id": "comp1048",
        "code": "COMP 1048",
        "shortName": "DBI",
        "title": "COMP 1048 · Databases and Interfaces",
        "examHeader": "COMP1048-E1",
        "subtitle": "HTML (25) · Flask (24) · SQL (CREATE 19 · SELECT 48 · DML 19)",
        "questions": ALL_QUESTIONS,
        "questionsById": {q["id"]: q for q in ALL_QUESTIONS},
        "coverage": COMBINED_COVERAGE,
        "coverageTitle": "Questions by topic and lecture",
        "grader": _grade_combined,
        "strictRetry": False,
        "allowManualOverrideAll": False,
        "categories": [
            {"id": "all", "label": "All"},
            {"id": "html", "label": "HTML", "tag": "HTML"},
            {"id": "flask", "label": "Flask", "tag": "Flask"},
            {"id": "sql-create", "label": "SQL CREATE", "tag": "CREATE"},
            {"id": "sql-select", "label": "SQL SELECT", "tag": "SELECT"},
            {"id": "sql-dml", "label": "UPDATE/DELETE", "tag": "UPDATE/DEL"},
        ],
    },
    {
        "id": "comp1036",
        "code": "COMP 1036",
        "shortName": "CF",
        "title": "COMP 1036 · Computer Fundamentals",
        "examHeader": "COMP1036/AE1CSF",
        "subtitle": "MCQ (10) · Fill-in (10) · Short (6) · Handwritten (6)",
        "questions": CF_QUESTIONS,
        "questionsById": {q["id"]: q for q in CF_QUESTIONS},
        "coverage": CF_COVERAGE,
        "coverageTitle": "2026-27 CF Syllabus & Sample Question Coverage",
        "grader": grade_cf,
        "strictRetry": True,
        "allowManualOverrideAll": True,
        "categories": [
            {"id": "all", "label": "All"},
            {"id": "cf-mcq", "label": "选择题 MCQ", "tag": "MCQ"},
            {"id": "cf-fill", "label": "填空题 Fill", "tag": "FILL"},
            {"id": "cf-short", "label": "简答题 Short", "tag": "SHORT"},
            {"id": "cf-paper", "label": "手写题 Paper", "tag": "PAPER"},
        ],
    },
]

COURSES_BY_ID = {c["id"]: c for c in COURSES}
DEFAULT_COURSE_ID = COURSES[0]["id"]


def get_course(course_id=None):
    if not course_id:
        return COURSES_BY_ID[DEFAULT_COURSE_ID]
    return COURSES_BY_ID.get(str(course_id).strip().lower())
