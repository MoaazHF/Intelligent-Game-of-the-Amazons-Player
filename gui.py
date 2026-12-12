"""tkinter window: human vs AI, AI vs AI, human vs human. Owner: Abdelrahman."""
import queue
import random
import threading
import tkinter as tk
from tkinter import ttk

import theme
from evaluate import evaluate_h1, evaluate_h2
from game_state import GameState, WHITE, BLACK, ARROW, SIZE, move_name
from levels_config import LEVELS, DEFAULT_LEVEL
from search import best_move
from think_view import ThinkingWindow

SQ = 56                      # square size in pixels
MARGIN = 24                  # room for the coordinates
LIGHT, DARK = "#e8dcc4", "#b8a07e"
SELECTED = "#9db8d6"         # square of the amazon being moved
PLAYERS = ("Human", "AI", "Random")
ALGORITHMS = {"Alpha-Beta": "alphabeta", "Minimax": "minimax"}
HEURISTICS = {"H1": evaluate_h1, "H2": evaluate_h2}    # territory in queen moves, in king moves
TIME_RANGE, DEPTH_RANGE = (0.1, 30), (0, 10)


def copy_state(state):
    """The AI searches a copy, so the board on screen never changes during a search."""
    s = GameState()
    s.cells = state.cells[:]
    s.turn = state.turn
    return s


