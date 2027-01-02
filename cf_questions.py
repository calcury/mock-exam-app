"""
COMP 1036 (Computer Fundamentals) — 2026-27 Practice Bank (32 Questions)
Aligned with W11 Revision Blueprint + Weeks 6-10 Sample Questions + overlapping Past Paper topics:
  - cf-mcq   (10): Single-choice & multi-select MCQs
  - cf-fill  (10): Exact numeric / binary / hex / expression fill-in-the-blank
  - cf-short  (6): Typed short-answer with key-term checks + manual override
  - cf-paper  (6): Handwritten / drawing / design questions (reveal answer + self-grade)
"""

CF_COVERAGE = [
    {"topic": "Boolean Logic & Simplification", "tags": "NAND universality, precedence, Boolean algebra, truth tables", "questions": "MC1, F4, F5, S6"},
    {"topic": "Binary Arithmetic & Signed Encodings", "tags": "2's complement, 1's complement, Excess-n, Half/Full Adder", "questions": "F1, F2, F3, F6, S1"},
    {"topic": "Week 6: Advanced Arithmetic & IEEE 754", "tags": "Shifts, overflow, single-precision float, bias=127, hex word", "questions": "MC2, MC3, F7, F8, S2, P1"},
    {"topic": "Week 7: Sequential Circuit Analysis", "tags": "D/T/JK flip-flops, excitation tables, timing diagrams, Mealy vs Moore", "questions": "MC4, MC5, S3, S4, P2, P3"},
    {"topic": "Week 8: Sequential Circuit Design", "tags": "State diagram, state table, K-map, mixed-FF counter design", "questions": "P4, P5"},
    {"topic": "Week 9: General Purpose Computers & ALU", "tags": "Hack ALU control bits (zr/ng), Fetch-Decode-Execute cycle", "questions": "MC6, MC7, S5"},
    {"topic": "Week 10: Memory Hierarchy & Cache", "tags": "SRAM vs DRAM, access methods, locality, direct/set-assoc/full-assoc, tag/index/offset, hit rate, LRU", "questions": "MC8, MC9, MC10, F9, F10, S6, P6"},
]

