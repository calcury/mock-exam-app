"""
Reorganizes COMP 1036 CF questions strictly by 2026-27 Exam Question Order:
  T1 (cf-t1): 1. 进制与编码       (5 questions)
  T2 (cf-t2): 2. 布尔代数与逻辑门  (5 questions)
  T3 (cf-t3): 3. 加法器/ALU/CPU   (5 questions)
  T4 (cf-t4): 4. 移位与 IEEE 754  (6 questions)
  T5 (cf-t5): 5. 时序分析与时序图  (6 questions)
  T6 (cf-t6): 6. 时序与状态机设计  (5 questions)
  T7 (cf-t7): 7. 存储层次与 Cache (7 questions)
Total: 39 questions (all 32 existing IDs preserved so zero progress is lost!).
"""

from cf_extra import CF_EXTRA_QUESTIONS
from cf_questions import CF_QUESTIONS

_DIFF_ORDER = {"Foundation": 0, "Exam-style": 1, "Hard": 2, "Boss": 3}

TOPIC_MAP = {
    # T1: 进制与编码
    "cf-f1": "cf-t1", "cf-f2": "cf-t1", "cf-f3": "cf-t1", "cf-f6": "cf-t1", "cf-s1": "cf-t1",
    # T2: 布尔代数与逻辑门
    "cf-mc1": "cf-t2", "cf-f4": "cf-t2",
    # T3: 加法器 / ALU / CPU
    "cf-f5": "cf-t3", "cf-mc6": "cf-t3", "cf-mc7": "cf-t3", "cf-s5": "cf-t3",
    # T4: 移位与 IEEE 754 浮点
    "cf-mc2": "cf-t4", "cf-mc3": "cf-t4", "cf-s2": "cf-t4", "cf-f7": "cf-t4", "cf-f8": "cf-t4", "cf-p1": "cf-t4",
    # T5: 时序电路分析与时序图
    "cf-mc4": "cf-t5", "cf-mc5": "cf-t5", "cf-s3": "cf-t5", "cf-s4": "cf-t5", "cf-p2": "cf-t5", "cf-p3": "cf-t5",
    # T6: 时序与状态机设计
    "cf-p4": "cf-t6", "cf-p5": "cf-t6",
    # T7: 存储层次与 Cache
    "cf-mc8": "cf-t7", "cf-mc9": "cf-t7", "cf-mc10": "cf-t7", "cf-s6": "cf-t7", "cf-f9": "cf-t7", "cf-f10": "cf-t7", "cf-p6": "cf-t7",
}

