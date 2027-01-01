"""Idempotent historical awards based only on identifiable pass records."""

from datetime import datetime, timezone

from .checker import _award, static_eligibility
from .definitions import DEFINITIONS


UNPROVABLE = {
    "three_day_promise": "No historical submission dates or user timezone",
    "no_more_gaps": "Previous failed attempts are not retained after a pass",
    "perfect_course": "First submission outcomes are not retained",
    "night_owl": "Historical local submission time is unavailable",
    "early_bird": "Historical local submission time is unavailable",
    "comeback_kid": "Historical failure counts are unavailable",
    "ice_cold": "Historical first-submission sequence is unavailable",
    "welcome_back": "Historical daily activity is unavailable",
}


def backfill(db, courses, at=None):
    """Return a per-code evidence report; never invent events or award times."""
    at = at or datetime.now(timezone.utc)
    report = {
        row[0]: {"eligible_users": [], "awards_created": 0, "awards_skipped": 0,
                 "reason": UNPROVABLE.get(row[0], "Not yet eligible or already awarded"),
                 "evidence": "current identifiable pass rows and course metadata"
                 if row[0] not in UNPROVABLE else "none",
                 "future_event_tracking_required": row[0] in UNPROVABLE}
        for row in DEFINITIONS
    }
    for (username,) in db.execute("SELECT username FROM users").fetchall():
        global_codes, course_codes, _ = static_eligibility(db, username, courses)
        for code in global_codes:
            report[code]["eligible_users"].append(username)
            if _award(db, username, code, None, at):
                report[code]["awards_created"] += 1
            else:
                report[code]["awards_skipped"] += 1
        for cid, codes in course_codes.items():
            for code in codes:
                report[code]["eligible_users"].append(f"{username}@{cid}")
                if _award(db, username, code, cid, at):
                    report[code]["awards_created"] += 1
                else:
                    report[code]["awards_skipped"] += 1
    return report
