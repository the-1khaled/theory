"""
╔══════════════════════════════════════════════════════════════════╗
║   TASK 2 — PRESETS, LECTURE EXAMPLES & THEME                     ║
║   Owner: Member 2                                                ║
║                                                                  ║
║   Responsibilities                                               ║
║   ─────────────────                                              ║
║   • Built-in preset machines (general)                           ║
║   • LECTURE_EXAMPLES — every TM that appears in Lecture 9       ║
║   • THEME (colours & fonts) — single source of truth for look    ║
║   • This module has NO GUI dependency — pure data only.          ║
║                                                                  ║
║   Reference: CSCI419 Lecture 9                                   ║
╚══════════════════════════════════════════════════════════════════╝
"""

# ════════════════════════════════════════════════════════════════════
#  THEME  —  LIGHT, CLEAN, MINIMAL
# ════════════════════════════════════════════════════════════════════
#  All colours are defined here so the whole UI stays consistent.
#  Designed to be light, soft, and easy on the eye.

THEME = {
    # ── Backgrounds ────────────────────────────────────────────────
    "bg":         "#eef2f7",   # window background       (soft blue-grey)
    "bg2":        "#ffffff",   # card / input background (pure white)
    "panel":      "#ffffff",   # main panels
    "panel2":     "#f8fafc",   # subdued panels
    "tape_bg":    "#f8fafc",   # tape strip background
    "tab_act":    "#ffffff",   # selected tab
    "tab_in":     "#e2e8f0",   # unselected tab

    # ── Borders & dividers ─────────────────────────────────────────
    "border":     "#d1d9e6",
    "border2":    "#94a3b8",

    # ── Accents (used sparingly for emphasis) ──────────────────────
    "accent":     "#0369a1",   # primary blue   — buttons, headings
    "accent2":    "#7c3aed",   # secondary purple — section markers
    "green":      "#15803d",   # accept / success
    "red":        "#b91c1c",   # reject / error
    "yellow":     "#a16207",   # warning / running
    "yellow2":    "#fef3c7",   # light yellow highlight

    # ── Text ───────────────────────────────────────────────────────
    "text":       "#0f172a",   # primary text (very dark slate)
    "text2":      "#475569",   # secondary text
    "text3":      "#64748b",   # subtle / placeholder

    # ── Tape cells ─────────────────────────────────────────────────
    "head_fill":  "#fbbf24",   # tape head — bright amber
    "head_text":  "#0f172a",   # symbol shown under the head
    "head_ring":  "#d97706",   # head outline
    "cell":       "#dbeafe",   # filled tape cell (light blue)
    "cell_b":     "#f8fafc",   # blank tape cell
}

# ════════════════════════════════════════════════════════════════════
#  FONTS
# ════════════════════════════════════════════════════════════════════
FONT_MONO       = ("Consolas",   10)
FONT_MONO_BOLD  = ("Consolas",   10, "bold")
FONT_MONO_LARGE = ("Consolas",   14, "bold")
FONT_UI         = ("Segoe UI",   10)
FONT_UI_SMALL   = ("Segoe UI",    9)
FONT_UI_BOLD    = ("Segoe UI",   10, "bold")
FONT_TITLE      = ("Segoe UI",   18, "bold")
FONT_SECTION    = ("Segoe UI",    9, "bold")


# ════════════════════════════════════════════════════════════════════
#  LECTURE EXAMPLES
#  ────────────────────────────────────────────────────────────────
#  Every Turing machine that appears in Lecture 9 is encoded here.
#  The dictionary key is shown to the user; the value is the
#  preset payload consumed by `_load_preset_data` in the UI.
# ════════════════════════════════════════════════════════════════════