CF_MCQ = [
    {
        "id": "cf-mc1",
        "code": "MC1",
        "category": "cf-mcq",
        "kind": "mcq",
        "difficulty": "Foundation",
        "marks": 1,
        "topic": "Boolean Logic",
        "source": "W11 Revision Slide 6",
        "title": "Universal Logic Gate",
        "prompt": "Which single elementary logic gate can be used to construct AND, OR, NOT, and therefore every possible combinational chip?",
        "options": [
            {"key": "a", "text": "XOR"},
            {"key": "b", "text": "NAND"},
            {"key": "c", "text": "AND"},
            {"key": "d", "text": "OR"},
        ],
        "answer": ["b"],
        "multi": False,
        "solution": "Answer: B (NAND). NAND is functionally complete: NOT, AND, and OR can all be built purely from NAND gates.",
    },
    {
        "id": "cf-mc2",
        "code": "MC2",
        "category": "cf-mcq",
        "kind": "mcq",
        "difficulty": "Exam-style",
        "marks": 2,
        "topic": "Advanced Arithmetic",
        "source": "W6 Advanced Arithmetic / W11 Revision Slide 47",
        "title": "Arithmetic vs Logical Right Shift",
        "prompt": "Which statement correctly distinguishes an arithmetic right shift from a logical right shift on an 8-bit signed two's complement integer?",
        "options": [
            {"key": "a", "text": "Arithmetic right shift fills the vacated MSB with 0; logical right shift replicates the sign bit."},
            {"key": "b", "text": "Arithmetic right shift replicates the sign bit into the vacated MSB; logical right shift fills with 0."},
            {"key": "c", "text": "Both always fill the vacated MSB with 1 for negative numbers."},
            {"key": "d", "text": "Logical right shift preserves the sign of negative numbers when dividing by 2."},
        ],
        "answer": ["b"],
        "multi": False,
        "solution": "Answer: B. Arithmetic right shift preserves the sign bit (sign extension), whereas logical right shift always shifts in 0 at the MSB.",
    },
    {
        "id": "cf-mc3",
        "code": "MC3",
        "category": "cf-mcq",
        "kind": "mcq",
        "difficulty": "Hard",
        "marks": 2,
        "topic": "IEEE 754 Floating Point",
        "source": "W6 Advanced Arithmetic / W11 Revision Slide 47",
        "title": "IEEE 754 Single-Precision Special Values",
        "prompt": "In IEEE 754 single-precision (32-bit) floating point, select ALL correct statements about an exponent field of all 1s (`11111111`).",
        "options": [
            {"key": "a", "text": "If fraction = 0 and sign = 0, the value represents +Infinity."},
            {"key": "b", "text": "If fraction = 0 and sign = 1, the value represents -Infinity."},
            {"key": "c", "text": "If fraction != 0, the value represents NaN (Not a Number)."},
            {"key": "d", "text": "If fraction = 0, the value represents normalized 0.0."},
        ],
        "answer": ["a", "b", "c"],
        "multi": True,
        "solution": "Answer: A, B, C. All-1s exponent with fraction=0 gives ±Infinity; all-1s exponent with non-zero fraction gives NaN. Zero uses all-0s exponent and fraction.",
    },
    {
        "id": "cf-mc4",
        "code": "MC4",
        "category": "cf-mcq",
        "kind": "mcq",
        "difficulty": "Exam-style",
        "marks": 2,
        "topic": "Sequential Circuit Analysis",
        "source": "W7 Sequential Circuit Analysis / W11 Slide 48",
        "title": "JK Flip-Flop Toggle Condition",
        "prompt": "For a JK flip-flop triggered on the active clock edge, which input combination causes the output Q to toggle (Q_next = NOT Q)?",
        "options": [
            {"key": "a", "text": "J = 0, K = 0"},
            {"key": "b", "text": "J = 0, K = 1"},
            {"key": "c", "text": "J = 1, K = 0"},
            {"key": "d", "text": "J = 1, K = 1"},
        ],
        "answer": ["d"],
        "multi": False,
        "solution": "Answer: D (J=1, K=1). 00=Hold, 01=Reset (0), 10=Set (1), 11=Toggle.",
    },
    {
        "id": "cf-mc5",
        "code": "MC5",
        "category": "cf-mcq",
        "kind": "mcq",
        "difficulty": "Exam-style",
        "marks": 2,
        "topic": "Sequential Circuit Analysis",
        "source": "W7 / W11 Revision Slide 48",
        "title": "Mealy vs Moore State Machines",
        "prompt": "What is the key criterion for deciding whether a sequential circuit is a Mealy machine or a Moore machine?",
        "options": [
            {"key": "a", "text": "A Mealy machine uses D flip-flops; a Moore machine uses JK flip-flops."},
            {"key": "b", "text": "A Mealy output depends on both current state and current input; a Moore output depends only on current state."},
            {"key": "c", "text": "A Moore machine cannot have any combinational logic."},
            {"key": "d", "text": "A Mealy machine has no clock signal."},
        ],
        "answer": ["b"],
        "multi": False,
        "solution": "Answer: B. Check whether the output depends directly on the external input (Mealy) or solely on the current state (Moore).",
    },
    {
        "id": "cf-mc6",
        "code": "MC6",
        "category": "cf-mcq",
        "kind": "mcq",
        "difficulty": "Foundation",
        "marks": 1,
        "topic": "Hack ALU",
        "source": "W4 / W11 Revision Slide 36",
        "title": "Hack ALU Status Flags",
        "prompt": "When the Hack ALU produces a 16-bit output of `0000 0000 0000 0000`, what are the values of the status flags `zr` and `ng`?",
        "options": [
            {"key": "a", "text": "zr = 0, ng = 0"},
            {"key": "b", "text": "zr = 1, ng = 0"},
            {"key": "c", "text": "zr = 1, ng = 1"},
            {"key": "d", "text": "zr = 0, ng = 1"},
        ],
        "answer": ["b"],
        "multi": False,
        "solution": "Answer: B. zr=1 when out == 0; ng=1 when out < 0 (MSB is 1). Zero is not negative, so ng=0.",
    },
    {
        "id": "cf-mc7",
        "code": "MC7",
        "category": "cf-mcq",
        "kind": "mcq",
        "difficulty": "Foundation",
        "marks": 1,
        "topic": "General Purpose Computers",
        "source": "W9 / W11 Revision Slide 41",
        "title": "Fetch-Decode-Execute Cycle Order",
        "prompt": "Which sequence correctly orders the three phases of the basic Fetch-Decode-Execute cycle?",
        "options": [
            {"key": "a", "text": "Decode -> Fetch -> Execute"},
            {"key": "b", "text": "Fetch -> Execute -> Decode"},
            {"key": "c", "text": "Fetch -> Decode -> Execute"},
            {"key": "d", "text": "Execute -> Fetch -> Decode"},
        ],
        "answer": ["c"],
        "multi": False,
        "solution": "Answer: C. Fetch the instruction at PC, decode the opcode, then execute the operation.",
    },
    {
        "id": "cf-mc8",
        "code": "MC8",
        "category": "cf-mcq",
        "kind": "mcq",
        "difficulty": "Exam-style",
        "marks": 3,
        "topic": "Memory Hierarchy & SRAM",
        "source": "Sample Questions Weeks 6-10 Q3.1",
        "title": "Properties of SRAM (Multi-Select)",
        "prompt": "Select ALL correct statements about SRAM (Static RAM).",
        "options": [
            {"key": "a", "text": "Has more capacity than DRAM"},
            {"key": "b", "text": "Faster than CPU registers"},
            {"key": "c", "text": "Loses stored data when powered OFF (volatile)"},
            {"key": "d", "text": "More expensive per bit than DRAM"},
            {"key": "e", "text": "Does not need periodic refreshing"},
            {"key": "f", "text": "Essentially analog storage"},
        ],
        "answer": ["c", "d", "e"],
        "multi": True,
        "solution": "Answer: C, D, E. SRAM is volatile, faster and more expensive than DRAM (slower/larger than registers), digital, and requires no refresh cycle.",
    },
    {
        "id": "cf-mc9",
        "code": "MC9",
        "category": "cf-mcq",
        "kind": "mcq",
        "difficulty": "Hard",
        "marks": 3,
        "topic": "Memory Access Methods",
        "source": "Sample Questions Weeks 6-10 Q3.2",
        "title": "Random Access Method (Multi-Select)",
        "prompt": "Select ALL correct statements about the RANDOM access method.",
        "options": [
            {"key": "a", "text": "Access time strongly depends on the data's physical location"},
            {"key": "b", "text": "Used to access data stored on magnetic hard disk"},
            {"key": "c", "text": "Access time is less variable than the sequential access method"},
            {"key": "d", "text": "Can be used to access data in DRAM"},
        ],
        "answer": ["c", "d"],
        "multi": True,
        "solution": "Answer: C, D. Random access gives nearly uniform access time independent of location (used in DRAM/SRAM), unlike hard disks (direct access) or tape (sequential).",
    },
    {
        "id": "cf-mc10",
        "code": "MC10",
        "category": "cf-mcq",
        "kind": "mcq",
        "difficulty": "Hard",
        "marks": 3,
        "topic": "Memory Hierarchy",
        "source": "Sample Questions Weeks 6-10 Q3.3",
        "title": "Memory Hierarchy Principles (Multi-Select)",
        "prompt": "Select ALL correct statements about the memory hierarchy.",
        "options": [
            {"key": "a", "text": "Higher levels (closer to CPU) are faster than lower levels"},
            {"key": "b", "text": "Works only for programs with zero locality of reference"},
            {"key": "c", "text": "Improves system performance while keeping cost reasonable"},
            {"key": "d", "text": "Cache memory has higher capacity than main memory"},
            {"key": "e", "text": "Each level is characterized by its capacity, speed, and cost"},
        ],
        "answer": ["a", "c", "e"],
        "multi": True,
        "solution": "Answer: A, C, E. Memory hierarchy relies on good locality of reference, and cache is much smaller (not larger) than main memory.",
    },
]

