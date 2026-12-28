"""Bots playing each other."""

from board import Board


def play_move(board, bots):
    """Let the bot whose turn it is drop one piece. `bots` maps "red" and "yellow" to their bots."""
    col = bots[board.turn](board)
    if board.drop(col) is None:  # without this, a broken bot would loop forever
        raise ValueError(f"The {board.turn} bot picked column {col}, which is full")


def play_game(red_bot, yellow_bot):
    """Play one full game, red first, and return the finished board."""
    board = Board()
    while board.winner is None and not board.is_draw:
        play_move(board, {"red": red_bot, "yellow": yellow_bot})
    return board
