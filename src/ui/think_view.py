"""Window that draws the AI's search like a textbook figure: up triangles are MAX, down triangles
are MIN, and a double slash marks the moves Alpha-Beta cut off."""
import tkinter as tk
from heapq import nlargest
from tkinter import ttk

from game.game_state import move_name
from brain.search import INF, WIN_SCORE
from ui.theme import FIELD, INK, SECONDARY, figure_font, font

SLOT = 92                    # narrowest column, wide enough for a move name
LEVEL = 148                  # shortest distance between two rows
HALF_W, HALF_H = 34, 26      # half the width and height of a triangle
LABEL = 20                   # room for the move name above a node
TOP = 36                     # centre of the first triangle
GUTTER = 148                 # column on the left that names each row
MIN_WIDTH = 760              # with less room than this beside the board, open full screen
LINE = "#8c8c8c"


def score_text(value, bound=""):
    if abs(value) == INF:
        return "\u221e" if value > 0 else "\u2212\u221e"
    if abs(value) >= WIN_SCORE:
        return "win" if value > 0 else "loss"
    return f"{bound}{value:.1f}".replace("-", "\u2212")


def children(node, level, best):
    """What is drawn under a node: the best line in full, less of the lines that lost to it."""
    if best:
        return node["kids"]
    return node["kids"][:2 if level == 1 else 1]


def columns(node, level, best):
    """How many columns the branch under a node needs."""
    return sum(columns(kid, level + 1, best and k == 0)
               for k, kid in enumerate(children(node, level, best))) or 1


