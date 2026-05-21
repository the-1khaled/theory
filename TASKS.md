# Team Task Division — Turing Machine Simulator
**CSCI419 · Theory of Computation · Project 02**

The project is split into four parallel tasks, one per team member. Each task corresponds to **one Python file**, so members can develop independently without merge conflicts.

| File | Task | Owner | Lines (≈) |
| --- | --- | --- | --- |
| `tm_engine.py` | TM engine & execution logic | **Member 1** | 110 |
| `tm_presets.py` | Lecture examples, presets, theme | **Member 2** | 285 |
| `tm_builder_ui.py` | Left panel — Presets + Define-Machine tabs | **Member 3** | 380 |
| `tm_visualization.py` | Right panel — tape, state diagram, log | **Member 4** | 290 |
| `main.py` | App integration (shared / team-lead file) | All | 175 |

---

## Task 1 — TM Engine (`tm_engine.py`)
**Owner: Member 1**

### Responsibilities
1. Implement the formal definition from slide 10 of Lecture 9:
   `M = (Q, Σ, Γ, δ, q0, ◊, F)`
2. Build the `TuringMachine` class with constructor accepting all 7 components.
3. Implement step-by-step execution as a Python **generator** so the UI can step forwards/backwards.
4. Handle every halt scenario the lecture covers (slides 27–29):
   - Enter an accept state → **ACCEPTED**
   - Enter a reject state → **REJECTED**
   - No transition exists from current `(state, symbol)` → **HALT** (slide 27)
   - Step counter exceeds `max_steps` → **TIMEOUT** (slide 46 — infinite loop demo)
5. Pure Python: **no Tkinter import anywhere** so the engine is unit-testable.

### Definition of done
- Each of the 6 lecture examples runs correctly through the engine.
- Infinite-loop demo terminates at `max_steps` with status `rejected`.
- No reference to GUI, colours or fonts.

---

## Task 2 — Presets, Lecture Examples & Theme (`tm_presets.py`)
**Owner: Member 2**

### Responsibilities
1. Encode **every Turing machine from Lecture 9** into the `LECTURE_EXAMPLES` dict:

   | Key | From lecture |
   |---|---|
   | `📘 Lecture: Simple TM — accepts a*`            | Slides 31 – 36 |
   | `📘 Lecture: Infinite Loop Demo`                | Slides 41 – 46 |
   | `📘 Lecture: aⁿbⁿ  (Sipser-style, n ≥ 1)`        | Slides 56 – 73 |
   | `📘 Lecture: aⁿbⁿcⁿ  (n ≥ 1)`                   | Slide 74 (extension) |
   | `📘 Lecture: Equal 0s and 1s`                   | Slides 75 – 77 |
   | `📘 Lecture: w#w  (Sipser Fig 3.10)`            | Slides 82 – 85 |

2. Maintain `EXTRA_EXAMPLES` for fun extras (palindrome, binary increment, etc.).
3. Define the single source of truth for visual styling:
   - `THEME` — a colour dictionary
   - `FONT_*` constants
4. Write each example's description as one short paragraph the user can read in the preset card, including suggested ✓ / ✗ test inputs (matches the lecture's "Try" hints).

### Definition of done
- All 6 lecture machines are present, formatted identically.
- The colour palette is **light**: white cards, soft blue-grey background, dark slate text, sparing accents.
- No Tkinter import — purely data.

---

## Task 3 — Builder UI (`tm_builder_ui.py`)
**Owner: Member 3**

### Responsibilities
1. Provide the entire **left side** of the window as a `BuilderPanel` class.
2. Two tabs:
   - **Presets** — automatic cards for every preset in `tm_presets.py` plus user-saved presets.
   - **Define Machine** — Q, Σ, Γ, start state, accept state(s), reject state(s), transition rows, input string.
3. All control buttons live here:
   - ▶ Build & Run, ◀ Prev / Next ▶, ⚡ Auto Play, ■ Stop, ↺ Reset, ⭐ Save as Preset, ⬇ Export Log, ⬆/⬇ JSON.
4. **Validate** user input before building a machine; surface clear error messages.
5. The panel must be **testable in isolation** — it receives a callbacks dict from `main.py`, so it never imports `main`.

### Public API consumed by `main.py`
```python
panel = BuilderPanel(parent, callbacks)
panel.load_preset_data(preset_dict)
tm = panel.build_machine()        # returns TuringMachine or None
text = panel.get_input_string()   # returns str
```

### Definition of done
- All preset cards in the Presets tab actually load their machine when clicked.
- The user can build a custom TM from scratch and run it.
- Save as Preset and Import/Export JSON round-trip correctly.

---

## Task 4 — Visualisation (`tm_visualization.py`)
**Owner: Member 4**

### Responsibilities
1. Provide the entire **right side** of the window as a `RightPanel` class.
2. Render, in order from top to bottom:
   - **Status bar** with a coloured dot (grey / yellow / green / red) and a step counter.
   - **Tape strip** — a Tk Canvas drawing cells, the head pointer, position indices below each cell, and the ◊ symbol for blanks (matching the lecture's notation).
   - **Current transition** label — `STEP 7   δ(q1, 'b') → (q2, 'y', L)`.
   - **State diagram** — circular layout, double-ring for accept states, red ring for reject states, edge labels of the form `read/write,dir`. Highlight the active state.
   - **Execution log** — colour-coded (green = accept, red = reject, blue = header, slate = info), scrollable.

### Public API consumed by `main.py`
```python
right = RightPanel(parent)
right.attach_machine(tm)                          # draw the diagram
right.show_step(tape, head, state, status,
                msg, idx, total)                  # update every widget
right.reset_view()
right.log_line(text, tag)                         # tag ∈ {hdr, ok, err, info}
right.clear_log()
right.get_log_text()                              # for export
```

### Definition of done
- Tape redraws automatically when the window is resized.
- State diagram redraws when the window is resized.
- Active state visibly highlighted (amber ring during run, green if accepted, red if rejected).
- Log auto-scrolls to the latest entry.

---

## Shared file — `main.py`
**Owner: Team lead / shared**

Glues the four modules together:
- Creates the `App` (root window).
- Owns the runtime state (`tm`, `steps`, `step_idx`, `is_playing`, `speed_var`).
- Wires the callback dict that `BuilderPanel` consumes — when the user clicks a button on the left, `main.py` decides what to call on the right.
- Manages the autoplay thread and step navigation.

Anyone can edit `main.py` but only after pulling everyone's latest work.

---

## How to run
```
python main.py
```

Requires only Python 3 with `tkinter` (ships with the standard library).
