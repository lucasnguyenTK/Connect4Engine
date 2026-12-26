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
    # An order that never connects 4, so the game doesn't end early.
    for col in [0] * 6 + [1] * 6 + [2] * 6 + [6] + [3] * 6 + [4] * 6 + [5] * 6 + [6] * 5:
        assert not board.is_draw
        board.drop(col)
    assert board.is_draw
    assert board.winner is None
    assert board.winning_lines == []
    assert all(all(row) for row in board.grid)
    assert all(board.landing_row(col) is None for col in range(COLS))


def drop_last(cells, last):
    """Place red on every cell except `last`, then drop red into `last`."""
    board = Board()
    for row, col in cells:
        for below in range(row):
            board.grid[below][col] = board.grid[below][col] or "filler"
        if (row, col) != last:
            board.grid[row][col] = "red"
    assert board.drop(last[1]) == last[0]
    return board


def test_every_group_of_4_wins_whichever_piece_lands_last():
    groups = []
    for row in range(ROWS):
        for col in range(COLS):
            for up, right in ((0, 1), (1, 0), (1, 1), (1, -1)):
                cells = [(row + up * i, col + right * i) for i in range(4)]
                if all(r < ROWS and 0 <= c < COLS for r, c in cells):
                    groups.append((cells, (up, right) == (1, 0)))
    assert len(groups) == 69
    for cells, vertical in groups:
        for last in cells[3:] if vertical else cells:  # a stack always finishes at the top
            assert drop_last(cells, last).winning_lines == [cells]


def test_near_misses_do_not_win():
    three = [(0, 0), (0, 1), (0, 2)]
    gap = [(0, 0), (0, 1), (0, 2), (0, 4)]
    around_the_edge = [(0, 5), (0, 6), (1, 0), (1, 1)]
    for cells in (three, gap, around_the_edge):
        for last in cells:
            assert drop_last(cells, last).winning_lines == []


def test_long_and_double_wins_include_every_piece():
    seven = [(0, col) for col in range(COLS)]
    assert drop_last(seven, (0, 3)).winning_lines == [seven]

    across = [(3, col) for col in range(4)]
    down = [(row, 3) for row in range(4)]
    assert drop_last(across + down[:3], (3, 3)).winning_lines == [across, down]


def test_no_drops_after_a_win():
    board = Board()
    for col in (3, 0, 3, 0, 3, 0, 3):
        board.drop(col)
    assert board.winning_lines == [[(row, 3) for row in range(4)]]
    assert board.drop(5) is None
    assert board.grid[0][5] is None
    assert len(board.moves) == 7


def test_winner_is_the_color_that_connected_4():
    red_wins = (3, 0, 3, 0, 3, 0, 3)
    yellow_wins = (6, 0, 6, 0, 5, 0, 5, 0)
    for moves, winner in ((red_wins, "red"), (yellow_wins, "yellow")):
        board = Board()
        for col in moves:
            assert board.winner is None
            board.drop(col)
        assert board.winner == winner


def test_connecting_4_with_the_last_piece_is_a_win_not_a_draw():
    board = Board()
    for col in "054161240250341554663240320325150633462116":
        board.drop(int(col))
    assert len(board.moves) == ROWS * COLS
    assert board.winner == "yellow"
    assert not board.is_draw


if __name__ == "__main__":
    test_pieces_stack_from_the_bottom_and_alternate()
    test_full_column_changes_nothing()
    test_whole_board_can_be_filled()
    test_every_group_of_4_wins_whichever_piece_lands_last()
    test_near_misses_do_not_win()
    test_long_and_double_wins_include_every_piece()
    test_no_drops_after_a_win()
    test_winner_is_the_color_that_connected_4()
    test_connecting_4_with_the_last_piece_is_a_win_not_a_draw()
    print("All board tests passed")