CF_FILL = [
    {
        "id": "cf-f1",
        "code": "F1",
        "category": "cf-fill",
        "kind": "fill",
        "difficulty": "Foundation",
        "marks": 2,
        "topic": "Two's Complement",
        "source": "2024-25 Past Exam Q1a",
        "title": "8-bit Two's Complement Binary to Decimal",
        "prompt": "Convert the 8-bit two's complement binary number `1011 0100` into signed decimal. (Enter only the integer, e.g. `-42`.)",
        "accepted": ["-76"],
        "solution": "10110100 has MSB=1 (negative). Invert bits: 01001011, add 1 -> 01001100 = 64 + 8 + 4 = 76. Answer: -76.",
    },
    {
        "id": "cf-f2",
        "code": "F2",
        "category": "cf-fill",
        "kind": "fill",
        "difficulty": "Foundation",
        "marks": 2,
        "topic": "Two's Complement",
        "source": "2024-25 Past Exam Q1b",
        "title": "Decimal to 8-bit Two's Complement Binary",
        "prompt": "Convert the decimal integer `-87` into 8-bit two's complement binary. (Spaces optional.)",
        "accepted": ["10101001"],
        "normalize": "nospace",
        "solution": "+87 = 64 + 16 + 4 + 2 + 1 = 01010111. Invert: 10101000. Add 1: 10101001.",
    },
    {
        "id": "cf-f3",
        "code": "F3",
        "category": "cf-fill",
        "kind": "fill",
        "difficulty": "Foundation",
        "marks": 2,
        "topic": "Excess-n Representation",
        "source": "W11 Revision Slide 18",
        "title": "Excess-3 Encoding",
        "prompt": "In 4-bit Excess-3 (offset binary with bias n = 3), what 4-bit pattern represents the signed value `-2`?",
        "accepted": ["0001"],
        "normalize": "nospace",
        "solution": "Value + bias = -2 + 3 = 1 -> 0001.",
    },
    {
        "id": "cf-f4",
        "code": "F4",
        "category": "cf-fill",
        "kind": "fill",
        "difficulty": "Exam-style",
        "marks": 2,
        "topic": "Boolean Precedence",
        "source": "W11 Revision Slide 9",
        "title": "Evaluate Boolean Expression",
        "prompt": "Given `X = 1, Y = 0, Z = 1`, evaluate `NOT X OR Y AND Z` using standard Boolean precedence (NOT, then AND, then OR). Enter `0` or `1`.",
        "accepted": ["0"],
        "solution": "((NOT 1) OR (0 AND 1)) = (0 OR 0) = 0.",
    },
    {
        "id": "cf-f5",
        "code": "F5",
        "category": "cf-fill",
        "kind": "fill",
        "difficulty": "Exam-style",
        "marks": 2,
        "topic": "Full Adder",
        "source": "W11 Revision Slide 26",
        "title": "Full Adder Output",
        "prompt": "A Full Adder has inputs `A = 1, B = 1, C_in = 1`. Enter the outputs as `C_out,Sum` (e.g., `1,0`).",
        "accepted": ["1,1", "11"],
        "normalize": "nospace",
        "solution": "1 + 1 + 1 = 3 = (11)_2, so C_out = 1, Sum = 1 -> 1,1.",
    },
    {
        "id": "cf-f6",
        "code": "F6",
        "category": "cf-fill",
        "kind": "fill",
        "difficulty": "Exam-style",
        "marks": 2,
        "topic": "Two's Complement Range",
        "source": "W11 Revision Slide 19",
        "title": "N-bit Two's Complement Minimum",
        "prompt": "What is the most negative decimal integer representable by an 8-bit two's complement signed number?",
        "accepted": ["-128"],
        "solution": "-(2^(8-1)) = -128. Range is -128 to +127.",
    },
    {
        "id": "cf-f7",
        "code": "F7",
        "category": "cf-fill",
        "kind": "fill",
        "difficulty": "Hard",
        "marks": 3,
        "topic": "IEEE 754 Floating Point",
        "source": "Sample Questions Weeks 6-10 Q1",
        "title": "IEEE 754 Biased Exponent",
        "prompt": "When converting `3A.F0` (hex) to IEEE 754 single-precision floating point (`1.110101111 x 2^5`), what is the 8-bit **biased exponent** in binary (bias = 127)?",
        "accepted": ["10000100"],
        "normalize": "nospace",
        "solution": "Biased exponent = 5 + 127 = 132 = 128 + 4 = 10000100.",
    },
    {
        "id": "cf-f8",
        "code": "F8",
        "category": "cf-fill",
        "kind": "fill",
        "difficulty": "Boss",
        "marks": 4,
        "topic": "IEEE 754 Floating Point",
        "source": "Sample Questions Weeks 6-10 Q1",
        "title": "IEEE 754 Single-Precision Hex Word",
        "prompt": "Convert hexadecimal `3A.F0` into its full 32-bit IEEE 754 single-precision floating-point word in hexadecimal (e.g., `426BC000`, `0x` prefix optional).",
        "accepted": ["426bc000"],
        "normalize": "hex",
        "solution": "Sign=0, Exp=10000100, Frac=11010111100000000000000 -> 0100 0010 0110 1011 1100 0000 0000 0000 = 426BC000.",
    },
    {
        "id": "cf-f9",
        "code": "F9",
        "category": "cf-fill",
        "kind": "fill",
        "difficulty": "Hard",
        "marks": 3,
        "topic": "Cache Address Fields",
        "source": "Sample Questions Weeks 6-10 Q5a",
        "title": "8-Way Set-Associative Cache Tag & Set Bits",
        "prompt": "A 32-bit byte-addressed system (1 word = 4 bytes) has a 1K-word cache, 8-way set-associative, 1 word per block. Enter `set_index_bits,tag_bits` (e.g., `6,24`).",
        "accepted": ["7,23"],
        "normalize": "nospace",
        "solution": "1K words / 1 word per block / 8 ways = 128 sets = 2^7 -> set index = 7 bits. Byte offset = 2, word offset = 0. Tag = 32 - 7 - 0 - 2 = 23 bits -> 7,23.",
    },
    {
        "id": "cf-f10",
        "code": "F10",
        "category": "cf-fill",
        "kind": "fill",
        "difficulty": "Boss",
        "marks": 4,
        "topic": "Cache Hit Rate",
        "source": "Sample Questions Weeks 6-10 Q5b",
        "title": "Cache Hit Rate Calculation",
        "prompt": "For the cache in F9 (128 sets, 8-way, initially empty), the CPU accesses word addresses: `0x033, 0x03B, 0x033, 0x038, 0x033, 0x0CB, 0x03B`. Enter the hit rate as a fraction (e.g., `3/7`) or percentage rounded to 1 decimal place (`42.9%`).",
        "accepted": ["3/7", "42.9%", "42.9"],
        "normalize": "nospace",
        "solution": "Accesses: 0x033(M), 0x03B(M), 0x033(H), 0x038(M), 0x033(H), 0x0CB(M), 0x03B(H). 3 hits out of 7 = 3/7 = 42.9%.",
    },
]

