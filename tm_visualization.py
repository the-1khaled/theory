"""
╔══════════════════════════════════════════════════════════════════╗
║   TASK 4 — VISUALISATION                                         ║
║   Owner: Member 4                                                ║
║                                                                  ║
║   Responsibilities                                               ║
║   ─────────────────                                              ║
║   • Status bar (running / accepted / rejected)                   ║
║   • Tape strip with cells, head pointer, position numbers        ║
║   • State diagram drawn on a Canvas                              ║
║   • Current-transition label                                     ║
║   • Execution log with colour-coded entries                      ║
║                                                                  ║
║   Public API                                                     ║
║   ───────────                                                    ║
║       RightPanel(parent)                                         ║
║       .show_step(tape, head, state, status, msg, idx, total, tm) ║
║       .reset_view()                                              ║
║       .log_line(text, tag)                                       ║
║       .clear_log()                                               ║
║       .get_log_text()    →  str                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""

import math
import tkinter as tk
from tkinter import ttk

from tm_presets import (THEME as C,
                        FONT_MONO, FONT_MONO_BOLD, FONT_UI, FONT_UI_SMALL,
                        FONT_UI_BOLD)


class RightPanel(tk.Frame):
    """The entire right side of the window — everything the user watches."""

    def __init__(self, parent):
        super().__init__(parent, bg=C["bg"])

        self._tm           = None       # currently-loaded TuringMachine
        self._cur_tape     = None
        self._cur_head     = 0
        self._state_nodes  = {}         # state name → canvas oval id, (cx,cy,r)

        self._build_status_bar()
        self._build_tape_area()
        self._build_transition_display()
        self._build_bottom_area()

    # ╔══════════════════════════════════════════════════════════╗
    # ║  PUBLIC API                                              ║
    # ╚══════════════════════════════════════════════════════════╝

    def attach_machine(self, tm):
        """Called once, when the user clicks BUILD & RUN."""
        self._tm = tm
        self._draw_diagram()

    def show_step(self, tape, head, state, status, msg, idx, total):
        """Render the configuration produced by one engine step."""
        self._cur_tape = tape
        self._cur_head = head
        self._draw_tape(tape, head)
        self._badge.configure(text=f"   State:  {state}   ")
        self._tlbl.configure(text=msg)
        self._slbl.configure(text=f"Step  {idx} / {total}")

        if status == "accepted":
            self._set_status(f"✓   ACCEPTED   —   {msg}", C["green"])
        elif status == "rejected":
            self._set_status(f"✗   REJECTED   —   {msg}", C["red"])
        else:
            self._set_status(msg, C["yellow"])

        self._highlight_state(state, status)

    def reset_view(self):
        """Called when a new run starts — clears everything."""
        self._cur_tape = None
        self._cur_head = 0
        self._tcv.delete("all")
        self._dcv.delete("all")
        self._badge.configure(text="")
        self._tlbl.configure(text="—")
        self._slbl.configure(text="Step  —")
        self._set_status("Ready.  Define a machine and press  ▶ BUILD & RUN",
                         C["text3"])

    def log_line(self, text, tag="info"):
        self._ltxt.configure(state="normal")
        self._ltxt.insert("end", text, tag)
        self._ltxt.see("end")
        self._ltxt.configure(state="disabled")

    def clear_log(self):
        self._ltxt.configure(state="normal")
        self._ltxt.delete("1.0", "end")
        self._ltxt.configure(state="disabled")

    def get_log_text(self):
        return self._ltxt.get("1.0", "end")

    # ╔══════════════════════════════════════════════════════════╗
    # ║  LAYOUT  —  STATUS BAR                                   ║
    # ╚══════════════════════════════════════════════════════════╝

    def _build_status_bar(self):
        sb = tk.Frame(self, bg=C["bg2"],
                      highlightbackground=C["border"], highlightthickness=1)
        sb.pack(fill="x", pady=(0, 10))
        self._dot = tk.Label(sb, text="●", font=("Segoe UI", 18),
                             fg=C["text3"], bg=C["bg2"])
        self._dot.pack(side="left", padx=(12, 8), pady=6)
        self._sv  = tk.StringVar(value="Ready.  Define a machine in the "
                                       "✏️ Define Machine tab → press  ▶ BUILD & RUN")
        tk.Label(sb, textvariable=self._sv, font=FONT_UI, fg=C["text"],
                 bg=C["bg2"], anchor="w").pack(side="left", fill="x", expand=True)
        self._slbl = tk.Label(sb, text="Step  —", font=FONT_UI_SMALL,
                              fg=C["text3"], bg=C["bg2"])
        self._slbl.pack(side="right", padx=14)

    def _set_status(self, msg, colour):
        self._sv.set(msg)
        self._dot.configure(fg=colour)

    # ╔══════════════════════════════════════════════════════════╗
    # ║  LAYOUT  —  TAPE                                         ║
    # ╚══════════════════════════════════════════════════════════╝

    def _build_tape_area(self):
        head = tk.Frame(self, bg=C["bg"])
        head.pack(fill="x")
        tk.Label(head, text="TAPE", font=FONT_UI_BOLD,
                 fg=C["accent2"], bg=C["bg"]).pack(side="left")
        self._badge = tk.Label(head, text="", font=FONT_MONO_BOLD,
                               fg=C["accent"], bg=C["bg"])
        self._badge.pack(side="right", padx=10)

        frame = tk.Frame(self, bg=C["tape_bg"],
                         highlightbackground=C["border"], highlightthickness=1)
        frame.pack(fill="x", pady=(4, 10))
        self._tcv = tk.Canvas(frame, bg=C["tape_bg"], height=130,
                              highlightthickness=0)
        self._tcv.pack(fill="x", padx=4, pady=10)
        self._tcv.bind("<Configure>", lambda e: self._redraw_tape())

    def _redraw_tape(self):
        if self._cur_tape is not None:
            self._draw_tape(self._cur_tape, self._cur_head)

    def _draw_tape(self, tape, head):
        cv = self._tcv
        cv.delete("all")
        W  = cv.winfo_width() or 900
        H  = 130
        CW = 58
        CH = 60
        n  = W // CW + 4
        hf = n // 2
        cx = W // 2
        Y  = (H - CH) // 2 + 4

        # Faint top/bottom lines to show the tape extends both ways
        cv.create_line(0,    Y,      W, Y,      fill=C["border"], width=1)
        cv.create_line(0,    Y + CH, W, Y + CH, fill=C["border"], width=1)

        for ti in range(head - hf, head - hf + n + 2):
            px = cx + (ti - head) * CW
            x0, x1 = px - CW // 2, px + CW // 2
            sym = tape[ti] if 0 <= ti < len(tape) else "_"
            is_head = (ti == head)
            is_blank = (sym == "_")

            # Choose colours
            if is_head:
                fill, bord, bw, tc = C["head_fill"], C["head_ring"], 3, C["head_text"]
            elif is_blank:
                fill, bord, bw, tc = C["cell_b"], C["border"],  1, C["text3"]
            else:
                fill, bord, bw, tc = C["cell"],   C["border2"], 1, C["text"]

            # Cell rectangle
            cv.create_rectangle(x0 + 3, Y, x1 - 3, Y + CH,
                                fill=fill, outline=bord, width=bw)

            # Show the symbol (◊ for blanks, matches the lecture)
            display = "◊" if is_blank else sym
            cv.create_text((x0 + x1) // 2, Y + CH // 2,
                           text=display,
                           font=("Consolas", 22, "bold"), fill=tc)

            # Position index below
            if 0 <= ti < len(tape):
                cv.create_text((x0 + x1) // 2, Y + CH + 12, text=str(ti),
                               font=("Consolas", 7), fill=C["text3"])

        # Head pointer triangle and label
        cv.create_polygon(cx - 11, Y - 16, cx + 11, Y - 16, cx, Y - 2,
                          fill=C["head_ring"], outline="")
        cv.create_text(cx, Y - 26, text="▼ HEAD",
                       font=("Consolas", 9, "bold"), fill=C["head_ring"])

    # ╔══════════════════════════════════════════════════════════╗
    # ║  LAYOUT  —  TRANSITION DISPLAY                           ║
    # ╚══════════════════════════════════════════════════════════╝

    def _build_transition_display(self):
        tk.Label(self, text="CURRENT TRANSITION", font=FONT_UI_BOLD,
                 fg=C["accent2"], bg=C["bg"]).pack(anchor="w")
        self._tlbl = tk.Label(self, text="—",
                              font=("Consolas", 12, "bold"),
                              fg=C["yellow"], bg=C["bg2"], anchor="w",
                              pady=9, padx=14,
                              highlightbackground=C["border"],
                              highlightthickness=1)
        self._tlbl.pack(fill="x", pady=(4, 10))

    # ╔══════════════════════════════════════════════════════════╗
    # ║  LAYOUT  —  DIAGRAM + LOG                                ║
    # ╚══════════════════════════════════════════════════════════╝

    def _build_bottom_area(self):
        bot = tk.Frame(self, bg=C["bg"])
        bot.pack(fill="both", expand=True)

        # ─── state diagram (left) ────────────────────────────────
        df = tk.Frame(bot, bg=C["panel"],
                      highlightbackground=C["border"], highlightthickness=1)
        df.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(df, text="STATE DIAGRAM", font=FONT_UI_BOLD,
                 fg=C["accent2"], bg=C["panel"]
                 ).pack(anchor="w", padx=10, pady=6)
        self._dcv = tk.Canvas(df, bg=C["panel"], highlightthickness=0)
        self._dcv.pack(fill="both", expand=True, padx=6, pady=6)
        self._dcv.bind("<Configure>", lambda e: self._draw_diagram())

        # ─── execution log (right) ───────────────────────────────
        lf = tk.Frame(bot, bg=C["panel"], width=340,
                      highlightbackground=C["border"], highlightthickness=1)
        lf.pack(side="left", fill="both")
        lf.pack_propagate(False)
        tk.Label(lf, text="EXECUTION LOG", font=FONT_UI_BOLD,
                 fg=C["accent2"], bg=C["panel"]
                 ).pack(anchor="w", padx=10, pady=6)
        ls = tk.Frame(lf, bg=C["panel"])
        ls.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        self._ltxt = tk.Text(ls, bg=C["bg2"], fg=C["text"],
                             font=("Consolas", 9), relief="flat",
                             state="disabled", wrap="none",
                             highlightthickness=0)
        lv = ttk.Scrollbar(ls, orient="vertical",   command=self._ltxt.yview)
        lh = ttk.Scrollbar(ls, orient="horizontal", command=self._ltxt.xview)
        self._ltxt.configure(yscrollcommand=lv.set, xscrollcommand=lh.set)
        lv.pack(side="right",  fill="y")
        lh.pack(side="bottom", fill="x")
        self._ltxt.pack(fill="both", expand=True)
        for tag, col in [("hdr",  C["accent"]),
                         ("ok",   C["green"]),
                         ("err",  C["red"]),
                         ("info", C["text2"])]:
            self._ltxt.tag_configure(tag, foreground=col)

    # ╔══════════════════════════════════════════════════════════╗
    # ║  STATE DIAGRAM  drawing                                  ║
    # ╚══════════════════════════════════════════════════════════╝

    def _draw_diagram(self):
        if not self._tm:
            return
        cv = self._dcv
        cv.delete("all")
        cv.update_idletasks()
        W = cv.winfo_width()  or 500
        H = cv.winfo_height() or 280
        if W < 40 or H < 40:
            return

        states = self._tm.states
        n = len(states)
        if n == 0:
            return

        R  = 28
        cx = W / 2
        cy = H / 2
        ro = max(40, min(cx, cy) - R - 30)

        # Position states evenly around a circle
        pos = {}
        for i, s in enumerate(states):
            if n == 1:
                pos[s] = (cx, cy)
            else:
                ang = (2 * math.pi * i / n) - math.pi / 2
                pos[s] = (cx + ro * math.cos(ang), cy + ro * math.sin(ang))

        # Collect transitions grouped by (from, to) so multi-labels can stack
        arcs = {}
        for (fs, rd), (ts, wr, dr) in self._tm.transitions.items():
            arcs.setdefault((fs, ts), []).append(f"{rd}/{wr},{dr}")

        # Draw arcs
        for (fs, ts), lbls in arcs.items():
            if fs not in pos or ts not in pos:
                continue
            lbl = "\n".join(lbls)
            x1, y1 = pos[fs]
            x2, y2 = pos[ts]
            if fs == ts:
                # self-loop
                cv.create_oval(x1, y1 - R - 26, x1 + 34, y1 - R + 6,
                               outline=C["border2"], width=1)
                cv.create_text(x1 + 36, y1 - R - 14, text=lbl,
                               font=("Consolas", 8),
                               fill=C["text2"], anchor="w")
            else:
                dx, dy = x2 - x1, y2 - y1
                dist = math.hypot(dx, dy) or 1
                off = 28
                mx = (x1 + x2) / 2 - dy / dist * off
                my = (y1 + y2) / 2 + dx / dist * off

                def edge_pt(cx2, cy2, tx, ty, r):
                    d = math.hypot(tx - cx2, ty - cy2) or 1
                    return cx2 + (tx - cx2) / d * r, cy2 + (ty - cy2) / d * r

                sx, sy = edge_pt(x1, y1, mx, my, R)
                ex, ey = edge_pt(x2, y2, mx, my, R)
                cv.create_line(sx, sy, mx, my, ex, ey,
                               smooth=True, arrow="last",
                               fill=C["border2"], width=1,
                               arrowshape=(8, 10, 4))
                cv.create_text(mx, my - 10, text=lbl,
                               font=("Consolas", 8),
                               fill=C["text2"])

        # Draw nodes
        self._state_nodes = {}
        for s, (px, py) in pos.items():
            is_acc = s in self._tm.accept_states
            is_rej = s in self._tm.reject_states
            col = C["green"] if is_acc else (C["red"] if is_rej else C["accent"])
            ov = cv.create_oval(px - R, py - R, px + R, py + R,
                                fill="white", outline=col, width=2)
            if is_acc:
                cv.create_oval(px - R + 5, py - R + 5, px + R - 5, py + R - 5,
                               outline=col, fill="", width=1)
            cv.create_text(px, py, text=s,
                           font=("Consolas", 10, "bold"), fill=C["text"])
            self._state_nodes[s] = (ov, px, py, R)

        # Start arrow
        if self._tm.start_state in pos:
            sx, sy = pos[self._tm.start_state]
            cv.create_line(sx - R - 38, sy, sx - R - 2, sy,
                           arrow="last", fill=C["accent"], width=2,
                           arrowshape=(8, 10, 4))
            cv.create_text(sx - R - 40, sy, text="start",
                           font=("Consolas", 8, "italic"),
                           fill=C["accent"], anchor="e")

        # Legend
        for x, col, txt in [(8,   C["green"],  "◎ accept"),
                            (88,  C["red"],    "○ reject"),
                            (160, C["accent"], "○ state")]:
            cv.create_text(x, H - 10, anchor="sw", text=txt,
                           font=("Consolas", 8), fill=col)

    def _highlight_state(self, state, status):
        cv = self._dcv
        if not self._state_nodes:
            return
        # Reset all
        for s, (ov, *_) in self._state_nodes.items():
            is_acc = s in self._tm.accept_states
            is_rej = s in self._tm.reject_states
            col = C["green"] if is_acc else (C["red"] if is_rej else C["accent"])
            cv.itemconfig(ov, outline=col, width=2, fill="white")
        # Highlight current
        if state in self._state_nodes:
            ov, *_ = self._state_nodes[state]
            hl = (C["green"]  if status == "accepted" else
                  C["red"]    if status == "rejected" else
                  C["yellow"])
            cv.itemconfig(ov, outline=hl, width=4, fill=C["yellow2"])
