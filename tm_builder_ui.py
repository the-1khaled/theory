"""
╔══════════════════════════════════════════════════════════════════╗
║   TASK 3 — MACHINE BUILDER  &  PRESET PICKER  UI                ║
║   Owner: Member 3                                                ║
║                                                                  ║
║   Responsibilities                                               ║
║   ─────────────────                                              ║
║   • Build the left-hand side of the window: two tabs             ║
║       Tab A — Presets         (lecture + extras + user-saved)    ║
║       Tab B — Define Machine  (Q, Σ, Γ, δ, start/accept/reject)  ║
║   • Validate the user's input and assemble a TuringMachine       ║
║   • Save / Load custom presets, Import / Export JSON             ║
║                                                                  ║
║   Public API exposed to main.py                                  ║
║   ─────────────────────────────                                  ║
║       BuilderPanel(parent, callbacks)                            ║
║       .load_preset_data(data)                                    ║
║       .build_machine()    →  TuringMachine or None               ║
║       .get_input_string() →  str                                 ║
╚══════════════════════════════════════════════════════════════════╝
"""

import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog

from tm_engine  import TuringMachine
from tm_presets import (THEME as C, LECTURE_EXAMPLES, EXTRA_EXAMPLES,
                        FONT_MONO, FONT_MONO_BOLD, FONT_MONO_LARGE,
                        FONT_UI, FONT_UI_SMALL, FONT_UI_BOLD,
                        FONT_SECTION)


