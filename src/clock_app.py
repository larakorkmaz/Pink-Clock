# -*- coding: utf-8 -*-
"""
Pastel Pink Clock App (Clock • Stopwatch • Timer • Alarms)
UI language: English
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import json
import os
import sys
import time

APP_TITLE = "Pink Clock"
APP_GEOMETRY = "560x480"
PALETTE = {
    "bg": "#FFEFF5",       # very light pink
    "card": "#FFD7E5",     # card pink
    "accent": "#FF9FBD",   # mid pink
    "accent2": "#FFBCD1",  # softer pink
    "ink": "#4B4453",      # dark ink
    "ok": "#65C18C",       # green for success
    "warn": "#F6BD60",     # amber
    "danger": "#EF476F"    # red/pink danger
}
STATE_FILE = os.path.join(os.path.expanduser("~"), ".pp_clock_state.json")

# -------- Sound helpers --------
def _find_sound_lib():
    try:
        import winsound
        return "winsound"
    except Exception:
        return None

SOUND_LIB = _find_sound_lib()
DEFAULT_SOUND = "alarm.wav"

def play_sound(path: str = None):
    """Play a sound asynchronously if possible; fall back to terminal bell."""
    p = path or DEFAULT_SOUND
    if SOUND_LIB == "winsound":
        try:
            import winsound
            if os.path.exists(p):
                winsound.PlaySound(p, winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                for _ in range(3):
                    winsound.Beep(1200, 200)
                    time.sleep(0.05)
        except Exception:
            try:
                root.bell()
            except Exception:
                pass
    else:
        try:
            root.bell()
        except Exception:
            pass

def stop_sound():
    if SOUND_LIB == "winsound":
        try:
            import winsound
            winsound.PlaySound(None, winsound.SND_PURGE)
        except Exception:
            pass

# -------- Persistence --------
def load_state():
    try:
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {"alarms": [], "sound_path": ""}

def save_state(state):
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

# --------- Core App ---------
class PastelClockApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(APP_GEOMETRY)
        self.minsize(520, 440)
        self.configure(bg=PALETTE["bg"])
        self._make_style()
        self.state = load_state()
        self.last_alarm_triggered_key = None

        # Header
        header = ttk.Frame(self, style="Card.TFrame", padding=12)
        header.pack(side="top", fill="x", padx=16, pady=(16, 8))

        self.title_lbl = ttk.Label(
            header, text="Pink Clock", style="H1.TLabel", anchor="center"
        )
        self.title_lbl.pack(side="left")
        self.now_lbl = ttk.Label(header, text="--:--:--", style="H2.TLabel")
        self.now_lbl.pack(side="right")

        # Tabs
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        # Tab: Clock
        self.clock_tab = ttk.Frame(self.nb, padding=16, style="Card.TFrame")
        self.nb.add(self.clock_tab, text="Clock")
        self._build_clock_tab()

        # Tab: Stopwatch
        self.stopwatch_tab = ttk.Frame(self.nb, padding=16, style="Card.TFrame")
        self.nb.add(self.stopwatch_tab, text="Stopwatch")
        self._build_stopwatch_tab()

        # Tab: Timer
        self.timer_tab = ttk.Frame(self.nb, padding=16, style="Card.TFrame")
        self.nb.add(self.timer_tab, text="Timer")
        self._build_timer_tab()

        # Tab: Alarms
        self.alarm_tab = ttk.Frame(self.nb, padding=16, style="Card.TFrame")
        self.nb.add(self.alarm_tab, text="Alarms")
        self._build_alarms_tab()

        # Footer
        footer = ttk.Frame(self, padding=8)
        footer.pack(side="bottom", fill="x")
        ttk.Label(footer, text="Vega • ChatGPT", style="Hint.TLabel").pack(side="right")

        # timers
        self._update_clock()
        self._check_alarms()

    # ---------- Styling ----------
    def _make_style(self):
        style = ttk.Style(self)
        try:
            self.call("tk", "scaling", 1.2)
        except Exception:
            pass
        style.theme_use("clam")

        style.configure("Card.TFrame", background=PALETTE["card"])
        style.configure(".", background=PALETTE["bg"], foreground=PALETTE["ink"])
        style.configure("TNotebook", background=PALETTE["bg"])
        style.configure("TNotebook.Tab", padding=(12, 6))
        style.map("TNotebook.Tab",
                  background=[("selected", PALETTE["accent2"])])

        style.configure("H1.TLabel", font=("Segoe UI", 18, "bold"),
                        background=PALETTE["card"], foreground=PALETTE["ink"])
        style.configure("H2.TLabel", font=("Segoe UI", 14, "bold"),
                        background=PALETTE["card"], foreground=PALETTE["ink"])
        style.configure("Display.TLabel", font=("Consolas", 28, "bold"),
                        background=PALETTE["card"], foreground=PALETTE["ink"])
        style.configure("Hint.TLabel", font=("Segoe UI", 9),
                        background=PALETTE["bg"], foreground="#6b6b6b")
        style.configure("TLabel", background=PALETTE["card"], foreground=PALETTE["ink"])
        style.configure("TButton", padding=8, relief="flat",
                        background=PALETTE["accent2"], foreground=PALETTE["ink"])
        style.map("TButton", background=[("active", PALETTE["accent"])])

        style.configure("Accent.TButton", padding=10, font=("Segoe UI", 10, "bold"),
                        background=PALETTE["accent"], foreground="white")
        style.map("Accent.TButton", background=[("active", PALETTE["accent"])])

        style.configure("Danger.TButton", background=PALETTE["danger"], foreground="white")
        style.map("Danger.TButton", background=[("active", "#d63a5d")])

        style.configure("Success.TLabel", foreground=PALETTE["ok"], font=("Segoe UI", 10, "bold"))
        style.configure("Warn.TLabel", foreground=PALETTE["warn"], font=("Segoe UI", 10, "bold"))

        style.configure("Card.TLabelframe", background=PALETTE["card"])
        style.configure("Card.TLabelframe.Label", background=PALETTE["card"], font=("Segoe UI", 10, "bold"))

        style.configure("TEntry", fieldbackground="white")
        style.configure("TLabelframe", background=PALETTE["card"])

    # ---------- CLOCK TAB ----------
    def _build_clock_tab(self):
        top = ttk.Frame(self.clock_tab, padding=8, style="Card.TFrame")
        top.pack(fill="both", expand=True)

        self.clock_display = ttk.Label(top, text="--:--:--", style="Display.TLabel", anchor="center")
        self.clock_display.pack(pady=(24, 8))

        self.date_display = ttk.Label(top, text="—", style="H2.TLabel")
        self.date_display.pack()

        hint = ttk.Label(top, text="24-hour format • updates every second", style="Hint.TLabel")
        hint.pack(pady=(8, 0))

    def _update_clock(self):
        now = datetime.now()
        self.now_lbl.config(text=now.strftime("%H:%M:%S"))
        self.clock_display.config(text=now.strftime("%H:%M:%S"))
        self.date_display.config(text=now.strftime("%A, %d %B %Y"))
        self.after(1000, self._update_clock)

    # ---------- STOPWATCH TAB ----------
    def _build_stopwatch_tab(self):
        self.sw_running = False
        self.sw_start_ts = None
        self.sw_elapsed = timedelta(0)

        display = ttk.Label(self.stopwatch_tab, text="00:00.00", style="Display.TLabel")
        display.pack(pady=(12, 8))
        self.sw_display = display

        btns = ttk.Frame(self.stopwatch_tab)
        btns.pack(pady=8)
        ttk.Button(btns, text="Start", command=self.sw_start, style="Accent.TButton").grid(row=0, column=0, padx=6, pady=6)
        ttk.Button(btns, text="Lap", command=self.sw_lap).grid(row=0, column=1, padx=6, pady=6)
        ttk.Button(btns, text="Stop", command=self.sw_stop).grid(row=0, column=2, padx=6, pady=6)
        ttk.Button(btns, text="Reset", command=self.sw_reset, style="Danger.TButton").grid(row=0, column=3, padx=6, pady=6)

        laps_frame = ttk.Labelframe(self.stopwatch_tab, text="Laps", padding=8, style="Card.TLabelframe")
        laps_frame.pack(fill="both", expand=True, pady=(8, 0))
        self.laps = tk.Listbox(laps_frame, height=8, activestyle="none",
                               bg="white", fg=PALETTE["ink"], relief="flat",
                               highlightthickness=0, selectbackground=PALETTE["accent2"])
        self.laps.pack(fill="both", expand=True)

        self._tick_stopwatch()

    def sw_start(self):
        if not self.sw_running:
            self.sw_running = True
            self.sw_start_ts = time.perf_counter()

    def sw_stop(self):
        if self.sw_running:
            elapsed = time.perf_counter() - self.sw_start_ts
            self.sw_elapsed += timedelta(seconds=elapsed)
            self.sw_running = False

    def sw_reset(self):
        self.sw_running = False
        self.sw_elapsed = timedelta(0)
        self.sw_display.config(text="00:00.00")
        self.laps.delete(0, tk.END)

    def sw_lap(self):
        t = self._format_td(self._current_sw_time())
        self.laps.insert(tk.END, t)

    def _current_sw_time(self):
        base = self.sw_elapsed
        if self.sw_running:
            base += timedelta(seconds=(time.perf_counter() - self.sw_start_ts))
        return base

    def _tick_stopwatch(self):
        t = self._current_sw_time()
        self.sw_display.config(text=self._format_td(t))
        self.after(25, self._tick_stopwatch)

    # ---------- TIMER TAB ----------
    def _build_timer_tab(self):
        self.timer_running = False
        self.timer_end_at = None
        self.timer_remaining = timedelta(0)

        display = ttk.Label(self.timer_tab, text="00:00", style="Display.TLabel")
        display.pack(pady=(12, 8))
        self.timer_display = display

        inputs = ttk.Frame(self.timer_tab)
        inputs.pack(pady=6)
        ttk.Label(inputs, text="Minutes").grid(row=0, column=0, padx=4)
        self.min_var = tk.StringVar(value="0")
        self.sec_var = tk.StringVar(value="0")
        min_ent = ttk.Entry(inputs, width=6, textvariable=self.min_var, justify="center")
        min_ent.grid(row=1, column=0, padx=4)
        ttk.Label(inputs, text="Seconds").grid(row=0, column=1, padx=4)
        sec_ent = ttk.Entry(inputs, width=6, textvariable=self.sec_var, justify="center")
        sec_ent.grid(row=1, column=1, padx=4)

        btns = ttk.Frame(self.timer_tab)
        btns.pack(pady=8)
        ttk.Button(btns, text="Start", command=self.timer_start, style="Accent.TButton").grid(row=0, column=0, padx=6, pady=6)
        ttk.Button(btns, text="Pause", command=self.timer_pause).grid(row=0, column=1, padx=6, pady=6)
        ttk.Button(btns, text="Reset", command=self.timer_reset, style="Danger.TButton").grid(row=0, column=2, padx=6, pady=6)

        self._tick_timer()

    def timer_start(self):
        try:
            if not self.timer_running and self.timer_remaining.total_seconds() <= 0:
                m = int(self.min_var.get() or "0")
                s = int(self.sec_var.get() or "0")
                total = m * 60 + s
                if total <= 0:
                    messagebox.showinfo("Timer", "Please enter a duration greater than 0.")
                    return
                self.timer_remaining = timedelta(seconds=total)
            self.timer_running = True
        except ValueError:
            messagebox.showerror("Timer", "Please enter valid integers for minutes/seconds.")

    def timer_pause(self):
        self.timer_running = False

    def timer_reset(self):
        self.timer_running = False
        self.timer_remaining = timedelta(0)
        self.timer_display.config(text="00:00")
        stop_sound()

    def _tick_timer(self):
        if self.timer_running and self.timer_remaining.total_seconds() > 0:
            self.timer_remaining -= timedelta(milliseconds=100)
            if self.timer_remaining.total_seconds() <= 0:
                self.timer_running = False
                self.timer_remaining = timedelta(0)
                self.timer_display.config(text="00:00")
                play_sound(self.state.get("sound_path") or None)
                messagebox.showinfo("Timer", "Time is up!")
        secs = int(round(self.timer_remaining.total_seconds()))
        mm = secs // 60
        ss = secs % 60
        self.timer_display.config(text=f"{mm:02d}:{ss:02d}")
        self.after(100, self._tick_timer)

    # ---------- ALARMS TAB ----------
    def _build_alarms_tab(self):
        top = ttk.Frame(self.alarm_tab)
        top.pack(fill="x", pady=(0, 8))

        self.alarm_h_var = tk.StringVar(value="07")
        self.alarm_m_var = tk.StringVar(value="30")
        self.alarm_label_var = tk.StringVar(value="Wake up")
        ttk.Label(top, text="Hour (24h)").grid(row=0, column=0, padx=6, pady=4)
        ttk.Entry(top, width=6, textvariable=self.alarm_h_var, justify="center").grid(row=1, column=0, padx=6)
        ttk.Label(top, text="Minute").grid(row=0, column=1, padx=6, pady=4)
        ttk.Entry(top, width=6, textvariable=self.alarm_m_var, justify="center").grid(row=1, column=1, padx=6)
        ttk.Label(top, text="Label").grid(row=0, column=2, padx=6, pady=4)
        ttk.Entry(top, width=18, textvariable=self.alarm_label_var).grid(row=1, column=2, padx=6)

        ttk.Button(top, text="Add Alarm", command=self.add_alarm, style="Accent.TButton").grid(row=1, column=3, padx=6)
        ttk.Button(top, text="Delete Selected", command=self.delete_alarm, style="Danger.TButton").grid(row=1, column=4, padx=6)

        sound_row = ttk.Frame(self.alarm_tab)
        sound_row.pack(fill="x", pady=(0, 6))
        ttk.Label(sound_row, text="Alarm sound:").pack(side="left")
        self.sound_lbl = ttk.Label(sound_row, text=self.state.get("sound_path") or "(default beep)", style="Warn.TLabel")
        self.sound_lbl.pack(side="left", padx=6)
        ttk.Button(sound_row, text="Choose WAV…", command=self.choose_sound).pack(side="left", padx=6)
        ttk.Button(sound_row, text="Test", command=lambda: play_sound(self.state.get('sound_path') or None)).pack(side="left")
        ttk.Button(sound_row, text="Stop", command=stop_sound).pack(side="left", padx=(6, 0))

        frame = ttk.Labelframe(self.alarm_tab, text="Alarms (24-hour HH:MM)", padding=8, style="Card.TLabelframe")
        frame.pack(fill="both", expand=True)

        self.alarms_list = tk.Listbox(frame, height=10, activestyle="none",
                                      bg="white", fg=PALETTE["ink"], relief="flat",
                                      highlightthickness=0, selectbackground=PALETTE["accent2"])
        self.alarms_list.pack(fill="both", expand=True)

        self._refresh_alarm_list()

    def choose_sound(self):
        path = filedialog.askopenfilename(
            title="Choose WAV file",
            filetypes=[("WAV files", "*.wav"), ("All files", "*.*")]
        )
        if path:
            self.state["sound_path"] = path
            save_state(self.state)
            self.sound_lbl.config(text=path)

    def add_alarm(self):
        try:
            h = int(self.alarm_h_var.get())
            m = int(self.alarm_m_var.get())
            if not (0 <= h < 24 and 0 <= m < 60):
                raise ValueError
        except ValueError:
            messagebox.showerror("Alarms", "Please enter a valid 24-hour time (HH: 0–23, MM: 0–59).")
            return
        label = self.alarm_label_var.get().strip() or "Alarm"
        entry = {"h": h, "m": m, "label": label, "enabled": True}
        self.state["alarms"].append(entry)
        save_state(self.state)
        self._refresh_alarm_list()

    def delete_alarm(self):
        idxs = list(self.alarms_list.curselection())
        if not idxs:
            return
        idxs.sort(reverse=True)
        for i in idxs:
            try:
                del self.state["alarms"][i]
            except Exception:
                pass
        save_state(self.state)
        self._refresh_alarm_list()

    def _refresh_alarm_list(self):
        self.alarms_list.delete(0, tk.END)
        for a in self.state.get("alarms", []):
            mark = "✓" if a.get("enabled", True) else "✗"
            self.alarms_list.insert(tk.END, f"{mark} {a['h']:02d}:{a['m']:02d} — {a.get('label','Alarm')}")

    def _check_alarms(self):
        now = datetime.now()
        key_now = now.strftime("%Y-%m-%d %H:%M")
        for a in self.state.get("alarms", []):
            if not a.get("enabled", True):
                continue
            if a["h"] == now.hour and a["m"] == now.minute:
                alarm_key = f"{key_now}-{a['h']:02d}-{a['m']:02d}-{a.get('label','')}"
                if self.last_alarm_triggered_key != alarm_key:
                    self.last_alarm_triggered_key = alarm_key
                    play_sound(self.state.get("sound_path") or None)
                    messagebox.showinfo("Alarm", f"{a.get('label','Alarm')} ({a['h']:02d}:{a['m']:02d})")
        self.after(1000, self._check_alarms)

    # ---------- Helpers ----------
    @staticmethod
    def _format_td(td: timedelta):
        total_ms = int(td.total_seconds() * 100)
        mm = (total_ms // 6000) % 60
        ss = (total_ms // 100) % 60
        cs = total_ms % 100
        hh = (total_ms // 360000)
        if hh > 0:
            return f"{hh:02d}:{mm:02d}:{ss:02d}.{cs:02d}"
        return f"{mm:02d}:{ss:02d}.{cs:02d}"


if __name__ == "__main__":
    if sys.platform.startswith("win"):
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

    root = PastelClockApp()

    # Force set icon for window + taskbar
    try:
        root.iconbitmap(os.path.join(os.path.dirname(__file__), "icon.ico"))
    except Exception as e:
        print("Icon error:", e)

    root.mainloop()

