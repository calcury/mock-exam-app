"""
Auto-grader for COMP 1036 (Computer Fundamentals).
  - mcq:   exact set match on option keys (single or multi-select)
  - fill:  normalized exact match against accepted answers
  - short: key-term rubric check (user can always force-override in CF mode)
  - paper: handwritten self-graded (never auto-passed by Run & Grade)
"""

import re


def _check(name, passed, detail=""):
    return {"name": name, "passed": bool(passed), "detail": str(detail)}


def _result(checks, extra=None):
    total = len(checks)
    passed = sum(1 for c in checks if c["passed"])
    out = {
        "passed": passed == total and total > 0,
        "score": passed,
        "total": total,
        "checks": checks,
    }
    if extra:
        out.update(extra)
    return out


def _norm(val, mode=""):
    s = (val or "").strip().lower()
    if mode == "nospace":
        s = re.sub(r"\s+", "", s)
    elif mode == "hex":
        s = re.sub(r"\s+", "", s)
        if s.startswith("0x"):
            s = s[2:]
        if s.endswith("h"):
            s = s[:-1]
    else:
        s = " ".join(s.split())
    return s


def grade_cf(q, code):
    kind = q.get("kind")

    if kind == "paper":
        return {
            "passed": False,
            "score": 0,
            "total": 1,
            "pendingManual": True,
            "checks": [
                _check(
                    "Handwritten question — self-grade after checking solution",
                    False,
                    "点击「显示参考答案」，对照纸笔推导后点击「✓ 我做对了」或「× 我做错了」。",
                )
            ],
        }

    if kind == "mcq":
        raw = (code or "").strip()
        if not raw:
            return _result([_check("Selected an answer", False, "Please choose option(s) first.")])
        chosen = sorted({k.strip().lower() for k in re.split(r"[,;\s]+", raw) if k.strip()})
        expected = sorted(k.lower() for k in q["answer"])
        ok = chosen == expected
        return _result([
            _check(
                "MCQ answer",
                ok,
                f"Your choice: {', '.join(k.upper() for k in chosen)}" if ok else
                f"Your choice: {', '.join(k.upper() for k in chosen)} | Expected: {', '.join(k.upper() for k in expected)}",
            )
        ])

    if kind == "fill":
        raw = (code or "").strip()
        if not raw:
            return _result([_check("Non-empty answer", False, "Please enter an answer.")])
        mode = q.get("normalize", "")
        got = _norm(raw, mode)
        accepted = [_norm(a, mode) for a in q.get("accepted", [])]
        ok = got in accepted
        return _result([
            _check(
                "Exact answer match",
                ok,
                f"Got: {raw!r}" if ok else f"Got: {raw!r} (does not match expected value)",
            )
        ])

    if kind == "short":
        raw = (code or "").strip()
        if not raw:
            return _result([_check("Non-empty answer", False, "Please write your answer first.")])
        low = raw.lower()
        checks = []
        for idx, group in enumerate(q.get("rubric", []), start=1):
            hit = any(term.lower() in low for term in group)
            checks.append(_check(
                f"Key concept {idx}",
                hit,
                "Covered" if hit else f"Consider addressing: {' / '.join(group[:2])}",
            ))
        return _result(checks)

    return _result([_check("Unknown CF question kind", False, str(kind))])
