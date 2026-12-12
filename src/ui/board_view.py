"""Draws the board, the pieces and the result banner. It knows nothing about players or the AI."""
import tkinter as tk

from game.game_state import WHITE, BLACK, ARROW, SIZE
from ui import theme

SQ = 56                      # square size in pixels
MARGIN = 24                  # room for the coordinates
LIGHT, DARK = "#e8dcc4", "#b8a07e"
SELECTED = "#9db8d6"         # square of the amazon being moved


class BoardView:
    def __init__(self, parent):
        size = SIZE * SQ + 2 * MARGIN
        self.canvas = tk.Canvas(parent, width=size, height=size, highlightthickness=0,
                                bg=theme.WALNUT)

    def cell_at(self, x, y):
        """The cell under a mouse click, or None outside the board."""
        col, row = (x - MARGIN) // SQ, (y - MARGIN) // SQ
        return row * SIZE + col if 0 <= col < SIZE and 0 <= row < SIZE else None

    def centre(self, cell):
        r, k = divmod(cell, SIZE)
        return MARGIN + k * SQ + SQ // 2, MARGIN + r * SQ + SQ // 2

    def draw(self, state, sel_from=None, sel_to=None, marks=(), last=None):
        """Draw the position. sel_from, sel_to: the human's move so far; marks: squares that can
        be clicked next; last: the previous move."""
        c = self.canvas
        c.delete("all")
        for cell in range(SIZE * SIZE):
            r, k = divmod(cell, SIZE)
            x, y = MARGIN + k * SQ, MARGIN + r * SQ
            fill = LIGHT if (r + k) % 2 == 0 else DARK
            if cell in (sel_from, sel_to):
                fill = SELECTED
            c.create_rectangle(x, y, x + SQ, y + SQ, outline="", fill=fill)
        if last:                            # lines lie on the board, under the pieces
            frm, to, arrow = (self.centre(cell) for cell in last)
            c.create_line(*frm, *to, fill=theme.LAST_MOVE, width=4, capstyle="round")
            c.create_oval(frm[0] - 6, frm[1] - 6, frm[0] + 6, frm[1] + 6,
                          fill=theme.LAST_MOVE, outline="")
            c.create_line(*to, *arrow, fill=theme.LAST_MOVE, width=2, dash=(6, 4))
        for cell in range(SIZE * SIZE):
            x, y = self.centre(cell)
            if cell in marks and sel_to is None:       # a dot: the amazon can move here
                c.create_oval(x - 7, y - 7, x + 7, y + 7, fill=theme.WALNUT, outline="")
            elif cell in marks:                             # a cross: the arrow can land here
                for d in (-7, 7):
                    c.create_line(x - 7, y - d, x + 7, y + d, fill=theme.WALNUT, width=4,
                                  capstyle="round")
            piece = state.cells[cell]
            if cell == sel_to:
                piece = state.turn          # preview: the amazon on its new square
            elif cell == sel_from and sel_to is not None:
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

    def draw_banner(self, title, text):
        """Banner across the board when the game is over."""
        mid, w = MARGIN + SIZE * SQ // 2, SIZE * SQ
        self.canvas.create_rectangle(MARGIN, mid - 55, MARGIN + w, mid + 55,
                                     fill=theme.WALNUT, outline="")
        self.canvas.create_text(mid, mid - 15, text=title, fill=theme.IVORY, font=theme.font(36, "bold"))
        self.canvas.create_text(mid, mid + 25, fill=theme.IVORY, font=theme.font(15), text=text)
