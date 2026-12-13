"""One game from start to end: position, turn flow and move history. It knows nothing about windows."""
import threading

from game.game_state import GameState, WHITE, BLACK


class GameController:
    def __init__(self):
        self.game_id = 0               # lets results from an abandoned game be ignored
        self.stop = threading.Event()  # set to abandon the AI search of a game that has ended
        self.new_game()

    def new_game(self):
        self.end_game()
        self.stop = threading.Event()
        self.state = GameState()
        self.history = []              # every move played, oldest first
        self.running = True

    def end_game(self):
        """Nobody moves any more: drop the running AI search and any move still on its way."""
        self.game_id += 1
        self.stop.set()
        self.running = self.thinking = False

    def play(self, move):
        """Play a legal move and pass the turn. The game ends when the next player is stuck."""
        self.state.make(move)
        self.history.append(move)
        self.thinking = False
        if self.state.is_over():
            self.end_game()

    @property
    def last(self):
        """The previous move, or None at the start."""
        return self.history[-1] if self.history else None

    @property
    def winner(self):
        """WHITE or BLACK once the player to move is stuck, otherwise None."""
        if not self.state.is_over():
            return None
        return BLACK if self.state.turn == WHITE else WHITE