LECTURE_EXAMPLES = {

    # ─── slides 31–36 ───────────────────────────────────────────
    "📘 Lecture: Simple TM — accepts a*": {
        "desc": "Slides 31–36.  Accepts any string of only a's, rejects anything else.\n"
                "Try:  aaa ✓    (empty) ✓    aba ✗    b ✗",
        "states":     "q0, q1",
        "alphabet":   "a, b",
        "tape_alpha": "a, b, _",
        "start":  "q0",
        "accept": "q1",
        "reject": "",
        "input":  "aaa",
        "transitions": [
            ("q0", "a", "q0", "a", "R"),
            ("q0", "_", "q1", "_", "L"),
        ],
    },

    # ─── slides 41–46 ───────────────────────────────────────────
    "📘 Lecture: Infinite Loop Demo": {
        "desc": "Slides 41–46.  The b-transition writes b and moves LEFT, "
                "so 'aba' never halts.\nTry:  aaa ✓    aba ⟲ (infinite loop, "
                "stops at TIMEOUT)    a ✓",
        "states":     "q0, q1",
        "alphabet":   "a, b",
        "tape_alpha": "a, b, _",
        "start":  "q0",
        "accept": "q1",
        "reject": "",
        "input":  "aba",
        "transitions": [
            ("q0", "a", "q0", "a", "R"),
            ("q0", "b", "q0", "b", "L"),   # ← the trap that causes the loop
            ("q0", "_", "q1", "_", "L"),
        ],
    },

    # ─── slides 56–73 ───────────────────────────────────────────
    "📘 Lecture: aⁿbⁿ  (Sipser-style, n ≥ 1)": {
        "desc": "Slides 56–73.  Marks a's with X and b's with Y to match them.\n"
                "Try:  ab ✓    aabb ✓    aaabbb ✓    aabbb ✗    aaab ✗",
        "states":     "q0, q1, q2, q3, q4",
        "alphabet":   "a, b",
        "tape_alpha": "a, b, x, y, _",
        "start":  "q0",
        "accept": "q4",
        "reject": "",
        "input":  "aabb",
        "transitions": [
            # q0: find leftmost 'a', mark it with 'x'
            ("q0", "a", "q1", "x", "R"),
            ("q0", "y", "q3", "y", "R"),
            # q1: scan right past a's and y's to find a 'b'
            ("q1", "a", "q1", "a", "R"),
            ("q1", "y", "q1", "y", "R"),
            ("q1", "b", "q2", "y", "L"),
            # q2: scan left back to the most recent 'x'
            ("q2", "a", "q2", "a", "L"),
            ("q2", "y", "q2", "y", "L"),
            ("q2", "x", "q0", "x", "R"),
            # q3: verify the remainder is all y's (no extra b's)
            ("q3", "y", "q3", "y", "R"),
            ("q3", "_", "q4", "_", "L"),
        ],
    },

    # ─── slide 74 (extension of aⁿbⁿ) ───────────────────────────
    "📘 Lecture: aⁿbⁿcⁿ  (n ≥ 1)": {
        "desc": "Slide 74.  Extension of the previous machine to match a-b-c triples.\n"
                "Try:  abc ✓    aabbcc ✓    aaabbbccc ✓    aabbc ✗    abcc ✗",
        "states":     "q0, q1, q2, q3, q5, qA",
        "alphabet":   "a, b, c",
        "tape_alpha": "a, b, c, X, Y, Z, _",
        "start":  "q0",
        "accept": "qA",
        "reject": "",
        "input":  "aabbcc",
        "transitions": [
            # q0: find leftmost 'a'
            ("q0", "a", "q1", "X", "R"),
            ("q0", "Y", "q5", "Y", "R"),     # no more a's → verify rest
            # q1: scan right to find a 'b'
            ("q1", "a", "q1", "a", "R"),
            ("q1", "Y", "q1", "Y", "R"),
            ("q1", "b", "q2", "Y", "R"),
            # q2: scan right to find a 'c'
            ("q2", "b", "q2", "b", "R"),
            ("q2", "Z", "q2", "Z", "R"),
            ("q2", "c", "q3", "Z", "L"),
            # q3: scan left back to 'X'
            ("q3", "Z", "q3", "Z", "L"),
            ("q3", "Y", "q3", "Y", "L"),
            ("q3", "b", "q3", "b", "L"),
            ("q3", "a", "q3", "a", "L"),
            ("q3", "X", "q0", "X", "R"),
            # q5: verify the rest of the tape is only Y's and Z's
            ("q5", "Y", "q5", "Y", "R"),
            ("q5", "Z", "q5", "Z", "R"),
            ("q5", "_", "qA", "_", "L"),
        ],
    },

    # ─── slides 75–77 ───────────────────────────────────────────
    "📘 Lecture: Equal 0s and 1s": {
        "desc": "Slides 75–77.  Accepts strings with the same count of 0s and 1s.\n"
                "Try:  01 ✓    0011 ✓    0110 ✓    (empty) ✓    001 ✗    1110 ✗",
        "states":     "q0, q1, q2, q3, qA",
        "alphabet":   "0, 1",
        "tape_alpha": "0, 1, x, _",
        "start":  "q0",
        "accept": "qA",
        "reject": "",
        "input":  "0110",
        "transitions": [
            # q0: Find 0/1
            ("q0", "0", "q2", "x", "R"),
            ("q0", "1", "q1", "x", "R"),
            ("q0", "x", "q0", "x", "R"),
            ("q0", "_", "qA", "_", "R"),
            # q1: I crossed a 1 — go find a 0
            ("q1", "1", "q1", "1", "R"),
            ("q1", "x", "q1", "x", "R"),
            ("q1", "0", "q3", "x", "L"),
            # q2: I crossed a 0 — go find a 1
            ("q2", "0", "q2", "0", "R"),
            ("q2", "x", "q2", "x", "R"),
            ("q2", "1", "q3", "x", "L"),
            # q3: Go home (back to leftmost blank, then step right)
            ("q3", "0", "q3", "0", "L"),
            ("q3", "1", "q3", "1", "L"),
            ("q3", "x", "q3", "x", "L"),
            ("q3", "_", "q0", "_", "R"),
        ],
    },

    # ─── slides 82–85  (Sipser Fig 3.10) ────────────────────────
    "📘 Lecture: w#w  (Sipser Fig 3.10)": {
        "desc": "Slides 82–85.  Accepts { w#w | w ∈ {0,1}* } — string repeated either side of '#'.\n"
                "Try:  01#01 ✓    10#10 ✓    011#011 ✓    01#10 ✗    01#0 ✗",
        "states":     "q1, q2, q3, q4, q5, q6, q7, q8, qA",
        "alphabet":   "0, 1, #",
        "tape_alpha": "0, 1, #, x, _",
        "start":  "q1",
        "accept": "qA",
        "reject": "",
        "input":  "01#01",
        "transitions": [
            # q1: read a symbol on the left, remember whether it was 0 or 1
            ("q1", "0", "q2", "x", "R"),
            ("q1", "1", "q3", "x", "R"),
            ("q1", "#", "q8", "#", "R"),       # all symbols matched
            # q2: scan right to the '#' (we owe a 0 on the right)
            ("q2", "0", "q2", "0", "R"),
            ("q2", "1", "q2", "1", "R"),
            ("q2", "#", "q4", "#", "R"),
            # q3: scan right to the '#' (we owe a 1 on the right)
            ("q3", "0", "q3", "0", "R"),
            ("q3", "1", "q3", "1", "R"),
            ("q3", "#", "q5", "#", "R"),
            # q4: must match a '0' on the right side
            ("q4", "x", "q4", "x", "R"),
            ("q4", "0", "q6", "x", "L"),
            # q5: must match a '1' on the right side
            ("q5", "x", "q5", "x", "R"),
            ("q5", "1", "q6", "x", "L"),
            # q6: rewind back across the '#'
            ("q6", "0", "q6", "0", "L"),
            ("q6", "1", "q6", "1", "L"),
            ("q6", "x", "q6", "x", "L"),
            ("q6", "#", "q7", "#", "L"),
            # q7: continue rewinding to first unmarked symbol
            ("q7", "0", "q7", "0", "L"),
            ("q7", "1", "q7", "1", "L"),
            ("q7", "x", "q1", "x", "R"),
            # q8: verify everything to the right of '#' has been crossed off
            ("q8", "x", "q8", "x", "R"),
            ("q8", "_", "qA", "_", "R"),
        ],
    },
}