CF_SHORT = [
    {
        "id": "cf-s1",
        "code": "S1",
        "category": "cf-short",
        "kind": "short",
        "difficulty": "Foundation",
        "marks": 3,
        "topic": "Signed Binary Representations",
        "source": "W11 Revision Slides 16-19",
        "title": "Why Two's Complement Over Sign-Magnitude?",
        "prompt": "Give two key advantages of two's complement representation over sign-and-magnitude and one's complement for representing signed integers in computers.",
        "rubric": [
            ["single zero", "one zero", "only one zero", "unique zero", "representation of zero", "no -0", "no negative zero"],
            ["same adder", "addition", "subtract", "hardware", "simpler arithmetic", "no special"],
        ],
        "solution": "1. Unique representation of zero (no separate +0 and -0, giving one extra negative value: -2^(N-1)).\n2. Addition and subtraction use the exact same binary adder hardware without inspecting sign bits or handling end-around carry.",
    },
    {
        "id": "cf-s2",
        "code": "S2",
        "category": "cf-short",
        "kind": "short",
        "difficulty": "Exam-style",
        "marks": 3,
        "topic": "Two's Complement Overflow",
        "source": "W6 Advanced Arithmetic / W11 Slide 47",
        "title": "Detecting Two's Complement Overflow",
        "prompt": "Explain when signed overflow occurs during two's complement addition of two N-bit numbers, and give one concrete 4-bit example.",
        "rubric": [
            ["same sign"],
            ["opposite sign", "different sign", "wrong sign", "sign bit"],
        ],
        "solution": "Overflow occurs when adding two operands of the SAME sign produces a result of the OPPOSITE sign (equivalently, carry-in to MSB differs from carry-out of MSB). Example (4-bit, range -8..7): 0101 (+5) + 0100 (+4) = 1001 (-7).",
    },
    {
        "id": "cf-s3",
        "code": "S3",
        "category": "cf-short",
        "kind": "short",
        "difficulty": "Exam-style",
        "marks": 3,
        "topic": "Sequential Circuit Analysis",
        "source": "W7 / W11 Revision Slide 48",
        "title": "State Table Dimensions",
        "prompt": "A synchronous sequential circuit has `k` flip-flops and `m` external inputs. How many rows are in its complete state table, and why?",
        "rubric": [
            ["2^(k+m)", "2^", "k+m", "k + m"],
            ["present state", "current state", "combination"],
        ],
        "solution": "There are 2^(k + m) rows, because the table must list every possible combination of the 2^k present states and the 2^m external input combinations.",
    },
    {
        "id": "cf-s4",
        "code": "S4",
        "category": "cf-short",
        "kind": "short",
        "difficulty": "Hard",
        "marks": 3,
        "topic": "Mealy vs Moore",
        "source": "W7 / W11 Revision Slide 48",
        "title": "Choosing Mealy vs Moore Diagrams",
        "prompt": "Explain the structural difference between a Mealy state diagram and a Moore state diagram, specifically stating where the output is drawn and how quickly each responds to an input change.",
        "rubric": [
            ["transition", "edge", "arc"],
            ["state", "node", "circle", "bubble"],
        ],
        "solution": "Moore: output depends only on the current state, so outputs are written INSIDE state circles and change only on clock edges.\nMealy: output depends on current state AND input, so outputs are written ON transition arcs (input/output) and can respond immediately within the same cycle.",
    },
    {
        "id": "cf-s5",
        "code": "S5",
        "category": "cf-short",
        "kind": "short",
        "difficulty": "Foundation",
        "marks": 3,
        "topic": "Fetch-Decode-Execute",
        "source": "W9 / W11 Revision Slides 41-42",
        "title": "Role of PC and ALU in Execution",
        "prompt": "Briefly describe the role of the Program Counter (PC) and the Arithmetic Logic Unit (ALU) during the Fetch-Decode-Execute cycle.",
        "rubric": [
            ["address", "next instruction"],
            ["arithmetic", "logic", "compute", "operate", "calculation"],
        ],
        "solution": "PC holds the memory address of the next instruction to be fetched (incremented or overwritten on jumps/branches).\nALU performs the arithmetic and bitwise logical operations decoded during the Execute phase.",
    },
    {
        "id": "cf-s6",
        "code": "S6",
        "category": "cf-short",
        "kind": "short",
        "difficulty": "Hard",
        "marks": 4,
        "topic": "Memory Hierarchy & Locality",
        "source": "W10 Memory Hierarchy / Sample Q3.3",
        "title": "Temporal vs Spatial Locality",
        "prompt": "Define temporal locality and spatial locality, and explain briefly how the cache memory hierarchy exploits both.",
        "rubric": [
            ["temporal", "recent", "again", "soon"],
            ["spatial", "near", "adjacent", "block", "line"],
        ],
        "solution": "Temporal locality: recently accessed items are likely to be accessed again soon (exploited by keeping recently used blocks in cache).\nSpatial locality: items located near a recently accessed address are likely to be accessed soon (exploited by fetching multi-word cache blocks/lines together).",
    },
]

