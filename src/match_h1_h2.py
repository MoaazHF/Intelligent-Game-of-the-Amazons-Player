"""H1 against H2 (report, Section 6.5). Both sides use Alpha-Beta at the same fixed depth,
so the faster heuristic has no advantage.

python src/match_h1_h2.py --depth 1     about 10 minutes
python src/match_h1_h2.py --depth 2     about 3 hours
"""
import argparse
import csv
import os
import random

from brain.evaluate import evaluate_h1, evaluate_h2
from brain.search import search_fixed_depth
from game.game_state import GameState, WHITE, BLACK, move_name

SEED = 361
OPENING_TURNS = 10


def make_opening(number):
    """The position after ten random turns. The same number always gives the same position."""
    rng = random.Random(SEED + number)
    state = GameState()
    for _ in range(OPENING_TURNS):
        state.make(rng.choice(state.legal_moves()))
    return state


def play(number, h1_colour, depth):
    """Play one game from an opening. Returns the winner, "H1" or "H2", and the moves."""
    state = make_opening(number)
    moves = []
    while not state.is_over():
        heuristic = evaluate_h1 if state.turn == h1_colour else evaluate_h2
        move = search_fixed_depth(state, depth, evaluate_fn=heuristic)[0]
        moves.append(move_name(move))
        state.make(move)
    winner = "H2" if state.turn == h1_colour else "H1"   # the player who cannot move loses
    return winner, moves


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--depth", type=int, default=1)
    parser.add_argument("--openings", type=int, default=50, help="two games are played from each")
    args = parser.parse_args()

    wins = {"H1": 0, "H2": 0}
    os.makedirs("results/csvs", exist_ok=True)
    path = f"results/csvs/match_h1_h2_depth{args.depth}.csv"
    with open(path, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["opening", "h1_colour", "winner", "turns", "moves"])
        for number in range(args.openings):
            for colour, name in ((WHITE, "white"), (BLACK, "black")):   # swap the colours
                winner, moves = play(number, colour, args.depth)
                wins[winner] += 1
                out.writerow([number, name, winner, len(moves), " ".join(moves)])
                print(f"opening {number}, H1 is {name}: {winner} wins   {wins}")
    print("saved", path)


if __name__ == "__main__":
    main()
