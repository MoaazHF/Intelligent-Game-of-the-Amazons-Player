"""Turn flow without a window."""
import random
import subprocess
import sys
from pathlib import Path

from game.controller import GameController
from game.game_state import WHITE, BLACK


def test_a_full_game_ends_with_the_stuck_player_losing():
    rng = random.Random(3)
    game = GameController()
    turns = []
    while game.running:
        assert game.winner is None
        turns.append(game.state.turn)
        move = rng.choice(game.state.legal_moves())
        game.play(move)
        assert game.last == move
    assert turns == [WHITE if i % 2 == 0 else BLACK for i in range(len(turns))]
    assert len(game.history) == len(turns)
    assert game.state.legal_moves() == []
    assert game.winner == turns[-1]        # the last player to move wins


def test_ending_a_game_abandons_its_search():
    game = GameController()
    game.thinking = True
    old_id, old_stop = game.game_id, game.stop
    game.end_game()
    assert old_stop.is_set() and game.game_id != old_id
    assert not game.running and not game.thinking
    assert game.winner is None             # stopped by hand: nobody won


def test_new_game_starts_clean():
    game = GameController()
    game.play(game.state.legal_moves()[0])
    old_stop = game.stop
    game.new_game()
    assert old_stop.is_set() and not game.stop.is_set()
    assert game.running and game.history == [] and game.last is None
    assert game.state.turn == WHITE and len(game.state.legal_moves()) == 2176


def test_a_move_on_a_copy_leaves_the_game_alone():
    state = GameController().state
    copy = state.copy()
    assert (copy.cells, copy.turn) == (state.cells, state.turn)
    copy.make(copy.legal_moves()[0])
    assert copy.cells != state.cells and copy.turn != state.turn


def test_controller_does_not_load_tkinter():
    code = "import sys, game.controller; sys.exit('tkinter' in sys.modules)"
    src = Path(__file__).parent.parent / "src"
    assert subprocess.run([sys.executable, "-c", code], cwd=src).returncode == 0
