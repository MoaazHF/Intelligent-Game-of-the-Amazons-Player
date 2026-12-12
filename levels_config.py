"""Difficulty presets for the AI. Each value is passed to search.best_move as keyword arguments."""

LEVELS = {
    "Easy": {"time_limit": 0.2, "max_depth": 1},
    "Medium": {"time_limit": 1.0, "max_depth": 2},
    "Hard": {"time_limit": 5.0, "max_depth": None},   # None = no depth limit, only time
}
DEFAULT_LEVEL = "Medium"
