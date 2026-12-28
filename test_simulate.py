from board import COLS, ROWS, Board
from bots import random_bot
from simulate import play_game


def scripted_bot(cols):
    """A bot that plays these columns in order."""
    moves = iter(cols)
    return lambda board: next(moves)


def test_red_goes_first_and_the_bots_take_turns():
    board = play_game(scripted_bot([3, 3, 3, 3]), scripted_bot([0, 1, 2]))
    assert board.moves == [3, 0, 3, 1, 3, 2, 3]
    assert board.winner == "red"


def test_yellow_can_win():
    board = play_game(scripted_bot([0, 1, 0, 1]), scripted_bot([3, 3, 3, 3]))
    assert board.winner == "yellow"


def test_a_full_board_ends_in_a_draw():
    moves = [0] * 6 + [1] * 6 + [2] * 6 + [6] + [3] * 6 + [4] * 6 + [5] * 6 + [6] * 5
    board = play_game(scripted_bot(moves[::2]), scripted_bot(moves[1::2]))
    assert board.is_draw
    assert len(board.moves) == ROWS * COLS


def test_random_games_always_finish_and_replay_to_the_same_result():
    for _ in range(1000):
        board = play_game(random_bot, random_bot)
        assert (board.winner is not None) != board.is_draw
        replay = Board()
        for col in board.moves:
            replay.drop(col)
        assert replay.winner == board.winner


def test_a_bot_that_picks_a_full_column_is_an_error():
    try:
        play_game(lambda board: 0, lambda board: 0)
    except ValueError as error:
        assert "column 0" in str(error)
    else:
        assert False, "expected a ValueError"


if __name__ == "__main__":
    test_red_goes_first_and_the_bots_take_turns()
    test_yellow_can_win()
    test_a_full_board_ends_in_a_draw()
    test_random_games_always_finish_and_replay_to_the_same_result()
    test_a_bot_that_picks_a_full_column_is_an_error()
    print("All simulation tests passed")
