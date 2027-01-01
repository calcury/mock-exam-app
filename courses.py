"""
Course Registry for the Modular Mock Exam App.
Each course is completely isolated (questions, coverage checklist, graders,
user progress, and leaderboard). To add a new course later, add an entry here.
"""

from graders import grade_answer
from questions import QUESTIONS


COURSES = [
    {
        "id": "comp1048",
        "code": "COMP 1048",
        "shortName": "DBI",
        "title": "COMP 1048 · Databases and Interfaces",
        "examHeader": "COMP1048-E1",
        "subtitle": "HTML · Flask · SQL",
        "questions": QUESTIONS,
        "questionsById": {q["id"]: q for q in QUESTIONS},
        "coverage": [{"topic": q["topic"], "tags": q["source"], "questions": q["code"]}
                     for q in QUESTIONS if q["category"] == "html"],
        "coverageTitle": "Questions by topic and lecture",
        "grader": grade_answer,
    },
]

COURSES_BY_ID = {c["id"]: c for c in COURSES}
DEFAULT_COURSE_ID = COURSES[0]["id"]


def get_course(course_id=None):
    if not course_id:
        return COURSES_BY_ID[DEFAULT_COURSE_ID]
    return COURSES_BY_ID.get(str(course_id).strip().lower())