CF_PAPER = [
    {
        "id": "cf-p1",
        "code": "P1",
        "category": "cf-paper",
        "kind": "paper",
        "difficulty": "Hard",
        "marks": 5,
        "topic": "IEEE 754 Floating Point",
        "source": "Sample Questions Weeks 6-10 Q1",
        "title": "Handwritten: Convert Hex Float to 32-bit IEEE 754",
        "prompt": "Work on paper: Convert `-1D.A0` (hex) into its 32-bit IEEE 754 single-precision floating-point representation. Show: (1) binary conversion, (2) scientific normalization, (3) sign bit, (4) biased exponent, (5) 23-bit fraction, and (6) final 8-digit hex word.",
        "solution": (
            "1) Binary: -1D.A0_16 = -(0001 1101 . 1010 0000)_2 = -11101.101_2\n"
            "2) Normalize: (-1)^1 × 1.1101101 × 2^4\n"
            "3) Sign bit: 1\n"
            "4) Biased exponent: 4 + 127 = 131 = 1000 0011_2\n"
            "5) Fraction (23 bits): 1101 1010 0000 0000 0000 000\n"
            "6) Combined 32-bit word:\n"
            "   1 10000011 11011010000000000000000\n"
            "   = 1100 0001 1110 1101 0000 0000 0000 0000\n"
            "   = C1ED 0000 (0xC1ED0000)"
        ),
    },
    {
        "id": "cf-p2",
        "code": "P2",
        "category": "cf-paper",
        "kind": "paper",
        "difficulty": "Hard",
        "marks": 5,
        "topic": "Sequential Circuit Analysis",
        "source": "Sample Questions Weeks 6-10 Q2",
        "title": "Handwritten: Negative-Edge JK-FF Timing Diagram",
        "prompt": "Work on paper: A negative-edge-triggered JK flip-flop starts with `Q = 0`. Over 6 falling clock edges, the inputs sampled just before each falling edge are: (1) J=1, K=0; (2) J=1, K=1; (3) J=0, K=0; (4) J=0, K=1; (5) J=1, K=1; (6) J=1, K=1. Draw the clock, J, K, and Q waveforms across all 6 cycles.",
        "solution": (
            "Initial state before edge 1: Q = 0\n"
            "Falling edge 1 (J=1, K=0 -> Set):    Q = 1\n"
            "Falling edge 2 (J=1, K=1 -> Toggle): Q = 0\n"
            "Falling edge 3 (J=0, K=0 -> Hold):   Q = 0\n"
            "Falling edge 4 (J=0, K=1 -> Reset):  Q = 0\n"
            "Falling edge 5 (J=1, K=1 -> Toggle): Q = 1\n"
            "Falling edge 6 (J=1, K=1 -> Toggle): Q = 0\n"
            "Verify that Q ONLY changes on falling clock edges (not on rising edges or mid-cycle)."
        ),
    },
    {
        "id": "cf-p3",
        "code": "P3",
        "category": "cf-paper",
        "kind": "paper",
        "difficulty": "Exam-style",
        "marks": 4,
        "topic": "Excitation Tables",
        "source": "W7 / W11 Revision Slide 48",
        "title": "Handwritten: Write Complete D, T, and JK Excitation Tables",
        "prompt": "Work on paper without notes: Write the complete excitation tables for a D flip-flop, a T flip-flop, and a JK flip-flop showing every transition (Q -> Q+ : 0->0, 0->1, 1->0, 1->1) and the required inputs (using `X` for don't-care).",
        "solution": (
            "Q -> Q+  |  D  |  T  |  J  K\n"
            "---------|-----|-----|-------\n"
            "0 -> 0   |  0  |  0  |  0  X\n"
            "0 -> 1   |  1  |  1  |  1  X\n"
            "1 -> 0   |  0  |  1  |  X  1\n"
            "1 -> 1   |  1  |  0  |  X  0"
        ),
    },
    {
        "id": "cf-p4",
        "code": "P4",
        "category": "cf-paper",
        "kind": "paper",
        "difficulty": "Boss",
        "marks": 10,
        "topic": "Sequential Circuit Design",
        "source": "Sample Questions Weeks 6-10 Q4",
        "title": "Handwritten: Mixed-FF 3-Bit Counter Design",
        "prompt": "Work on paper: Design a 3-bit synchronous counter using `Q2 = JK-FF`, `Q1 = T-FF`, and `Q0 = D-FF` that cycles through: `0 -> 2 -> 5 -> 1 -> 6 -> 4 -> 7 -> 3 -> 0`. Show: (1) full state transition table with J2, K2, T1, D0, (2) K-maps for all four FF inputs, and (3) simplified Boolean equations.",
        "solution": (
            "Present Q2Q1Q0 -> Next Q2+Q1+Q0+ | J2 K2 | T1 | D0\n"
            "000 (0) -> 010 (2) | 0 X | 1 | 0\n"
            "001 (1) -> 110 (6) | 1 X | 1 | 0\n"
            "010 (2) -> 101 (5) | 1 X | 1 | 1\n"
            "011 (3) -> 000 (0) | 0 X | 1 | 0\n"
            "100 (4) -> 111 (7) | X 0 | 1 | 1\n"
            "101 (5) -> 001 (1) | X 1 | 0 | 1\n"
            "110 (6) -> 100 (4) | X 0 | 1 | 0\n"
            "111 (7) -> 011 (3) | X 1 | 0 | 1\n"
            "Simplified K-map equations:\n"
            "  J2 = Q1 XOR Q0\n"
            "  K2 = Q0\n"
            "  T1 = Q2' + Q0' = (Q2 Q0)'\n"
            "  D0 = Q2 Q1' + Q1 Q0' (check your grouping against the 8 rows above!)"
        ),
    },
    {
        "id": "cf-p5",
        "code": "P5",
        "category": "cf-paper",
        "kind": "paper",
        "difficulty": "Boss",
        "marks": 8,
        "topic": "FSM Design (Mealy / Moore)",
        "source": "W8 Sequential Circuit Design / W11 Slide 49",
        "title": "Handwritten: Overlapping '101' Sequence Detector",
        "prompt": "Work on paper: Design a synchronous **Moore** machine that outputs `Z = 1` whenever the overlapping input sequence `101` has been received on serial input `X`. Show: (1) state diagram with labeled states (e.g., S0=reset, S1='1', S2='10', S3='101'), (2) state table with binary state assignment, and (3) next-state & output equations using D flip-flops.",
        "solution": (
            "States (Moore, Z inside state):\n"
            "  S0 (00, Z=0): X=0 -> S0, X=1 -> S1\n"
            "  S1 (01, Z=0): X=0 -> S2, X=1 -> S1\n"
            "  S2 (10, Z=0): X=0 -> S0, X=1 -> S3\n"
            "  S3 (11, Z=1): X=0 -> S2 (overlap '10'!), X=1 -> S1 (overlap '1'!)\n"
            "D-FF Next-state & output equations:\n"
            "  D1 = Q1 Q0' X + Q0 X'  (verify with K-map)\n"
            "  D0 = X\n"
            "  Z  = Q1 Q0"
        ),
    },
    {
        "id": "cf-p6",
        "code": "P6",
        "category": "cf-paper",
        "kind": "paper",
        "difficulty": "Boss",
        "marks": 8,
        "topic": "Cache Mapping & LRU Trace",
        "source": "W10 Memory Systems / Sample Q5",
        "title": "Handwritten: Direct-Mapped vs 2-Way Set-Associative (LRU)",
        "prompt": "Work on paper: A cache has **4 blocks total** (1 word/block). Trace the word address sequence: `0, 4, 0, 2, 0, 4, 2, 0` under (a) **direct-mapped** (`index = addr mod 4`) and (b) **2-way set-associative with LRU** (`set = addr mod 2`, 2 ways per set). Show the Hit/Miss for every access and compare the final hit rates.",
        "solution": (
            "(a) Direct-Mapped (4 sets, index = addr mod 4):\n"
            "    0->set0(M), 4->set0(M, evicts 0!), 0->set0(M, evicts 4!), 2->set2(M),\n"
            "    0->set0(H), 4->set0(M, evicts 0!), 2->set2(H), 0->set0(M)\n"
            "    Hits = 2/8 = 25%\n"
            "(b) 2-Way Set-Associative LRU (2 sets, set = addr mod 2):\n"
            "    0->s0[0](M), 4->s0[0,4](M), 0->s0[4,0](H), 2->s0[0,2](M, evicts LRU 4),\n"
            "    0->s0[2,0](H), 4->s0[0,4](M, evicts LRU 2), 2->s0[4,2](M, evicts LRU 0), 0->s0[2,0](M)\n"
            "    Hits = 2/8 = 25% (note how thrashing still occurs when 3 addresses {0,2,4} map to the same 2-way set!)."
        ),
    },
]

CF_QUESTIONS = CF_MCQ + CF_FILL + CF_SHORT + CF_PAPER