# ════════════════════════════════════════════════════════════════════
#  EXTRA EXAMPLES  (Not from the lecture — fun extras for students)
# ════════════════════════════════════════════════════════════════════

EXTRA_EXAMPLES = {

    "Palindrome over {a, b}": {
        "desc": "Accepts palindromes.  Try:  abba ✓   aba ✓   abab ✗   ab ✗",
        "states":     "q0, q1, q2, q3, q4, q5, qA, qR",
        "alphabet":   "a, b",
        "tape_alpha": "a, b, X, _",
        "start":  "q0",
        "accept": "qA",
        "reject": "qR",
        "input":  "abba",
        "transitions": [
            ("q0","_","qA","_","R"), ("q0","X","q0","X","R"),
            ("q0","a","q1","X","R"), ("q0","b","q2","X","R"),
            ("q1","a","q1","a","R"), ("q1","b","q1","b","R"),
            ("q1","X","q1","X","R"), ("q1","_","q3","_","L"),
            ("q2","a","q2","a","R"), ("q2","b","q2","b","R"),
            ("q2","X","q2","X","R"), ("q2","_","q4","_","L"),
            ("q3","a","q5","X","L"), ("q3","X","q3","X","L"),
            ("q3","b","qR","b","L"), ("q3","_","qA","_","R"),
            ("q4","b","q5","X","L"), ("q4","X","q4","X","L"),
            ("q4","a","qR","a","L"), ("q4","_","qA","_","R"),
            ("q5","a","q5","a","L"), ("q5","b","q5","b","L"),
            ("q5","X","q0","X","R"),
        ],
    },

    "Binary Increment  (+1)": {
        "desc": "Adds 1 to a binary number.  Try:  1011 → 1100    111 → 1000    0 → 1",
        "states":     "q0, q1, qA",
        "alphabet":   "0, 1",
        "tape_alpha": "0, 1, _",
        "start":  "q0",
        "accept": "qA",
        "reject": "",
        "input":  "1011",
        "transitions": [
            ("q0","0","q0","0","R"), ("q0","1","q0","1","R"),
            ("q0","_","q1","_","L"),
            ("q1","1","q1","0","L"), ("q1","0","qA","1","R"),
            ("q1","_","qA","1","R"),
        ],
    },

    "Unary Addition  (a + b)": {
        "desc": "Adds two unary numbers.  Try:  aaa+aa → aaaaa    a+a → aa",
        "states":     "q0, q1, qA",
        "alphabet":   "a, +",
        "tape_alpha": "a, +, _",
        "start":  "q0",
        "accept": "qA",
        "reject": "",
        "input":  "aaa+aa",
        "transitions": [
            ("q0","a","q0","a","R"), ("q0","+","q0","a","R"),
            ("q0","_","q1","_","L"),
            ("q1","a","qA","_","R"), ("q1","_","qA","_","R"),
        ],
    },

    "Replace 0s with 1s": {
        "desc": "Rewrites every 0 as 1.  Try:  0010 → 1111    001 → 111",
        "states":     "q0, qA",
        "alphabet":   "0, 1",
        "tape_alpha": "0, 1, _",
        "start":  "q0",
        "accept": "qA",
        "reject": "",
        "input":  "0010",
        "transitions": [
            ("q0","0","q0","1","R"),
            ("q0","1","q0","1","R"),
            ("q0","_","qA","_","R"),
        ],
    },
}