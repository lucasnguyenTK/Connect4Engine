"""Every bot takes a Board and returns the column it wants to play. Only call one while the game is still going."""

import random

from board import COLS


def random_bot(board):
    open_cols = [col for col in range(COLS) if board.landing_row(col) is not None]
    return random.choice(open_cols)