class ThinkingWindow:
    def __init__(self, parent):
        self.top = tk.Toplevel(parent, bg=FIELD)
        self.top.title("AI thinking")
        bar = ttk.Frame(self.top, style="Figure.TFrame")
        bar.pack(fill="x", padx=24, pady=(16, 4))
        self.title = ttk.Label(bar, style="Figure.TLabel", font=font(18))
        self.title.pack(side="left")
        self.full_button = ttk.Button(bar, command=self.toggle_full)
        self.full_button.pack(side="right")
        self.tabs = ttk.Frame(self.top, style="Figure.TFrame")
        self.tabs.pack(fill="x", padx=24, pady=(0, 12))
        self.key = ttk.Label(self.top, style="Figure.TLabel", font=font(13), foreground=SECONDARY)
        self.key.pack(side="bottom", anchor="w", padx=24, pady=(8, 16))

        body = ttk.Frame(self.top, style="Figure.TFrame")
        body.pack(fill="both", expand=True)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        self.gutter = tk.Canvas(body, width=GUTTER, bg=FIELD, highlightthickness=0)
        self.gutter.grid(row=0, column=0, sticky="ns")
        self.canvas = tk.Canvas(body, bg=FIELD, highlightthickness=0)
        self.canvas.grid(row=0, column=1, sticky="nsew")
        self.y_bar = ttk.Scrollbar(body, command=self.scroll_y)
        self.x_bar = ttk.Scrollbar(body, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=self.x_bar.set, yscrollcommand=self.y_bar.set)
        self.canvas.bind("<Configure>", lambda event: self.redraw())
        for widget in (self.canvas, self.gutter):
            widget.bind("<MouseWheel>", lambda e: self.wheel(-1 if e.delta > 0 else 1))
            widget.bind("<Button-4>", lambda e: self.wheel(-1))
            widget.bind("<Button-5>", lambda e: self.wheel(1))
        self.top.bind("<F11>", lambda event: self.toggle_full())
        self.top.bind("<Escape>", lambda event: self.set_full(False))

        self.picked = tk.IntVar()    # the depth on screen
        self.tab_names = None
        x = parent.winfo_x() + parent.winfo_width() + 10
        room = self.top.winfo_screenwidth() - x
        wide = max(MIN_WIDTH, min(room, 1400))
        self.top.geometry(f"{wide}x{max(parent.winfo_height(), 700)}"
                          f"+{x if room >= MIN_WIDTH else 40}+{parent.winfo_y()}")
        self.set_full(room < MIN_WIDTH)
        self.reset()

    def is_open(self):
        return bool(self.top.winfo_exists())

    # ------------------------------------------------------------ window
    def set_full(self, on):
        self.full = on
        self.top.attributes("-fullscreen", on)
        self.full_button.config(text="Exit full screen (Esc)" if on else "Full screen (F11)")

    def toggle_full(self):
        self.set_full(not self.full)

    def scroll_y(self, *args):
        self.canvas.yview(*args)
        self.gutter.yview(*args)

    def wheel(self, step):
        if self.canvas.yview() != (0.0, 1.0):
            self.scroll_y("scroll", step, "units")

    # ------------------------------------------------------------ data
    def reset(self):
        """Nothing to follow yet. A search already running is skipped: its first moves were missed."""
        self.start("AI")
        self.watching = False
        self.redraw()

    def start(self, side, prune=True):
        """A new AI turn begins. prune is False for Minimax, which has no alpha and beta."""
        self.side = side
        self.prune = prune
        self.key.config(text="Thick line: the play the AI expects.   " + (
            "// 72: 72 moves cut off, because \u03b1 \u2265 \u03b2.   "
            "\u2264 \u2265: only a limit is known." if prune else
            "Minimax searches every move, so nothing is cut off."))
        self.watching = True
        self.trees = {}              # depth -> the first moves searched so far at that depth
        self.counts = {}             # depth -> how many first moves there are
        self.last = None
        self.played = None
        self.final_depth = None
        self.follow = True           # show the newest depth until the user picks one

    def add(self, info):
        """One first move has been searched; `info` comes from search_root."""
        self.trees.setdefault(info["depth"], []).append(info["node"])
        self.counts[info["depth"]] = info["count"]
        self.last = info

    def finish(self, move, stats):
        """The AI has chosen. An unfinished depth was dropped, so show the one it used."""
        self.played = move
        self.final_depth = stats["depth"] or 1
        self.nodes = stats["nodes"]
        self.watching = False

    def pick(self):
        self.follow = False
        self.redraw()

    # ------------------------------------------------------------ drawing
    def headline(self):
        if self.played:
            text = f"{self.side} played {move_name(self.played)}"
            if not self.trees:
                return f"{text}: " + ("time ran out at once" if self.nodes else "the only legal move")
            return f"{text} after searching to depth {self.final_depth}"
        if self.last:
            return (f"{self.side} is thinking: depth {self.last['depth']}, move "
                    f"{self.last['index']:,} of {self.last['count']:,}, {self.last['nodes']:,} nodes")
        return f"{self.side} is thinking" if self.watching else "Waiting for the AI's next turn"

    def draw_tabs(self):
        """One button per depth: the steps of iterative deepening."""
        names = [(d, f"Depth {d}" + (", out of time" if self.played and d > self.final_depth else ""))
                 for d in self.trees]
        if names != self.tab_names:
            self.tab_names = names
            for old in self.tabs.winfo_children():
                old.destroy()
            for depth, name in names:
                ttk.Radiobutton(self.tabs, text=name, value=depth, variable=self.picked,
                                style="Figure.Toolbutton", command=self.pick).pack(side="left", padx=(0, 20))

    def redraw(self):
        self.title.config(text=self.headline())
        if self.follow and self.trees:
            self.picked.set(self.final_depth or self.last["depth"])
        self.draw_tabs()
        self.canvas.delete("all")
        self.gutter.delete("all")
        depth = self.picked.get()
        tree = self.trees.get(depth)
        if not tree:
            self.fit(0, 0)
            return

        # the first one wins a tie, as in the search; then as many others as there is room for
        best = max(tree, key=lambda n: n["value"])
        ranked = [best] + [n for n in nlargest(30, tree, key=lambda n: n["value"]) if n is not best]
        wide, high = self.canvas.winfo_width(), self.canvas.winfo_height()
        kids, used = [], 0
        for node in ranked:
            need = columns(node, 1, node is best)
            if len(kids) >= 3 and (used + need) * SLOT > wide:
                break
            kids.append(node)
            used += need
        root = {"move": None, "value": best["value"], "bound": "", "kids": kids,
                "searched": len(tree), "total": self.counts[depth],
                "alpha": best["value"], "beta": INF}
        self.slot = max(SLOT, wide / used)
        self.level = max(LEVEL, min(300, (high - TOP) / depth))
        self.draw_gutter(depth)
        self.place(root, 0, 0, True)
        self.fit(used * self.slot, TOP + depth * self.level)

    def fit(self, wide, high):
        """Scrollbars appear only when the tree is larger than the window."""
        area = (0, 0, max(wide, 1), max(high, 1))
        self.canvas.configure(scrollregion=area)
        self.gutter.configure(scrollregion=(0, 0, GUTTER, area[3]))
        self.gutter.yview_moveto(self.canvas.yview()[0])
        for bar, needed, where in (
                (self.x_bar, wide > self.canvas.winfo_width() + 1, {"row": 1, "column": 1, "sticky": "ew"}),
                (self.y_bar, high > self.canvas.winfo_height() + 1, {"row": 0, "column": 2, "sticky": "ns"})):
            if needed:
                bar.grid(**where)
            else:
                bar.grid_remove()

    def draw_gutter(self, depth):
        other = "Black" if self.side == "White" else "White"
        for level in range(depth + 1):
            y = TOP + level * self.level
            if level == depth:
                title, note, y = "Score", "from the heuristic", y - 22
            elif level % 2:
                title, note = "MIN", f"{other} picks the lowest"
            else:
                title, note = "MAX", f"{self.side} picks the highest"
            self.gutter.create_text(24, y - 8, anchor="w", text=title, fill=INK, font=figure_font(16))
            self.gutter.create_text(24, y + 4, anchor="nw", text=note, fill=SECONDARY,
                                    font=font(12), width=GUTTER - 28)

    def place(self, node, level, left, best):
        """Draw a branch whose columns start at `left`; returns its width in columns, and where
        the line from its parent ends."""
        kids = children(node, level, best)
        spots, used = [], 0
        for k, kid in enumerate(kids):
            took, x = self.place(kid, level + 1, left + used, best and k == 0)
            spots.append(x)
            used += took
        used = used or 1
        x = (spots[0] + spots[-1]) / 2 if spots else (left + 0.5) * self.slot
        y = TOP + level * self.level
        c = self.canvas
        ink = INK if best else SECONDARY
        for k, kid_x in reversed(list(enumerate(spots))):         # the expected play is drawn last
            chosen = best and k == 0
            c.create_line(x, y + HALF_H, kid_x, y + self.level - HALF_H - LABEL,
                          fill=INK if chosen else LINE, width=3 if chosen else 1)
        if level:
            c.create_text(x, y - HALF_H - LABEL / 2, text=move_name(node["move"]), fill=ink,
                          font=figure_font(13))
        value = score_text(node["value"], node["bound"])
        if not kids:                                              # scored here: just the number
            c.create_text(x, y - HALF_H + 9, text=value, fill=INK,
                          font=figure_font(15, "bold" if best else "normal"))
            return used, x

        up = 1 if level % 2 == 0 else -1                          # MAX points up, MIN points down
        c.create_polygon(x, y - up * HALF_H, x - HALF_W, y + up * HALF_H, x + HALF_W, y + up * HALF_H,
                         fill=FIELD, outline=INK if best else LINE, width=3 if best else 1)
        c.create_text(x, y + up * 12, text=value, fill=INK,
                      font=figure_font(13, "bold" if best else "normal"))
        cut = node["total"] - node["searched"] if level else 0    # at the root: still to be searched
        if self.prune and (best or cut):
            # beside the triangle, or under its left corner when the column is narrow
            at = (x - HALF_W - 6, y) if used > 1 else (x - 7, y + HALF_H + 14)
            for k, (name, limit) in enumerate((("\u03b1", node["alpha"]), ("\u03b2", node["beta"]))):
                c.create_text(at[0], at[1] - 8 + 16 * k, anchor="e", fill=SECONDARY,
                              font=figure_font(12), text=f"{name} {score_text(limit)}")
        if cut:
            self.draw_cut(x, y + HALF_H, 60 if used > 1 else 28, cut)
        if not level:
            c.create_text(x + HALF_W + 12, y, anchor="w", fill=SECONDARY, font=font(13),
                          text=f"{node['searched']:,} of {node['total']:,} moves searched\n"
                               f"best {len(kids)} shown")
        return used, x

    def draw_cut(self, x, y, across, count):
        """A branch that was never searched: a short line, crossed by a double slash."""
        c = self.canvas
        c.create_line(x, y, x + across, y + 36, fill=LINE)
        mx, my = x + across * 0.6, y + 36 * 0.6
        for shift in (-3, 3):
            c.create_line(mx - 7 + shift, my + 6, mx + 7 + shift, my - 6, fill=INK, width=2)
        c.create_text(x + across, y + 45, text=f"{count:,}", fill=INK, font=figure_font(12))
