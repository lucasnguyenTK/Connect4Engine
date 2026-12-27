from board import COLS, ROWS, Board
from bots import random_bot


def test_picks_the_only_open_column():
    board = Board()
    for row in range(ROWS):
        for col in range(COLS):
            if col != 4:
                board.grid[row][col] = "filler"
    assert all(random_bot(board) == 4 for _ in range(100))


def test_every_move_is_legal_in_full_games():
    for _ in range(1000):
        board = Board()
        while board.winner is None and not board.is_draw:
            assert board.drop(random_bot(board)) is not None


def test_can_pick_every_column():
    board = Board()
    assert {random_bot(board) for _ in range(1000)} == set(range(COLS))


def test_choosing_does_not_change_the_board():
    board = Board()
    board.drop(3)
    grid = [row[:] for row in board.grid]
    random_bot(board)
    assert board.grid == grid
    assert board.moves == [3]


if __name__ == "__main__":
    test_picks_the_only_open_column()
    test_every_move_is_legal_in_full_games()
    test_can_pick_every_column()
    test_choosing_does_not_change_the_board()
    print("All bot tests passed")
