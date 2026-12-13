"""Each difficulty preset must reach best_move unchanged through the GUI."""
import threading
import time
import tkinter as tk
from types import SimpleNamespace

import pytest

from ui import gui
from brain.levels_config import LEVELS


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

    def fake_best_move(state, time_limit, max_depth=None, stats=None, stop=None, **search):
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


@pytest.mark.parametrize("algorithm", gui.ALGORITHMS)
@pytest.mark.parametrize("heuristic", gui.HEURISTICS)
def test_ai_plays_with_the_chosen_algorithm_and_heuristic(app, monkeypatch, algorithm, heuristic):
    used = []
    real = gui.best_move

    def spy(*args, **kwargs):
        used.append((kwargs["algorithm"], kwargs["evaluate_fn"]))
        return real(*args, **kwargs)

    monkeypatch.setattr(gui, "best_move", spy)
    for colour in (gui.WHITE, gui.BLACK):
        app.player[colour].set("AI")
        app.algorithm[colour].set(algorithm)
        app.heuristic[colour].set(heuristic)
    app.time_limit.set(0.1)
    app.new_game()
    run(app, 10, lambda: len(app.log.get_children()) >= 2)
    assert set(used) == {(gui.ALGORITHMS[algorithm], gui.HEURISTICS[heuristic])}
    values = app.log.item(app.log.get_children()[0], "values")
    assert values[3] == f"{algorithm} {heuristic}" and values[6].endswith(" s")


@pytest.mark.parametrize("typed", ("abc", "", "-5", "nan", "inf"))
def test_bad_numbers_fall_back_to_the_default(app, typed):
    default = LEVELS[gui.DEFAULT_LEVEL]
    for var in (app.time_limit, app.max_depth):
        app.root.setvar(str(var), typed)
    time_limit, max_depth, warning = app.ai_settings()
    assert (time_limit, max_depth) == (default["time_limit"], default["max_depth"])
    assert warning


def test_latest_move_is_visible_in_the_list(app):
    app.root.deiconify()
    app.player[gui.WHITE].set("Human")
    app.player[gui.BLACK].set("Human")
    app.new_game()
    for _ in range(20):
        app.play(app.game.state.legal_moves()[0])
    app.root.update()
    row = app.log.get_children()[-1]
    x, y, w, h = app.log.bbox(row)
    assert y + h <= app.log.winfo_height()


def run(app, seconds, until=lambda: False):
    end = time.time() + seconds
    while time.time() < end and not until():
        app.root.update()
        time.sleep(0.01)


@pytest.mark.parametrize("kind", ("AI", "Random"))
def test_end_game_stops_the_loop_and_new_game_restarts_it(app, kind):
    for var in app.player.values():
        var.set(kind)
    app.time_limit.set(0.1)
    app.new_game()
    moves = lambda: len(app.log.get_children())
    run(app, 10, lambda: moves() >= 2)
    app.end_game()
    stopped_at = moves()
    assert stopped_at >= 2
    run(app, 0.8)
    assert moves() == stopped_at
    app.new_game()
    assert moves() == 0
    run(app, 10, lambda: moves() >= 1)
    assert moves() >= 1


def test_end_game_abandons_a_long_search(app):
    app.player[gui.WHITE].set("AI")
    app.time_limit.set(30)
    app.max_depth.set(0)
    before = threading.active_count()
    app.new_game()
    run(app, 0.3)
    assert threading.active_count() > before
    app.end_game()
    run(app, 2, lambda: threading.active_count() == before)
    assert threading.active_count() == before


def test_clicks_do_nothing_after_the_game_ended(app):
    app.player[gui.WHITE].set("Human")
    app.new_game()
    app.end_game()
    x, y = app.board.centre(93)
    app.on_click(SimpleNamespace(x=x, y=y))
    assert app.sel_from is None