NEW_TOPIC_QUESTIONS = [
    # --- T2 additions (3) ---
    {
        "id": "cf-n-b1",
        "code": "T2-B1",
        "category": "cf-t2",
        "kind": "mcq",
        "difficulty": "Foundation",
        "marks": 1,
        "topic": "De Morgan's Laws",
        "source": "W5 Boolean Algebra / W11 Slide 10",
        "title": "De Morgan's Law Equivalence",
        "prompt": "According to De Morgan's Law, which expression is logically equivalent to `NOT (A AND B)`?",
        "options": [
            {"key": "a", "text": "(NOT A) AND (NOT B)"},
            {"key": "b", "text": "(NOT A) OR (NOT B)"},
            {"key": "c", "text": "A OR (NOT B)"},
            {"key": "d", "text": "NOT (A OR B)"},
        ],
        "answer": ["b"],
        "multi": False,
        "solution": "Answer: B. De Morgan's Law: NOT (A AND B) = (NOT A) OR (NOT B).",
    },
    {
        "id": "cf-n-b2",
        "code": "T2-B2",
        "category": "cf-t2",
        "kind": "fill",
        "difficulty": "Exam-style",
        "marks": 2,
        "topic": "Boolean Simplification",
        "source": "W11 Revision Slide 11",
        "title": "Simplify Double-Negation Expression",
        "prompt": "Simplify `NOT(NOT(x) AND NOT(x OR y))` to its simplest form using `x`, `y`, and `OR`/`AND` (e.g., `x OR y`).",
        "accepted": ["xory", "yorx", "x+y", "y+x", "x|y", "y|x"],
        "normalize": "nospace",
        "solution": "NOT(NOT(x) AND NOT(x OR y)) = NOT(NOT(x) AND NOT(x) AND NOT(y)) = NOT(NOT(x) AND NOT(y)) = x OR y.",
    },
    {
        "id": "cf-n-b3",
        "code": "T2-B3",
        "category": "cf-t2",
        "kind": "paper",
        "difficulty": "Hard",
        "marks": 4,
        "topic": "Boolean Simplification & Truth Table",
        "source": "2024-25 Past Exam Q1c",
        "title": "Handwritten: Simplify 3 Boolean Expressions",
        "prompt": "Work on paper: Simplify the following Boolean expressions (showing intermediate steps is recommended for partial credit):\n(i) `B(BD + A'D) + DA'`\n(ii) `(AB + A'C)A + C'C`\n(iii) `B(AC + A(AC)) + BB'`",
        "solution": (
            "(i) B(BD + A'D) + DA' = BD + BA'D + DA' = BD + A'D(B + 1) = BD + A'D = D(B + A')\n"
            "(ii) (AB + A'C)A + C'C = ABA + A'CA + 0 = AB + 0 = AB\n"
            "(iii) B(AC + A(AC)) + BB' = B(AC + AC) + 0 = ABC"
        ),
    },
    # --- T3 addition (1) ---
    {
        "id": "cf-n-a1",
        "code": "T3-A1",
        "category": "cf-t3",
        "kind": "fill",
        "difficulty": "Foundation",
        "marks": 1,
        "topic": "Half Adder",
        "source": "W11 Revision Slides 22-24",
        "title": "Half Adder Output",
        "prompt": "A Half Adder has inputs `A = 1, B = 1`. Enter its outputs as `Carry,Sum` (e.g., `0,1`).",
        "accepted": ["1,0", "10"],
        "normalize": "nospace",
        "solution": "1 + 1 = (10)_2 -> Carry = 1 (AND), Sum = 0 (XOR) -> 1,0.",
    },
    # --- T6 additions (3) ---
    {
        "id": "cf-n-d1",
        "code": "T6-D1",
        "category": "cf-t6",
        "kind": "fill",
        "difficulty": "Foundation",
        "marks": 1,
        "topic": "State Encoding",
        "source": "W8 Sequential Circuit Design",
        "title": "Minimum Flip-Flops for 6 States",
        "prompt": "What is the minimum number of flip-flops required to encode a synchronous FSM with 6 distinct states?",
        "accepted": ["3"],
        "solution": "2^2 = 4 < 6 <= 8 = 2^3, so at least 3 flip-flops are required.",
    },
    {
        "id": "cf-n-d2",
        "code": "T6-D2",
        "category": "cf-t6",
        "kind": "mcq",
        "difficulty": "Exam-style",
        "marks": 2,
        "topic": "FSM Unused States",
        "source": "W8 Sequential Circuit Design",
        "title": "Handling Unused States in K-Maps",
        "prompt": "When designing a 6-state counter using 3 flip-flops, how are the 2 unused state combinations typically treated in the K-maps when minimizing next-state logic (if self-recovery is not specified)?",
        "options": [
            {"key": "a", "text": "Always set to 1"},
            {"key": "b", "text": "Treated as don't-care (X) conditions to simplify the Boolean equations"},
            {"key": "c", "text": "Removed from the K-map grid"},
            {"key": "d", "text": "Always connected directly to the clock"},
        ],
        "answer": ["b"],
        "multi": False,
        "solution": "Answer: B. Unused states are marked as don't-care (X) to allow larger K-map groupings and simpler gate logic (though in safety-critical designs you should verify they don't form an isolated lock-up loop).",
    },
    {
        "id": "cf-n-d3",
        "code": "T6-D3",
        "category": "cf-t6",
        "kind": "paper",
        "difficulty": "Hard",
        "marks": 6,
        "topic": "Synchronous Counter Design",
        "source": "W8 Sequential Circuit Design",
        "title": "Handwritten: 2-Bit Mod-4 Counter Using T Flip-Flops",
        "prompt": "Work on paper: Design a 2-bit synchronous up-counter (`00 -> 01 -> 10 -> 11 -> 00`) using two T flip-flops (`Q1, Q0`). Show: (1) the state transition table with required `T1` and `T0` inputs, (2) K-maps, and (3) the final logic equations for `T1` and `T0`.",
        "solution": (
            "Q1 Q0 -> Q1+ Q0+ | T1 | T0\n"
            "0  0  ->  0   1  |  0 |  1\n"
            "0  1  ->  1   0  |  1 |  1\n"
            "1  0  ->  1   1  |  0 |  1\n"
            "1  1  ->  0   0  |  1 |  1\n"
            "Final equations:\n"
            "  T0 = 1\n"
            "  T1 = Q0"
        ),
    },
]

CF_CATEGORIES = [
    {"id": "all", "label": "All"},
    {"id": "cf-t1", "label": "1. 进制编码", "tag": "Q1·进制"},
    {"id": "cf-t2", "label": "2. 布尔逻辑", "tag": "Q2·布尔"},
    {"id": "cf-t3", "label": "3. ALU/CPU", "tag": "Q3·ALU"},
    {"id": "cf-t4", "label": "4. 移位/浮点", "tag": "Q4·浮点"},
    {"id": "cf-t5", "label": "5. 时序分析", "tag": "Q5·时序"},
    {"id": "cf-t6", "label": "6. 电路设计", "tag": "Q6·设计"},
    {"id": "cf-t7", "label": "7. 存储/Cache", "tag": "Q7·缓存"},
]


def build_exam_ordered_cf_questions():
    grouped = {f"cf-t{i}": [] for i in range(1, 8)}
    for raw in CF_QUESTIONS:
        q = dict(raw)
        q["category"] = TOPIC_MAP[q["id"]]
        grouped[q["category"]].append(q)
    for raw in NEW_TOPIC_QUESTIONS:
        grouped[raw["category"]].append(dict(raw))
    for raw in CF_EXTRA_QUESTIONS:
        grouped[raw["category"]].append(dict(raw))

    ordered = []
    for i in range(1, 8):
        cat = f"cf-t{i}"
        qs = sorted(grouped[cat], key=lambda x: _DIFF_ORDER.get(x["difficulty"], 9))
        for idx, q in enumerate(qs, start=1):
            q["code"] = f"T{i}-{idx}"
        ordered.extend(qs)
    return ordered


CF_EXAM_QUESTIONS = build_exam_ordered_cf_questions()