class AmazonsApp:
    def __init__(self, root):
        self.root = root
        root.title("Game of the Amazons")
        self.results = queue.Queue()   # search steps and finished AI moves from the worker thread
        self.tree = None               # the AI thinking window, once opened
        self.stop = threading.Event()  # set to abandon the AI search of a game that has ended
        self.game_id = 0               # lets results from an abandoned game be ignored
        self._build_widgets()
        self.new_game()
        self._poll()

    # ------------------------------------------------------------ layout
    def _build_widgets(self):
        theme.apply(self.root)
        size = SIZE * SQ + 2 * MARGIN
        self.canvas = tk.Canvas(self.root, width=size, height=size, highlightthickness=0,
                                bg=theme.WALNUT)
        self.canvas.grid(row=0, column=0, padx=(24, 0), pady=24)
        self.canvas.bind("<Button-1>", self.on_click)

        side = ttk.Frame(self.root)
        side.grid(row=0, column=1, sticky="ns", padx=24, pady=24)
        side.columnconfigure(1, weight=1)
        self.status = ttk.Label(side, style="Title.TLabel")
        self.status.grid(row=0, column=0, columnspan=2, sticky="w")
        self.hint = ttk.Label(side, style="Quiet.TLabel")
        self.hint.grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 16))

        players = ttk.Frame(side)
        players.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        for row, label in enumerate(("Player", "AI algorithm", "AI heuristic"), 1):
            ttk.Label(players, text=label).grid(row=row, column=0, sticky="w", padx=(0, 16))
        self.player, self.algorithm, self.heuristic = {}, {}, {}
        for col, (colour, label) in enumerate(((WHITE, "White"), (BLACK, "Black")), 1):
            players.columnconfigure(col, weight=1, uniform="players")
            ttk.Label(players, text=label).grid(row=0, column=col, sticky="w", padx=(8, 0))
            for row, (store, values, first) in enumerate((
                    (self.player, PLAYERS, "Human" if colour == WHITE else "AI"),
                    (self.algorithm, tuple(ALGORITHMS), "Alpha-Beta"),
                    (self.heuristic, tuple(HEURISTICS), "H1")), 1):
                store[colour] = tk.StringVar(value=first)
                ttk.Combobox(players, textvariable=store[colour], values=values, state="readonly",
                             width=10).grid(row=row, column=col, sticky="ew", padx=(8, 0), pady=4)

        self.level = tk.StringVar(value=DEFAULT_LEVEL)
        level_box = ttk.Combobox(side, textvariable=self.level, values=tuple(LEVELS),
                                 state="readonly", width=10)
        self._field(side, 4, "Difficulty", level_box)
        level_box.bind("<<ComboboxSelected>>", lambda event: self.apply_level())

        self.time_limit = tk.DoubleVar()
        self._field(side, 5, "AI time in seconds", ttk.Spinbox(
            side, from_=TIME_RANGE[0], to=TIME_RANGE[1], increment=0.5, textvariable=self.time_limit, width=10))
        self.max_depth = tk.IntVar()
        self._field(side, 6, "Search depth, 0 for no limit", ttk.Spinbox(
            side, from_=DEPTH_RANGE[0], to=DEPTH_RANGE[1], textvariable=self.max_depth, width=10))
        self.apply_level()
        for var in (self.time_limit, self.max_depth):      # edited by hand: no longer a preset
            var.trace_add("write", lambda *_: self.level.set("Custom"))

        games = ttk.Frame(side)
        games.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(16, 8))
        games.columnconfigure((0, 1), weight=1, uniform="games")
        ttk.Button(games, text="New game", command=self.new_game, style="Primary.TButton").grid(
            row=0, column=0, sticky="ew", padx=(0, 4))
        self.end_button = ttk.Button(games, text="End game", command=self.end_game)
        self.end_button.grid(row=0, column=1, sticky="ew", padx=(4, 0))
        ttk.Button(side, text="Show AI thinking", command=self.show_tree).grid(
            row=8, column=0, columnspan=2, sticky="ew", pady=(0, 16))

        # The frame fills the panel down to the board's edge; the list inside shows whole rows
        # only, because see() treats a row that is cut off at the bottom as visible.
        box = tk.Frame(side, bg=theme.FIELD, highlightthickness=1,
                       highlightbackground=theme.HAIRLINE)
        box.grid(row=9, column=0, columnspan=2, sticky="nsew")
        side.rowconfigure(9, weight=1)
        self.log = ttk.Treeview(box, columns=("n", "side", "move", "search", "depth",
                                               "nodes", "time"),
                                show="headings", selectmode="none", height=5)
        for name, text, width, anchor in (
                ("n", "#", 36, "e"), ("side", "Side", 56, "w"), ("move", "Move", 112, "w"),
                ("search", "Search", 112, "w"), ("depth", "Depth", 56, "e"),
                ("nodes", "Nodes", 72, "e"), ("time", "Time", 64, "e")):
            self.log.heading(name, text=text, anchor=anchor)
            self.log.column(name, width=width, anchor=anchor, stretch=name == "move")
        self.log.pack(fill="x")

    def _field(self, side, row, label, widget):
        ttk.Label(side, text=label).grid(row=row, column=0, sticky="w", padx=(0, 16))
        widget.grid(row=row, column=1, sticky="ew", pady=4)

    def say(self, title, hint=""):
        self.status.config(text=title)
        self.hint.config(text=hint)

    def apply_level(self):
        """Copy the chosen preset into the two AI settings; the next AI move uses them."""
        name = self.level.get()
        self.time_limit.set(LEVELS[name]["time_limit"])
        self.max_depth.set(LEVELS[name]["max_depth"] or 0)
        self.level.set(name)            # the two set() calls above marked it "Custom"

    def ai_settings(self):
        """(time limit, depth, warning). A typed value that is not a number in range is
        replaced by the default level's value, so a typing mistake cannot stop the game."""
        default = LEVELS[DEFAULT_LEVEL]
        values, warning = [], ""
        for var, (low, high), fallback, label in (
                (self.time_limit, TIME_RANGE, default["time_limit"], "AI time"),
                (self.max_depth, DEPTH_RANGE, default["max_depth"], "Search depth")):
            try:
                value = var.get()
            except (tk.TclError, ValueError, OverflowError):
                value = None
            if value is None or not low <= value <= high:
                value = fallback
                warning = f"{label} must be {low} to {high}, using {fallback}"
            values.append(value)
        return values[0], values[1] or None, warning

    def show_tree(self):
        """Open the search tree beside the board; it follows the AI from its next move on."""
        if self.tree_open():
            self.tree.top.lift()
            return
        self.tree = ThinkingWindow(self.root)

    def tree_open(self):
        return self.tree is not None and self.tree.is_open()

    # ------------------------------------------------------------ game flow
    def stop_play(self):
        """Nobody moves any more: drop the running AI search and any move still on its way."""
        self.game_id += 1
        self.stop.set()
        self.running = self.thinking = False
        self.end_button.state(["disabled"])

    def end_game(self):
        """Stop the game where it is. The board stays until New game is pressed."""
        self.stop_play()
        self.sel_from = self.sel_to = None
        self.draw()
        if self.tree_open():
            self.tree.reset()
        self.say("Game ended", "Press New game to start again")

    def new_game(self):
        self.stop_play()
        self.stop = threading.Event()
        self.running = True
        self.end_button.state(["!disabled"])
        self.state = GameState()
        self.moves = []              # legal moves of the player to move
        self.sel_from = self.sel_to = None
        self.last = None
        self.log.delete(*self.log.get_children())
        if self.tree_open():
            self.tree.reset()
        self.next_turn()

    def next_turn(self):
        self.sel_from = self.sel_to = None
        self.draw()
        side = "White" if self.state.turn == WHITE else "Black"
        if self.state.is_over():
            winner = "Black" if self.state.turn == WHITE else "White"
            self.stop_play()
            self.say(f"{winner} wins", f"{side} has no legal move")
            self.draw_result(side, winner)
            return
        self.moves = self.state.legal_moves()
        kind = self.player[self.state.turn].get()
        if kind == "Human":
            self.say(f"{side} to move", "Click one of your amazons")
        elif kind == "Random":
            self.say(f"{side} to move", "Random player")
            game_id = self.game_id
            self.root.after(300, lambda: game_id == self.game_id and
                            self.play(random.choice(self.moves)))
        else:
            algorithm = self.algorithm[self.state.turn].get()
            heuristic = self.heuristic[self.state.turn].get()
            time_limit, max_depth, warning = self.ai_settings()
            self.say(f"{side} is thinking", warning or f"{algorithm} with {heuristic}")
            self.thinking = True
            args = (copy_state(self.state), time_limit, max_depth, algorithm, heuristic,
                    self.game_id, self.stop)
            if self.tree_open():
                self.tree.start(side, algorithm == "Alpha-Beta")
                args += (True,)
            threading.Thread(target=self._think, args=args, daemon=True).start()

    def _think(self, state, time_limit, max_depth, algorithm, heuristic, game_id, stop,
               show=False):
        stats = {"search": f"{algorithm} {heuristic}"}
        options = {"trace": lambda info: self.results.put((game_id, None, info))} if show else {}
        move = best_move(state, time_limit, max_depth=max_depth, stats=stats, stop=stop,
                         algorithm=ALGORITHMS[algorithm], evaluate_fn=HEURISTICS[heuristic],
                         **options)
        self.results.put((game_id, move, stats))

    def _poll(self):
        """tkinter is not thread-safe: the worker only queues its result, the main loop applies it."""
        redraw = False
        try:
            while True:
                game_id, move, stats = self.results.get_nowait()
                if game_id != self.game_id:
                    continue
                if move is None:                 # one step of a search still running
                    if self.tree_open() and self.tree.watching:
                        self.tree.add(stats)
                        redraw = True
                else:
                    self.thinking = False
                    if self.tree_open() and self.tree.watching:
                        self.tree.finish(move, stats)
                        self.tree.redraw()
                        redraw = False
                    self.play(move, stats)
        except queue.Empty:
            pass
        if redraw and self.tree_open():
            self.tree.redraw()
        self.root.after(50, self._poll)

    def play(self, move, stats=None):
        side = "White" if self.state.turn == WHITE else "Black"
        search = ((stats["search"], stats["depth"], f"{stats['nodes']:,}", f"{stats['time']:.2f} s")
                  if stats else ("",) * 4)
        row = self.log.insert("", tk.END, values=(len(self.log.get_children()) + 1, side,
                                                  move_name(move), *search))
        self.log.see(row)
        self.state.make(move)
        self.last = move
        self.next_turn()

    # ------------------------------------------------------------ input
    def on_click(self, event):
        if not self.running or self.thinking or self.player[self.state.turn].get() != "Human":
            return
        col, row = (event.x - MARGIN) // SQ, (event.y - MARGIN) // SQ
        if not (0 <= col < SIZE and 0 <= row < SIZE):
            return
        cell = row * SIZE + col
        if self.sel_to is not None and cell in self.targets():
            self.play((self.sel_from, self.sel_to, cell))
            return
        if self.sel_from is not None and cell in self.targets(self.sel_from):
            self.sel_to = cell                  # amazon placed, now choose the arrow
        elif self.state.cells[cell] == self.state.turn:
            self.sel_from, self.sel_to = cell, None
        else:
            self.sel_from = self.sel_to = None
        self.hint.config(text="Click a cross to shoot the arrow" if self.sel_to is not None else
                         "Click a dot to move there" if self.sel_from is not None else
                         "Click one of your amazons")
        self.draw()

    def targets(self, frm=None):
        """Squares to highlight, read from the legal move list, so the GUI never repeats the rules."""
        if frm is not None:
            return {t for f, t, _ in self.moves if f == frm}
        return {a for f, t, a in self.moves if f == self.sel_from and t == self.sel_to}

    # ------------------------------------------------------------ drawing
    def draw(self):
        c = self.canvas
        c.delete("all")
        marks = set()
        if self.sel_to is not None:
            marks = self.targets()
        elif self.sel_from is not None:
            marks = self.targets(self.sel_from)
        for cell in range(SIZE * SIZE):
            r, k = divmod(cell, SIZE)
            x, y = MARGIN + k * SQ, MARGIN + r * SQ
            fill = LIGHT if (r + k) % 2 == 0 else DARK
            if cell in (self.sel_from, self.sel_to):
                fill = SELECTED
            c.create_rectangle(x, y, x + SQ, y + SQ, outline="", fill=fill)
        if self.last:                            # lines lie on the board, under the pieces
            frm, to, arrow = (self.centre(cell) for cell in self.last)
            c.create_line(*frm, *to, fill=theme.LAST_MOVE, width=4, capstyle="round")
            c.create_oval(frm[0] - 6, frm[1] - 6, frm[0] + 6, frm[1] + 6,
                          fill=theme.LAST_MOVE, outline="")
            c.create_line(*to, *arrow, fill=theme.LAST_MOVE, width=2, dash=(6, 4))
        for cell in range(SIZE * SIZE):
            x, y = self.centre(cell)
            if cell in marks and self.sel_to is None:       # a dot: the amazon can move here
                c.create_oval(x - 7, y - 7, x + 7, y + 7, fill=theme.WALNUT, outline="")
            elif cell in marks:                             # a cross: the arrow can land here
                for d in (-7, 7):
                    c.create_line(x - 7, y - d, x + 7, y + d, fill=theme.WALNUT, width=4,
                                  capstyle="round")
            piece = self.state.cells[cell]
            if cell == self.sel_to:
                piece = self.state.turn          # preview: the amazon on its new square
            elif cell == self.sel_from and self.sel_to is not None:
                piece = None                     # ... and gone from the old one
            if piece in (WHITE, BLACK):
                self.draw_amazon(x, y, piece)
            elif piece == ARROW:
                self.draw_sword(x - SQ // 2, y - SQ // 2)
        for i in range(SIZE):
            c.create_text(MARGIN + i * SQ + SQ // 2, MARGIN // 2, text="abcdefghij"[i],
                          fill=theme.IVORY, font=theme.font(13))
            c.create_text(MARGIN // 2, MARGIN + i * SQ + SQ // 2, text=str(SIZE - i),
                          fill=theme.IVORY, font=theme.font(13))

    def centre(self, cell):
        r, k = divmod(cell, SIZE)
        return MARGIN + k * SQ + SQ // 2, MARGIN + r * SQ + SQ // 2

    def draw_amazon(self, x, y, colour):
        """A queen: a five-pointed crown on a base, with a shadow where it stands."""
        c = self.canvas
        fill, line = ((theme.IVORY, theme.INK) if colour == WHITE else
                      (theme.EBONY, "#0f0b08"))
        c.create_oval(x - 18, y + 13, x + 18, y + 22, fill="#8d7553", outline="")
        points = (-18, -8), (-9, -17), (0, -20), (9, -17), (18, -8)
        crown = [(-12, 10), points[0], (-8, 1), points[1], (-3, -1), points[2], (3, -1),
                 points[3], (8, 1), points[4], (12, 10)]
        c.create_polygon(*[(x + a, y + b) for a, b in crown], fill=fill, outline=line, width=2,
                         joinstyle="round")
        for a, b in points:
            c.create_oval(x + a - 3, y + b - 3, x + a + 3, y + b + 3, fill=fill, outline=line)
        c.create_rectangle(x - 14, y + 10, x + 14, y + 18, fill=fill, outline=line, width=2)
        if colour == BLACK:                      # light edge, so ebony reads on dark squares
            c.create_line(x - 11, y + 13, x + 11, y + 13, fill="#8a7a6c")

    def draw_result(self, loser, winner):
        """Banner across the board. A single human player is told directly that they won or lost."""
        humans = [c for c in (WHITE, BLACK) if self.player[c].get() == "Human"]
        title = f"{winner} wins"
        if len(humans) == 1:
            title = "You lose" if self.state.turn == humans[0] else "You win"
        mid, w = MARGIN + SIZE * SQ // 2, SIZE * SQ
        self.canvas.create_rectangle(MARGIN, mid - 55, MARGIN + w, mid + 55,
                                     fill=theme.WALNUT, outline="")
        self.canvas.create_text(mid, mid - 15, text=title, fill=theme.IVORY, font=theme.font(36, "bold"))
        self.canvas.create_text(mid, mid + 25, fill=theme.IVORY, font=theme.font(15),
                                text=f"{loser} has no legal move. Press New game to play again.")

    def draw_sword(self, x, y):
        """A blocked square: a sword lying diagonally, tip at the top right."""
        c = self.canvas
        tip = (x + SQ - 9, y + 9)
        guard = (x + 21, y + SQ - 21)
        pommel = (x + 11, y + SQ - 11)
        c.create_line(*tip, *guard, width=8, fill="#37474f", capstyle="round")    # blade edge
        c.create_line(*tip, *guard, width=5, fill="#cfd8dc", capstyle="round")    # blade
        c.create_line(guard[0] - 8, guard[1] - 8, guard[0] + 8, guard[1] + 8,
                      width=4, fill="#b8860b", capstyle="round")                  # cross-guard
        c.create_line(*guard, *pommel, width=4, fill="#5d4037")                   # grip
        c.create_oval(pommel[0] - 3, pommel[1] - 3, pommel[0] + 3, pommel[1] + 3,
                      fill="#b8860b", outline="")                                 # pommel


def main():
    """Open the game window."""
    root = tk.Tk()
    AmazonsApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
