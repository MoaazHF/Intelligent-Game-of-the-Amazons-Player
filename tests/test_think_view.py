"""The recorded search tree must be true to the search, and must not change it."""
import random

import pytest

from game.game_state import GameState
from brain.search import best_move, search_fixed_depth


def small_position(seed):
    rng = random.Random(seed)
    s = GameState()
    while len(s.legal_moves()) > 30:
        s.make(rng.choice(s.legal_moves()))
    return s


@pytest.mark.parametrize("algorithm", ("alphabeta", "minimax"))
@pytest.mark.parametrize("seed", range(4))
def test_trace_matches_the_search(seed, algorithm):
    s = small_position(seed)
    records, plain, traced = [], {}, {}
    expected = best_move(s, None, max_depth=3, stats=plain, algorithm=algorithm)
    assert best_move(s, None, max_depth=3, stats=traced, trace=records.append,
                     algorithm=algorithm) == expected
    assert (plain["nodes"], plain["value"]) == (traced["nodes"], traced["value"])

    last = [r["node"] for r in records if r["depth"] == traced["depth"]]
    best = max(last, key=lambda n: n["value"])
    assert (best["move"], best["value"]) == (expected, traced["value"])


@pytest.mark.parametrize("algorithm", ("alphabeta", "minimax"))
@pytest.mark.parametrize("depth", (2, 3))
def test_every_recorded_node_is_true(depth, algorithm):
    """Walk the recorded tree on a real board and compare each score with exact Minimax."""
    s = small_position(1)
    ai = s.turn
    records = []
    best_move(s, None, max_depth=depth, trace=records.append, algorithm=algorithm)
    levels = set()

    def walk(node, left):
        s.make(node["move"])
        levels.add(left)
        if node["kids"]:
            assert node["value"] == node["kids"][0]["value"]       # the best child decides
            assert node["searched"] <= node["total"] == len(s.legal_moves())
            if algorithm == "minimax":
                assert node["searched"] == node["total"]           # nothing is ever cut
            if node["searched"] < node["total"]:
                assert node["alpha"] >= node["beta"]               # the only reason to cut
        if left and not s.is_over():
            value = search_fixed_depth(s, left, "minimax", False)[1]
            exact = value if s.turn == ai else -value
            assert {"": node["value"] == exact, "\u2264": exact <= node["value"],
                    "\u2265": exact >= node["value"]}[node["bound"]]
        for kid in node["kids"]:
            walk(kid, left - 1)
        s.unmake(node["move"])

    for r in records:
        if r["depth"] == depth:
            walk(r["node"], depth - 1)
    assert levels == set(range(depth))           # every level of the search was recorded


def test_window_follows_an_ai_turn():
    tk = pytest.importorskip("tkinter")
    from ui import gui
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no display")
    try:
        app = gui.AmazonsApp(root)
        app.show_tree()
        app.tree.top.withdraw()
        app.game.state = small_position(2)
        app.player[app.game.state.turn].set("AI")
        app.player[gui.BLACK if app.game.state.turn == gui.WHITE else gui.WHITE].set("Human")
        app.time_limit.set(5)
        app.max_depth.set(2)
        app.next_turn()
        for _ in range(500):
            root.update()
            if app.tree.played:
                break
            root.after(10)
        assert app.tree.played == app.game.last
        best = max(app.tree.trees[2], key=lambda n: n["value"])
        assert best["move"] == app.game.last
        app.tree.picked.set(1)           # look back at the first step
        app.tree.pick()
        root.update()
        assert app.tree.picked.get() == 1
        app.tree.top.destroy()           # closing the window must not break the game
        app.new_game()
        root.update()
    finally:
        root.destroy()
