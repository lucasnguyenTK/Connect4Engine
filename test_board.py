from board import COLS, ROWS, Board


def test_pieces_stack_from_the_bottom_and_alternate():
    board = Board()
    assert [board.drop(col) for col in (3, 3, 4, 3)] == [0, 1, 0, 2]
    assert [board.grid[row][3] for row in range(4)] == ["red", "yellow", "yellow", None]
    assert board.grid[0][4] == "red"
    assert board.moves == [3, 3, 4, 3]


def test_full_column_changes_nothing():
    board = Board()
    for _ in range(ROWS):
        board.drop(0)
    turn = board.turn
    assert board.drop(0) is None
    assert board.turn == turn
    assert len(board.moves) == ROWS


def test_whole_board_can_be_filled():
    board = Board()
    for col in range(COLS):
        for _ in range(ROWS):
            board.drop(col)
    assert all(all(row) for row in board.grid)
    assert all(board.landing_row(col) is None for col in range(COLS))


if __name__ == "__main__":
    test_pieces_stack_from_the_bottom_and_alternate()
    test_full_column_changes_nothing()
    test_whole_board_can_be_filled()
    print("All board tests passed")
