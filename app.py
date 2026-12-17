"""dicey - roll dice using notation like 3d6+2 and keep a history."""
import json
import os
import random
import re
import time
import tkinter as tk
from tkinter import ttk

NAME = "dicey"
MAX_DICE = 100
MAX_SIDES = 1000
TOKEN = re.compile(r"([+-]?)\s*(?:(\d*)d(\d+)(kh\d+|kl\d+)?|(\d+))", re.I)


def config_dir():
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def roll(expr, rng=random):
    """Roll an expression such as '3d6+2', '2d20kh1', 'd8-1+d4'.

    Returns (total, detail_string). Raises ValueError for bad input."""
    text = expr.strip().lower().replace(" ", "")
    if not text:
        raise ValueError("Type something like 3d6+2")
    pos, total, parts = 0, 0, []
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m or m.end() == pos:
            raise ValueError("Cannot read '%s'" % text[pos:])
        pos = m.end()
        sign_txt, count, sides, keep, flat = m.groups()
        if pos < len(text) and text[pos] not in "+-":
            raise ValueError("Cannot read '%s'" % text[pos:])
        sign = -1 if sign_txt == "-" else 1
        if flat is not None:
            total += sign * int(flat)
            parts.append("%s%s" % ("-" if sign < 0 else "+", flat))
            continue
        n = int(count) if count else 1
        s = int(sides)
        if not 1 <= n <= MAX_DICE:
            raise ValueError("Use 1 to %d dice at a time" % MAX_DICE)
        if not 2 <= s <= MAX_SIDES:
            raise ValueError("Dice need 2 to %d sides" % MAX_SIDES)
        rolls = [rng.randint(1, s) for _ in range(n)]
        used = list(rolls)
        if keep:
            k = int(keep[2:])
            if not 1 <= k <= n:
                raise ValueError("Cannot keep %d of %d dice" % (k, n))
            used = sorted(rolls, reverse=keep.startswith("kh"))[:k]
        sub = sum(used)
        total += sign * sub
        shown = ",".join(str(r) for r in rolls)
        if keep:
            shown += " keep " + ",".join(str(r) for r in used)
        parts.append("%s[%s]" % ("-" if sign < 0 else "+", shown))
    detail = "".join(parts).lstrip("+")
    return total, detail


class DiceyApp:
    def __init__(self, root):
        self.root = root
        self.path = os.path.join(config_dir(), "history.json")
        self.history = self.load()
        root.title("dicey")
        root.minsize(500, 460)
        self.expr = tk.StringVar(value="1d20")
        self.big = tk.StringVar(value="-")
        self.detail = tk.StringVar(value="Enter a roll and press Enter.")
        self.build()
        self.bind_keys()
        self.show_history()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                d = json.load(f)
            return [h for h in d if isinstance(h, dict) and "expr" in h and "total" in h]
        except (OSError, ValueError, TypeError):
            return []

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.history[-100:], f, indent=2)
        except OSError:
            pass

    def build(self):
        main = ttk.Frame(self.root, padding=12)
        main.pack(fill="both", expand=True)
        row = ttk.Frame(main)
        row.pack(fill="x")
        self.entry = ttk.Entry(row, textvariable=self.expr, font=("TkDefaultFont", 14))
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self.do_roll())
        ttk.Button(row, text="Roll", command=self.do_roll).pack(side="left", padx=6)
        quick = ttk.Frame(main)
        quick.pack(fill="x", pady=8)
        for sides in (4, 6, 8, 10, 12, 20, 100):
            ttk.Button(quick, text="d%d" % sides, width=5,
                       command=lambda s=sides: self.quick(s)).pack(side="left", padx=2)
        ttk.Label(main, textvariable=self.big, font=("TkDefaultFont", 44, "bold"), anchor="center").pack(fill="x")
        ttk.Label(main, textvariable=self.detail, wraplength=460, anchor="center", justify="center").pack(fill="x")
        ttk.Label(main, text="History (double-click to reuse)").pack(anchor="w", pady=(10, 0))
        self.hist = tk.Listbox(main, height=10)
        self.hist.pack(fill="both", expand=True)
        self.hist.bind("<Double-1>", self.reuse)
        ttk.Button(main, text="Clear history", command=self.clear).pack(anchor="e", pady=(6, 0))

    def bind_keys(self):
        r = self.root
        r.bind("<Control-r>", lambda e: self.do_roll())
        r.bind("<Control-l>", lambda e: self.entry.focus_set() or self.entry.select_range(0, "end"))
        r.bind("<Control-BackSpace>", lambda e: self.clear())
        for i, s in enumerate((4, 6, 8, 10, 12, 20, 100), start=1):
            r.bind("<Alt-Key-%d>" % i, lambda e, s=s: self.quick(s))
        r.bind("<Control-q>", lambda e: self.close())

    def quick(self, sides):
        self.expr.set("1d%d" % sides)
        self.do_roll()

    def do_roll(self):
        try:
            total, detail = roll(self.expr.get())
        except ValueError as exc:
            self.big.set("?")
            self.detail.set(str(exc))
            return
        self.big.set(str(total))
        self.detail.set(detail)
        self.history.append({"expr": self.expr.get().strip(), "total": total, "detail": detail,
                             "when": time.strftime("%H:%M:%S")})
        self.save()
        self.show_history()

    def show_history(self):
        self.hist.delete(0, "end")
        for h in reversed(self.history[-50:]):
            self.hist.insert("end", "%s  %-10s = %-6s %s" % (h.get("when", ""), h["expr"], h["total"],
                                                             h.get("detail", "")))

    def reuse(self, _e=None):
        sel = self.hist.curselection()
        if sel:
            shown = list(reversed(self.history[-50:]))
            self.expr.set(shown[sel[0]]["expr"])
            self.do_roll()

    def clear(self):
        self.history = []
        self.save()
        self.show_history()

    def close(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    DiceyApp(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