class BuilderPanel(tk.Frame):
    """The whole left side of the window — presets tab + define-machine tab."""

    def __init__(self, parent, callbacks):
        """
        callbacks is a dict with keys:
            on_run(tm, input_string)   — user clicked  ▶ BUILD & RUN
            on_prev()                  — user clicked  ◀ PREV
            on_next()                  — user clicked  NEXT ▶
            on_autoplay()              — user clicked  ⚡ AUTO PLAY
            on_stop()                  — user clicked  ■ STOP
            on_reset()                 — user clicked  ↺ RESET
            on_export_log()            — user clicked  Export Log
            get_speed()                — returns DoubleVar for the speed slider
        """
        super().__init__(parent, bg=C["panel"],
                         highlightbackground=C["border"], highlightthickness=1)
        self.callbacks      = callbacks
        self.user_presets   = {}     # name → preset dict
        self._rows          = []     # transition rows

        # The main notebook with two tabs
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True)

        self.tab_presets = tk.Frame(self.nb, bg=C["panel"])
        self.tab_custom  = tk.Frame(self.nb, bg=C["panel"])
        self.nb.add(self.tab_presets, text="  📋  Presets  ")
        self.nb.add(self.tab_custom,  text="  ✏️   Define Machine  ")

        self._build_presets_tab(self.tab_presets)
        self._build_custom_tab (self.tab_custom)

    # ╔══════════════════════════════════════════════════════════╗
    # ║  PUBLIC METHODS                                          ║
    # ╚══════════════════════════════════════════════════════════╝

    def load_preset_data(self, data):
        """Populate the Define-Machine tab fields from a preset dict."""
        self.nb.select(self.tab_custom)

        def _set(entry, val):
            entry.delete(0, "end")
            entry.insert(0, val)
            entry.configure(fg=C["text"])

        _set(self.e_states, data.get("states",     ""))
        _set(self.e_alpha,  data.get("alphabet",   ""))
        _set(self.e_talpha, data.get("tape_alpha", ""))
        _set(self.e_start,  data.get("start",      ""))
        _set(self.e_accept, data.get("accept",     ""))
        _set(self.e_reject, data.get("reject",     ""))
        _set(self.e_input,  data.get("input",      ""))

        self._clear_rows()
        for t in data.get("transitions", []):
            if len(t) == 5:
                self._add_row(*t)

    def build_machine(self):
        """Validate fields and return a TuringMachine, or None on error."""
        def csv(s): return [x.strip() for x in s.split(",") if x.strip()]
        try:
            states  = csv(self._get(self.e_states))
            alpha   = csv(self._get(self.e_alpha))
            talpha  = csv(self._get(self.e_talpha))
            start   = self._get(self.e_start)
            accept  = csv(self._get(self.e_accept))
            reject  = csv(self._get(self.e_reject))

            if not states:
                raise ValueError("States list is empty.\nFill in the States (Q) field.")
            if not start:
                raise ValueError("Start state is empty.\nFill in the Start State field.")
            if start not in states:
                raise ValueError(f"Start state '{start}' is not in the States list.")
            if not accept:
                raise ValueError("Accept state(s) field is empty.")

            trans, errs = self._collect_transitions()
            if errs:
                raise ValueError("Transition errors:\n" + "\n".join(errs))
            if not trans:
                raise ValueError("No transitions defined.\n"
                                 "Add at least one row to the Transition Function table.")

            return TuringMachine(states, alpha, talpha, trans, start, accept, reject)
        except Exception as ex:
            messagebox.showerror("Build Error", str(ex))
            return None

    def get_input_string(self):
        return self._get(self.e_input)

    # ╔══════════════════════════════════════════════════════════╗
    # ║  TAB A  —  PRESETS                                       ║
    # ╚══════════════════════════════════════════════════════════╝

    def _build_presets_tab(self, parent):
        _, inn = self._scrollframe(parent)

        # ── Lecture examples (highlighted, blue tint) ─────────────
        self._section(inn, "📘  FROM THE LECTURE", C["accent"])
        for name, data in LECTURE_EXAMPLES.items():
            self._preset_card(inn, name, data, highlight=True)

        # ── General extras ────────────────────────────────────────
        self._section(inn, "✨  EXTRA EXAMPLES", C["accent2"])
        for name, data in EXTRA_EXAMPLES.items():
            self._preset_card(inn, name, data, highlight=False)

        # ── User-saved presets ────────────────────────────────────
        self._section(inn, "⭐  YOUR SAVED PRESETS", C["yellow"])
        self.user_preset_frame = tk.Frame(inn, bg=C["panel"])
        self.user_preset_frame.pack(fill="x", padx=12)
        self._refresh_user_presets()

    def _preset_card(self, parent, name, data, highlight=False):
        border_col = C["accent"] if highlight else C["border"]
        card = tk.Frame(parent, bg=C["bg2"],
                        highlightbackground=border_col, highlightthickness=1)
        card.pack(fill="x", padx=12, pady=4)

        tk.Label(card, text=name, font=FONT_UI_BOLD, fg=C["accent"],
                 bg=C["bg2"], anchor="w").pack(fill="x", padx=10, pady=(8, 2))

        tk.Label(card, text=data["desc"], font=FONT_UI_SMALL, fg=C["text2"],
                 bg=C["bg2"], wraplength=340, justify="left", anchor="w"
                 ).pack(fill="x", padx=10, pady=(0, 6))

        btn = tk.Button(card, text="▶  Load this machine",
                        command=lambda d=data: self.load_preset_data(d),
                        bg=C["accent"], fg="white", relief="flat",
                        font=FONT_UI_BOLD, activebackground=C["accent2"],
                        activeforeground="white", cursor="hand2", pady=5)
        btn.pack(fill="x", padx=10, pady=(0, 8))

    # ╔══════════════════════════════════════════════════════════╗
    # ║  TAB B  —  DEFINE MACHINE                                ║
    # ╚══════════════════════════════════════════════════════════╝

    def _build_custom_tab(self, parent):
        _, inn = self._scrollframe(parent)

        # ── Help banner ───────────────────────────────────────────
        banner = tk.Frame(inn, bg=C["yellow2"],
                          highlightbackground=C["yellow"], highlightthickness=1)
        banner.pack(fill="x", padx=12, pady=(10, 6))
        tk.Label(banner,
                 text=("  Fill in the fields to define ANY Turing Machine.\n"
                       "  Then type an input string and press  ▶ BUILD & RUN."),
                 font=FONT_UI_SMALL, fg=C["text"], bg=C["yellow2"],
                 justify="left", anchor="w").pack(fill="x", padx=8, pady=8)

        # ── Machine definition fields ─────────────────────────────
        self._section(inn, "STATES   Q")
        self.e_states = self._entry(inn, "e.g.   q0, q1, q2, qAccept")

        self._section(inn, "INPUT ALPHABET   Σ")
        self.e_alpha  = self._entry(inn, "e.g.   a, b     or     0, 1")

        self._section(inn, "TAPE ALPHABET   Γ   (include all symbols + blank _)")
        self.e_talpha = self._entry(inn, "e.g.   a, b, X, Y, _")

        # Start + Accept side-by-side
        row = tk.Frame(inn, bg=C["panel"])
        row.pack(fill="x", padx=12, pady=(8, 0))

        lf = tk.Frame(row, bg=C["panel"])
        lf.pack(side="left", expand=True, fill="x", padx=(0, 6))
        tk.Label(lf, text="START STATE   q₀", font=FONT_SECTION,
                 fg=C["text2"], bg=C["panel"], anchor="w").pack(fill="x")
        self.e_start = self._entry(lf, "e.g.  q0", pad=0)

        rf = tk.Frame(row, bg=C["panel"])
        rf.pack(side="left", expand=True, fill="x")
        tk.Label(rf, text="ACCEPT STATE(S)", font=FONT_SECTION,
                 fg=C["text2"], bg=C["panel"], anchor="w").pack(fill="x")
        self.e_accept = self._entry(rf, "e.g.  qAccept", pad=0)

        tk.Label(inn, text="REJECT STATE(S)   (optional)",
                 font=FONT_SECTION, fg=C["text2"], bg=C["panel"], anchor="w"
                 ).pack(fill="x", padx=12, pady=(8, 0))
        self.e_reject = self._entry(inn, "leave blank if none")

        # ── Transition table ──────────────────────────────────────
        self._section(inn,
                      "TRANSITION FUNCTION   δ(state, read) → (new state, write, direction)")
        tk.Label(inn, text="  direction = L (move left)  or  R (move right)",
                 font=FONT_UI_SMALL, fg=C["text3"], bg=C["panel"], anchor="w"
                 ).pack(fill="x", padx=12, pady=(0, 6))

        # column headers
        hf = tk.Frame(inn, bg=C["panel2"])
        hf.pack(fill="x", padx=12, pady=(0, 2))
        for h, w in [("From state", 10), ("Read", 6), ("→  New state", 10),
                     ("Write", 6), ("Dir", 5), (" ", 2)]:
            tk.Label(hf, text=h, font=FONT_UI_SMALL, fg=C["accent"],
                     bg=C["panel2"], width=w, anchor="center"
                     ).pack(side="left", padx=2, pady=6)

        # scrollable rows
        tf = tk.Frame(inn, bg=C["panel"])
        tf.pack(fill="x", padx=12)
        self._tc = tk.Canvas(tf, bg=C["panel"], highlightthickness=0, height=220)
        sb = ttk.Scrollbar(tf, orient="vertical", command=self._tc.yview)
        self._tc.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._tc.pack(side="left", fill="both", expand=True)
        self._ti = tk.Frame(self._tc, bg=C["panel"])
        self._tc.create_window((0, 0), window=self._ti, anchor="nw")
        self._ti.bind("<Configure>",
                      lambda e: self._tc.configure(scrollregion=self._tc.bbox("all")))

        # row management buttons
        br = tk.Frame(inn, bg=C["panel"])
        br.pack(fill="x", padx=12, pady=8)
        self._btn(br, "＋  Add Row",    self._add_row,    C["accent"]
                  ).pack(side="left")
        self._btn(br, "✕  Clear All",   self._clear_rows, C["red"], small=True
                  ).pack(side="left", padx=8)
        self._btn(br, "⬇  Import JSON", self._import_tm,  C["text3"], small=True
                  ).pack(side="right")
        self._btn(br, "⬆  Export JSON", self._export_tm,  C["text3"], small=True
                  ).pack(side="right", padx=6)

        # ── Input string ──────────────────────────────────────────
        self._section(inn, "INPUT STRING")
        self.e_input = tk.Entry(inn, bg=C["bg2"], fg=C["yellow"],
                                insertbackground=C["accent"], relief="flat",
                                font=FONT_MONO_LARGE,
                                highlightbackground=C["accent"],
                                highlightthickness=2)
        self.e_input.pack(fill="x", padx=12, pady=(0, 6))

        # ── BIG  RUN  button ──────────────────────────────────────
        self._section(inn, "RUN")
        self._btn(inn, "▶   BUILD  &  RUN", self._on_run,
                  C["green"], big=True).pack(fill="x", padx=12, pady=4)

        # navigation buttons
        nav = tk.Frame(inn, bg=C["panel"])
        nav.pack(fill="x", padx=12, pady=3)
        self._btn(nav, "◀  PREV", self.callbacks["on_prev"], C["accent2"]
                  ).pack(side="left", expand=True, fill="x", padx=(0, 3))
        self._btn(nav, "NEXT  ▶", self.callbacks["on_next"], C["accent"]
                  ).pack(side="left", expand=True, fill="x")

        # autoplay / stop
        ap = tk.Frame(inn, bg=C["panel"])
        ap.pack(fill="x", padx=12, pady=3)
        self._btn(ap, "⚡  AUTO PLAY", self.callbacks["on_autoplay"], C["yellow"]
                  ).pack(side="left", expand=True, fill="x", padx=(0, 3))
        self._btn(ap, "■   STOP",     self.callbacks["on_stop"],     C["red"]
                  ).pack(side="left", expand=True, fill="x")

        # reset / save
        rs = tk.Frame(inn, bg=C["panel"])
        rs.pack(fill="x", padx=12, pady=3)
        self._btn(rs, "↺  RESET",          self.callbacks["on_reset"], C["text3"]
                  ).pack(side="left", expand=True, fill="x", padx=(0, 3))
        self._btn(rs, "⭐  Save as Preset", self._save_preset, C["accent2"]
                  ).pack(side="left", expand=True, fill="x")

        # speed slider
        sf = tk.Frame(inn, bg=C["panel"])
        sf.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(sf, text="Fast", font=FONT_UI_SMALL, fg=C["text3"],
                 bg=C["panel"]).pack(side="left")
        tk.Scale(sf, from_=0.05, to=1.5, orient="horizontal",
                 variable=self.callbacks["get_speed"](), resolution=0.05,
                 bg=C["panel"], fg=C["text2"], troughcolor=C["bg"],
                 highlightthickness=0, showvalue=False
                 ).pack(side="left", fill="x", expand=True, padx=8)
        tk.Label(sf, text="Slow", font=FONT_UI_SMALL, fg=C["text3"],
                 bg=C["panel"]).pack(side="left")

        tk.Frame(inn, bg=C["border"], height=1).pack(fill="x", padx=12, pady=8)
        self._btn(inn, "⬇  Export Execution Log",
                  self.callbacks["on_export_log"], C["accent2"], small=True
                  ).pack(fill="x", padx=12, pady=(0, 14))

    # ╔══════════════════════════════════════════════════════════╗
    # ║  TRANSITION ROWS                                         ║
    # ╚══════════════════════════════════════════════════════════╝

    def _add_row(self, fs="", rd="", ts="", wr="", dr="R"):
        rf = tk.Frame(self._ti, bg=C["panel"])
        rf.pack(fill="x", pady=2)
        entries = []
        hints = ["q0", "a", "q1", "b", "R"]
        widths = [10, 6, 10, 6, 5]
        for val, w, hint in zip([fs, rd, ts, wr, dr], widths, hints):
            e = tk.Entry(rf, bg=C["bg2"], fg=C["text"],
                         insertbackground=C["accent"], relief="flat",
                         font=FONT_MONO, width=w,
                         highlightbackground=C["border"], highlightthickness=1)
            if val:
                e.insert(0, val)
            else:
                e.insert(0, hint)
                e.configure(fg=C["text3"])

                def fi(ev, en=e, h=hint):
                    if en.get() == h:
                        en.delete(0, "end")
                        en.configure(fg=C["text"])
                def fo(ev, en=e, h=hint):
                    if not en.get():
                        en.insert(0, h)
                        en.configure(fg=C["text3"])
                e.bind("<FocusIn>",  fi)
                e.bind("<FocusOut>", fo)
                e._ph = hint
            e.pack(side="left", padx=3)
            entries.append(e)

        idx = len(self._rows)
        db = tk.Button(rf, text="✕", fg=C["red"], bg=C["panel"],
                       relief="flat", font=FONT_UI_BOLD, cursor="hand2",
                       command=lambda i=idx: self._del_row(i))
        db.pack(side="left", padx=4)

        self._rows.append({"entries": entries, "frame": rf, "alive": True})
        self._tc.configure(scrollregion=self._tc.bbox("all"))
        self.nb.select(self.tab_custom)

    def _del_row(self, idx):
        if idx < len(self._rows) and self._rows[idx]["alive"]:
            self._rows[idx]["frame"].destroy()
            self._rows[idx]["alive"] = False
        self._tc.configure(scrollregion=self._tc.bbox("all"))

    def _clear_rows(self):
        for r in self._rows:
            if r["alive"]:
                r["frame"].destroy()
        self._rows = []

    def _collect_transitions(self):
        trans, errs = {}, []
        for i, row in enumerate(self._rows):
            if not row["alive"]:
                continue
            vals = [self._get(e) for e in row["entries"]]
            fs, rd, ts, wr, dr = vals
            if not any([fs, rd, ts, wr, dr]):
                continue
            if not all([fs, rd, ts, wr]):
                errs.append(f"Row {i+1}: incomplete — "
                            f"From={fs!r} Read={rd!r} To={ts!r} Write={wr!r}")
                continue
            dr = dr.upper()
            if dr not in ("L", "R"):
                errs.append(f"Row {i+1}: direction must be L or R, got {dr!r}")
                continue
            trans[(fs, rd)] = (ts, wr, dr)
        return trans, errs

    # ╔══════════════════════════════════════════════════════════╗
    # ║  SAVE / LOAD                                             ║
    # ╚══════════════════════════════════════════════════════════╝

    def _on_run(self):
        tm = self.build_machine()
        if tm is None:
            return
        self.callbacks["on_run"](tm, self.get_input_string())

    def _save_preset(self):
        trans, errs = self._collect_transitions()
        if errs:
            messagebox.showerror("Error",
                                 "Fix transition errors first:\n" + "\n".join(errs))
            return
        name = simpledialog.askstring("Save Preset",
                                      "Enter a name for this preset:",
                                      parent=self)
        if not name:
            return

        data = {
            "desc":        f"User preset: {name}",
            "states":      self._get(self.e_states),
            "alphabet":    self._get(self.e_alpha),
            "tape_alpha":  self._get(self.e_talpha),
            "start":       self._get(self.e_start),
            "accept":      self._get(self.e_accept),
            "reject":      self._get(self.e_reject),
            "input":       self._get(self.e_input),
            "transitions": [(fs, rd, ts, wr, dr)
                            for (fs, rd), (ts, wr, dr) in trans.items()],
        }
        self.user_presets[name] = data
        self._refresh_user_presets()
        messagebox.showinfo("Saved",
                            f"Preset  '{name}'  saved!\n"
                            "Find it under the  📋 Presets  tab.")

    def _refresh_user_presets(self):
        for w in self.user_preset_frame.winfo_children():
            w.destroy()
        if not self.user_presets:
            tk.Label(self.user_preset_frame,
                     text="No saved presets yet.\n"
                          "Define a machine and click  ⭐ Save as Preset",
                     font=FONT_UI_SMALL, fg=C["text3"], bg=C["panel"],
                     wraplength=340, justify="left").pack(fill="x", pady=8)
            return
        for name, data in self.user_presets.items():
            f = tk.Frame(self.user_preset_frame, bg=C["bg2"],
                         highlightbackground=C["yellow"], highlightthickness=1)
            f.pack(fill="x", pady=4)
            tk.Label(f, text=f"⭐  {name}", font=FONT_UI_BOLD,
                     fg=C["text"], bg=C["bg2"], anchor="w"
                     ).pack(fill="x", padx=10, pady=(6, 2))
            br = tk.Frame(f, bg=C["bg2"])
            br.pack(fill="x", padx=10, pady=(0, 6))
            self._btn(br, "▶  Load",
                      lambda d=data: self.load_preset_data(d),
                      C["accent"]).pack(side="left")
            self._btn(br, "✕  Delete",
                      lambda n=name: self._del_user_preset(n),
                      C["red"], small=True).pack(side="right")

    def _del_user_preset(self, name):
        if messagebox.askyesno("Delete", f"Delete preset '{name}'?"):
            self.user_presets.pop(name, None)
            self._refresh_user_presets()

    def _export_tm(self):
        trans, _ = self._collect_transitions()
        data = {
            "states":      self._get(self.e_states),
            "alphabet":    self._get(self.e_alpha),
            "tape_alpha":  self._get(self.e_talpha),
            "start":       self._get(self.e_start),
            "accept":      self._get(self.e_accept),
            "reject":      self._get(self.e_reject),
            "input":       self._get(self.e_input),
            "transitions": [{"from": fs, "read": rd,
                             "to": ts, "write": wr, "dir": dr}
                            for (fs, rd), (ts, wr, dr) in trans.items()],
        }
        fp = filedialog.asksaveasfilename(defaultextension=".json",
                                          filetypes=[("JSON", "*.json"),
                                                     ("All", "*.*")],
                                          title="Export Machine")
        if fp:
            with open(fp, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            messagebox.showinfo("Exported", f"Machine saved to:\n{fp}")

    def _import_tm(self):
        fp = filedialog.askopenfilename(filetypes=[("JSON", "*.json"),
                                                   ("All", "*.*")],
                                        title="Import Machine")
        if not fp:
            return
        try:
            with open(fp, encoding="utf-8") as f:
                data = json.load(f)
            data["transitions"] = [(t["from"], t["read"], t["to"],
                                    t["write"], t["dir"])
                                   for t in data.get("transitions", [])]
            self.load_preset_data(data)
            messagebox.showinfo("Imported", f"Machine loaded from:\n{fp}")
        except Exception as ex:
            messagebox.showerror("Import Error", str(ex))

    # ╔══════════════════════════════════════════════════════════╗
    # ║  HELPERS — small widgets                                 ║
    # ╚══════════════════════════════════════════════════════════╝

    def _scrollframe(self, parent):
        sc = tk.Canvas(parent, bg=C["panel"], highlightthickness=0)
        sb = ttk.Scrollbar(parent, orient="vertical", command=sc.yview)
        sc.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        sc.pack(side="left", fill="both", expand=True)
        inn = tk.Frame(sc, bg=C["panel"])
        wid = sc.create_window((0, 0), window=inn, anchor="nw")
        inn.bind("<Configure>",
                 lambda e: (sc.configure(scrollregion=sc.bbox("all")),
                            sc.itemconfig(wid, width=sc.winfo_width())))
        sc.bind("<Configure>",
                lambda e: sc.itemconfig(wid, width=e.width))
        def mw(e): sc.yview_scroll(int(-1 * (e.delta / 120)), "units")
        inn.bind("<MouseWheel>", mw)
        sc.bind("<MouseWheel>", mw)
        return sc, inn

    def _section(self, parent, text, color=None):
        color = color or C["accent"]
        f = tk.Frame(parent, bg=C["panel"])
        f.pack(fill="x", padx=12, pady=(14, 4))
        tk.Label(f, text=text, font=FONT_SECTION, fg=color, bg=C["panel"]
                 ).pack(side="left")
        tk.Frame(f, bg=C["border"], height=1
                 ).pack(side="left", fill="x", expand=True, padx=8)

    def _entry(self, parent, placeholder="", pad=12):
        e = tk.Entry(parent, bg=C["bg2"], fg=C["text"],
                     insertbackground=C["accent"], relief="flat",
                     font=FONT_MONO,
                     highlightbackground=C["border"], highlightthickness=1)
        e.pack(fill="x", padx=pad, pady=(0, 4))
        if placeholder:
            e.insert(0, placeholder)
            e.configure(fg=C["text3"])

            def fi(ev, en=e, ph=placeholder):
                if en.get() == ph:
                    en.delete(0, "end")
                    en.configure(fg=C["text"])
            def fo(ev, en=e, ph=placeholder):
                if not en.get():
                    en.insert(0, ph)
                    en.configure(fg=C["text3"])
            e.bind("<FocusIn>",  fi)
            e.bind("<FocusOut>", fo)
            e._ph = placeholder
        else:
            e._ph = ""
        return e

    def _get(self, entry):
        """Return entry value, or empty string if it still shows the placeholder."""
        v = entry.get().strip()
        if hasattr(entry, "_ph") and v == entry._ph:
            return ""
        return v

    def _btn(self, parent, text, cmd, color, big=False, small=False):
        fs = 12 if big else (9 if small else 10)
        b = tk.Button(parent, text=text, command=cmd,
                      bg="white", fg=color, relief="flat",
                      font=("Segoe UI", fs, "bold"),
                      activebackground=C["bg"], activeforeground=color,
                      cursor="hand2",
                      pady=7 if big else 5,
                      borderwidth=1, highlightbackground=C["border"],
                      highlightthickness=1)
        b.bind("<Enter>", lambda e: b.configure(bg=C["bg"]))
        b.bind("<Leave>", lambda e: b.configure(bg="white"))
        return b
