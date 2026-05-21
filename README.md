# Turing Machine Simulator
**CSCI419 — Theory of Computation — Project 02**

A visual, interactive Turing Machine simulator built with Python + Tkinter. Includes every Turing machine that appears in Lecture 9.

## Run it

```bash
python main.py
```

That's all. Tkinter ships with Python, no `pip install` needed.

## What's inside the GUI

### Left side — *Presets* tab
Click any card to load the machine. The lecture machines are at the top, marked 📘:

- **Simple TM — accepts a\*** (slides 31–36)
- **Infinite Loop Demo** (slides 41–46) — try input `aba` to see the infinite loop
- **aⁿbⁿ — Sipser-style** (slides 56–73)
- **aⁿbⁿcⁿ** (extension from slide 74)
- **Equal 0s and 1s** (slides 75–77)
- **w#w — Sipser Fig 3.10** (slides 82–85)

Each card has a suggested input and ✓ / ✗ test strings.

### Left side — *Define Machine* tab
Build any TM from scratch:
- States (Q)
- Input alphabet (Σ)
- Tape alphabet (Γ, must include `_` for blank)
- Start state
- Accept state(s)
- Reject state(s) — optional
- Transition rows: `(from, read) → (to, write, L|R)`

Then type an input string and press **▶ BUILD & RUN**.

### Right side
- **Status bar** — coloured dot tells you at a glance: running (yellow) / accepted (green) / rejected (red).
- **Tape** — every cell is drawn as a box, blanks shown as ◊ (matching the lecture). The head is the amber cell with the ▼ marker.
- **Current transition** — exactly which δ rule fired this step.
- **State diagram** — every state is a circle; accepting states have a double ring; the active state lights up.
- **Execution log** — scrollable history of every step.

### Controls
| Button | What it does |
|---|---|
| ▶  BUILD & RUN | Compile the machine in the Define-Machine tab and start fresh |
| ◀ PREV / NEXT ▶ | Step through the execution one move at a time |
| ⚡ AUTO PLAY | Run automatically at the speed of the slider |
| ■ STOP | Pause auto-play |
| ↺ RESET | Go back to step 0 |
| ⭐ Save as Preset | Save your custom machine to the Presets tab |
| ⬆ / ⬇ JSON | Export or import a machine as JSON |

## File layout

```
turing_machine_project/
├── main.py                 ← entry point, integrates the 4 modules
├── tm_engine.py            ← Task 1  · the TuringMachine class
├── tm_presets.py           ← Task 2  · lecture examples + theme
├── tm_builder_ui.py        ← Task 3  · left panel UI
├── tm_visualization.py     ← Task 4  · right panel UI
├── TASKS.md                ← team task division
└── README.md
```

See **TASKS.md** for the team responsibility breakdown.

## Theme

The UI uses a light, minimal palette designed to be easy on the eye and clear for demos:

| | |
|---|---|
| Background | soft blue-grey `#eef2f7` |
| Cards / inputs | white `#ffffff` |
| Borders | subtle grey `#d1d9e6` |
| Primary accent | blue `#0369a1` |
| Accept | green `#15803d` |
| Reject | red `#b91c1c` |
| Head / running | amber `#a16207` |

All colours live in `tm_presets.py` under the `THEME` dict — change them in one place and the whole app re-themes.
