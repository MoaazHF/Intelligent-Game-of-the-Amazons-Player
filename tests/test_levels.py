"""Each difficulty preset must reach best_move unchanged through the GUI."""
import tkinter as tk

import pytest

import gui
from levels_config import LEVELS


@pytest.fixture
def app():
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no display")
    root.withdraw()
    yield gui.AmazonsApp(root)
    root.destroy()


@pytest.mark.parametrize("name", LEVELS)
def test_level_reaches_best_move(app, monkeypatch, name):
    calls = []

    class InlineThread:
        def __init__(self, target, args, daemon):
            self.start = lambda: target(*args)

    def fake_best_move(state, time_limit, max_depth=None, stats=None):
        calls.append({"time_limit": time_limit, "max_depth": max_depth})

    monkeypatch.setattr(gui.threading, "Thread", InlineThread)
    monkeypatch.setattr(gui, "best_move", fake_best_move)
    app.level.set(name)
    app.apply_level()
    assert app.level.get() == name
    app.player[gui.WHITE].set("AI")
    app.new_game()
    assert calls == [LEVELS[name]]


def test_manual_edit_shows_custom(app):
    app.time_limit.set(3.0)
    assert app.level.get() == "Custom"
