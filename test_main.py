"""Plays the real game loop with fake clicks and a fake clock, so no window opens and nothing waits."""

import os

os.environ["SDL_VIDEODRIVER"] = "dummy"

from unittest.mock import patch

import pygame

import main
from board import Board
from cards import CLOSE_RECT, COMPUTER_RECT, EXIT_RECT, FRIEND_RECT, KEEP_RECT, MENU_RECT, REMATCH_RECT, SIDE_REMATCH_RECT, WATCH_RECT
from drawing import slot_center

FRAME_MS = 16
WAIT = 200  # frames; long enough for a bot move, or for the result card to appear


def play(steps):
    """Run main(). `steps(boards)` yields a click position, or a number of frames to wait."""
    boards = []  # every Board the game makes, newest last
    now = 0
    waiting = 0

    class RecordedBoard(Board):
        def __init__(self):
            super().__init__()
            boards.append(self)

    class FakeClock:
        def tick(self, fps):
            nonlocal now
            now += FRAME_MS
            return FRAME_MS

    def next_frame():
        nonlocal waiting
        if waiting > 0:
            waiting -= 1
            return
        step = next(script, None)
        if step is None:
            pygame.event.post(pygame.event.Event(pygame.QUIT))
        elif isinstance(step, int):
            waiting = step
        else:
            pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=step))

    script = steps(boards)
    with (
        patch.object(main, "Board", RecordedBoard),
        patch.object(pygame.time, "Clock", FakeClock),
        patch.object(pygame.time, "get_ticks", lambda: now),
        patch.object(pygame.display, "flip", next_frame),
    ):
        main.main()


def column(col):
    return slot_center(0, col)


def test_friend_plays_both_colors_and_the_bot_never_moves():
    def steps(boards):
        yield FRIEND_RECT.center
        yield WAIT
        for col in (3, 4, 3):
            yield column(col)
            yield WAIT
        assert boards[-1].moves == [3, 4, 3]

    play(steps)


def test_computer_answers_each_move_and_ignores_clicks_on_its_turn():
    def steps(boards):
        yield COMPUTER_RECT.center
        yield WAIT
        assert boards[-1].moves == []
        yield column(3)
        yield 25  # the piece has landed, but the bot is still waiting
        yield column(5)
        yield 1
        assert boards[-1].moves == [3]
        yield WAIT
        assert len(boards[-1].moves) == 2

    play(steps)


def test_menu_buttons_do_not_drop_a_piece_behind_them():
    def steps(boards):
        yield column(0)  # the board isn't there yet
        yield FRIEND_RECT.center
        yield FRIEND_RECT.center  # a double-click
        yield WAIT
        assert boards[-1].moves == []

    play(steps)


def test_keep_playing_returns_to_the_same_game():
    def steps(boards):
        yield COMPUTER_RECT.center
        yield WAIT
        yield column(3)
        yield MENU_RECT.center  # during the bot's pause
        yield WAIT
        yield column(0)  # behind the card
        yield WAIT
        game = boards[-1]
        assert game.moves == [3]  # the bot waits too
        yield KEEP_RECT.center
        yield KEEP_RECT.center  # a double-click
        yield WAIT
        assert boards[-1] is game
        assert len(game.moves) == 2

    play(steps)


def test_exit_drops_the_game_and_the_other_mode_can_be_picked():
    def steps(boards):
        yield COMPUTER_RECT.center
        yield WAIT
        yield column(3)
        yield MENU_RECT.center
        yield 1
        yield EXIT_RECT.center
        yield WAIT
        assert boards[-1].moves == []
        yield FRIEND_RECT.center
        yield WAIT
        yield column(2)
        yield WAIT
        assert boards[-1].moves == [2]  # no bot any more

    play(steps)


def test_menu_does_not_ask_when_there_is_nothing_to_lose():
    def steps(boards):
        yield FRIEND_RECT.center
        yield WAIT
        yield MENU_RECT.center  # no moves yet
        yield 1
        yield FRIEND_RECT.center
        yield WAIT
        for col in (3, 0, 3, 0, 3, 0, 3):
            yield column(col)
            yield WAIT
        assert boards[-1].winner == "red"
        yield MENU_RECT.center  # already finished
        yield 1
        yield FRIEND_RECT.center
        yield WAIT
        yield column(6)
        yield WAIT
        assert boards[-1].moves == [6]

    play(steps)


def test_rematch_keeps_the_mode_from_the_card_and_the_side():
    def steps(boards):
        yield FRIEND_RECT.center
        yield WAIT
        for close_card in (False, True):
            for col in (3, 0, 3, 0, 3, 0, 3):
                yield column(col)
                yield WAIT
            if close_card:
                yield CLOSE_RECT.center
                yield 1
            yield (SIDE_REMATCH_RECT if close_card else REMATCH_RECT).center
            yield WAIT
            assert boards[-1].moves == []
        yield column(1)
        yield WAIT
        assert boards[-1].moves == [1]

    play(steps)


def test_two_bots_play_full_games_and_ignore_your_clicks():
    red_wins = [3, 0, 3, 0, 3, 0, 3]

    def steps(boards):
        yield WATCH_RECT.center
        yield 20
        assert boards[-1].moves == []  # red pauses before the first move too
        for _ in range(2):
            for _ in range(60):  # about 8 seconds
                yield column(6)
                yield 8
            assert boards[-1].moves == red_wins
            assert boards[-1].winner == "red"
            yield REMATCH_RECT.center
            yield 1
            assert boards[-1].moves == []

    with patch.object(main, "random_bot", lambda board: red_wins[len(board.moves)]):
        play(steps)


if __name__ == "__main__":
    test_friend_plays_both_colors_and_the_bot_never_moves()
    test_computer_answers_each_move_and_ignores_clicks_on_its_turn()
    test_menu_buttons_do_not_drop_a_piece_behind_them()
    test_keep_playing_returns_to_the_same_game()
    test_exit_drops_the_game_and_the_other_mode_can_be_picked()
    test_menu_does_not_ask_when_there_is_nothing_to_lose()
    test_rematch_keeps_the_mode_from_the_card_and_the_side()
    test_two_bots_play_full_games_and_ignore_your_clicks()
    print("All window tests passed")
