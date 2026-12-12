"""Colours, fonts and widget styles shared by the game window and the AI thinking window."""
import tkinter.font as tkfont
from tkinter import ttk

SURFACE, FIELD, HAIRLINE = "#f4f4f4", "#ffffff", "#d0d0d0"
INK, SECONDARY, HOVER = "#1a1a1a", "#595959", "#e8e8e8"
WALNUT, IVORY, EBONY = "#4a3220", "#f8f1e1", "#241c17"       # the board, its pieces, New game
LAST_MOVE = "#1d5fa8"


def font(px, weight="normal"):
    """The system interface font at a pixel size, so text always fits the drawn layout."""
    return (tkfont.nametofont("TkDefaultFont").actual("family"), -px, weight)


def figure_font(px, style="normal"):
    """The serif used inside the search tree, so it reads like a figure in a textbook."""
    have = set(tkfont.families())
    family = next((f for f in ("Cambria", "STIX Two Text", "Noto Serif", "DejaVu Serif") if f in have),
                  "Times")
    return (family, -px, style)


def apply(root):
    root.configure(bg=SURFACE)
    root.option_add("*TCombobox*Listbox.background", FIELD)
    root.option_add("*TCombobox*Listbox.foreground", INK)
    root.option_add("*TCombobox*Listbox.selectBackground", INK)
    root.option_add("*TCombobox*Listbox.selectForeground", FIELD)
    s = ttk.Style(root)
    s.theme_use("clam")      # ships with tkinter on every system and takes custom colours
    s.configure(".", background=SURFACE, foreground=INK, font=font(14), bordercolor=HAIRLINE,
                lightcolor=SURFACE, darkcolor=SURFACE, focuscolor=SECONDARY)
    s.configure("Title.TLabel", font=font(24, "bold"))
    s.configure("Quiet.TLabel", foreground=SECONDARY, font=font(13))
    for field in ("TCombobox", "TSpinbox"):
        s.configure(field, fieldbackground=FIELD, background=SURFACE, arrowcolor=SECONDARY,
                    lightcolor=FIELD, darkcolor=FIELD, padding=4,
                    selectbackground=FIELD, selectforeground=INK)
        s.map(field, fieldbackground=[("readonly", FIELD)], bordercolor=[("focus", INK)])
    s.configure("TButton", padding=8, background=FIELD, lightcolor=FIELD, darkcolor=FIELD)
    s.map("TButton", background=[("disabled", SURFACE), ("active", HOVER)],
          foreground=[("disabled", "#8c8c8c")])
    s.configure("Primary.TButton", background=WALNUT, foreground=IVORY, bordercolor=WALNUT,
                lightcolor=WALNUT, darkcolor=WALNUT, focuscolor=IVORY)
    s.map("Primary.TButton", background=[("active", "#5d4130")])
    s.configure("Figure.TFrame", background=FIELD)
    s.configure("Figure.TLabel", background=FIELD)
    s.configure("Figure.Toolbutton", padding=(0, 4), relief="flat", borderwidth=0, background=FIELD,
                foreground=SECONDARY, font=font(14))
    s.map("Figure.Toolbutton", background=[("active", FIELD)], relief=[("active", "flat")],
          foreground=[("selected", INK), ("active", INK)], font=[("selected", font(14, "underline"))])
    s.configure("Treeview", background=FIELD, fieldbackground=FIELD, foreground=INK,
                font=font(13), rowheight=24)
    s.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])     # no border of its own
    s.configure("Treeview.Heading", background=SURFACE, foreground=SECONDARY, font=font(13),
                relief="flat", padding=4)
    s.map("Treeview.Heading", background=[("active", SURFACE)])
