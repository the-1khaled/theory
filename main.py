"""
╔══════════════════════════════════════════════════════════════════╗
║   MAIN APPLICATION  —  integrates the 4 team modules             ║
║                                                                  ║
║   This is the entry point.  It wires together:                   ║
║       Task 1   tm_engine.py          —  TuringMachine            ║
║       Task 2   tm_presets.py         —  Examples + theme         ║
║       Task 3   tm_builder_ui.py      —  Left panel               ║
║       Task 4   tm_visualization.py   —  Right panel              ║
║                                                                  ║
║   Owner: Team lead / shared file                                 ║
║                                                                  ║
║   Run:    python main.py                                         ║
║   Needs:  Python 3.x with tkinter (standard library)             ║
╚══════════════════════════════════════════════════════════════════╝
"""

import time
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

from tm_presets       import (THEME as C, LECTURE_EXAMPLES, EXTRA_EXAMPLES,
                              FONT_UI, FONT_UI_SMALL, FONT_TITLE)
from tm_builder_ui    import BuilderPanel
from tm_visualization import RightPanel


# ════════════════════════════════════════════════════════════════════
#  APP
# ════════════════════════════════════════════════════════════════════
class App(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Turing Machine Simulator   ·   CSCI419")
        self.configure(bg=C["bg"])
        self.geometry("1500x920")
        self.minsize(1200, 800)

        # ── runtime state ──────────────────────────────────────────
        self.tm         = None     # current TuringMachine
        self.steps      = []       # list of yielded configurations
        self.step_idx   = 0
        self.is_playing = False
        self.speed_var  = tk.DoubleVar(value=0.40)

        # ── visual style for ttk widgets ───────────────────────────
        self._init_ttk_style()

        # ── header ─────────────────────────────────────────────────
        self._build_header()

        # ── body  (left = builder,  right = visualisation) ─────────
        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        # build right panel first so we can pass callbacks that touch it
        self.right = RightPanel(body)

        callbacks = {
            "on_run":        self._on_run,
            "on_prev":       self._on_prev,
            "on_next":       self._on_next,
            "on_autoplay":   self._on_autoplay,
            "on_stop":       self._on_stop,
            "on_reset":      self._on_reset,
            "on_export_log": self._on_export_log,
            "get_speed":     lambda: self.speed_var,
        }
        self.left = BuilderPanel(body, callbacks)

        # Pack: left (fixed 400 wide) then right (fills the rest)
        self.left.configure(width=400)
        self.left.pack_propagate(False)
        self.left.pack(side="left", fill="y", padx=(0, 12))
        self.right.pack(side="left", fill="both", expand=True)

        # ── load the first lecture example by default ─────────────
        first = next(iter(LECTURE_EXAMPLES.values()))
        self.left.load_preset_data(first)
        self.after(150, self.right.reset_view)

    # ╔══════════════════════════════════════════════════════════╗
    # ║  STYLE & HEADER                                          ║
    # ╚══════════════════════════════════════════════════════════╝

    def _init_ttk_style(self):
        import tkinter.ttk as ttk
        s = ttk.Style(self)
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass
        # Notebook (the tabs)
        s.configure("TNotebook", background=C["panel"], borderwidth=0)
        s.configure("TNotebook.Tab",
                    background=C["tab_in"], foreground=C["text2"],
                    padding=[16, 8],
                    font=("Segoe UI", 10, "bold"))
        s.map("TNotebook.Tab",
              background=[("selected", C["tab_act"])],
              foreground=[("selected", C["accent"])])
        # Scrollbars
        s.configure("TScrollbar",
                    background=C["border"],
                    troughcolor=C["panel"],
                    arrowcolor=C["accent"])
        # ttk combobox in case any sub-module uses it
        s.configure("TCombobox",
                    fieldbackground=C["bg2"], background=C["bg2"],
                    foreground=C["text"], arrowcolor=C["accent"])

    def _build_header(self):
        h = tk.Frame(self, bg=C["bg"])
        h.pack(fill="x", padx=14, pady=(10, 6))
        tk.Label(h, text="◈   Turing Machine Simulator",
                 font=FONT_TITLE, fg=C["accent"], bg=C["bg"]
                 ).pack(side="left")
        tk.Label(h,
                 text="CSCI419   ·   Theory of Computation   ·   Project 02",
                 font=FONT_UI_SMALL, fg=C["text3"], bg=C["bg"]
                 ).pack(side="left", padx=16, pady=(8, 0))

    # ╔══════════════════════════════════════════════════════════╗
    # ║  CALLBACKS FROM THE LEFT PANEL                           ║
    # ╚══════════════════════════════════════════════════════════╝

    def _on_run(self, tm, input_string):
        self._on_stop()
        self.tm        = tm
        self.steps     = list(tm.run(input_string))
        self.step_idx  = 0

        self.right.attach_machine(tm)
        self.right.clear_log()
        self.right.log_line(
            f"▶   Input: {input_string!r}   |   States: {len(tm.states)}"
            f"   |   Transitions: {len(tm.transitions)}\n", "hdr")

        self._show(0)

    def _on_prev(self):  self._show(self.step_idx - 1)
    def _on_next(self):  self._show(self.step_idx + 1)

    def _on_autoplay(self):
        if not self.steps:
            return
        self.is_playing = True

        def loop():
            while self.is_playing and self.step_idx < len(self.steps) - 1:
                self.after(0, self._on_next)
                time.sleep(self.speed_var.get())
            self.is_playing = False

        threading.Thread(target=loop, daemon=True).start()

    def _on_stop(self):
        self.is_playing = False

    def _on_reset(self):
        self._on_stop()
        if self.steps:
            self._show(0)

    def _on_export_log(self):
        fp = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text", "*.txt"), ("All", "*.*")],
            title="Export Execution Log")
        if fp:
            with open(fp, "w", encoding="utf-8") as f:
                f.write(self.right.get_log_text())
            messagebox.showinfo("Exported", f"Log saved to:\n{fp}")

    # ╔══════════════════════════════════════════════════════════╗
    # ║  STEP RENDERER                                           ║
    # ╚══════════════════════════════════════════════════════════╝

    def _show(self, idx):
        if not self.steps:
            return
        idx = max(0, min(idx, len(self.steps) - 1))
        self.step_idx = idx
        tape, head, state, status, msg = self.steps[idx]
        total = len(self.steps) - 1
        self.right.show_step(tape, head, state, status, msg, idx, total)
        tag = {"accepted": "ok", "rejected": "err"}.get(status, "info")
        self.right.log_line(f"[{idx:>4}]  {msg}\n", tag)


# ════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    App().mainloop()