import pygame

from board import Board
from bots import random_bot
from cards import (
    CARD_RECT, CLOSE_RECT, COMPUTER_RECT, EXIT_RECT, FRIEND_RECT, KEEP_RECT, MENU_RECT, REMATCH_RECT,
    SIDE_REMATCH_RECT, WATCH_RECT, Button, make_card_image, make_exit_card_image,
)
from drawing import column_at, draw_board, draw_moves, draw_title, make_board_image
from match import play_move
from theme import BACKGROUND, BOARD_COLOR, BOARD_LIT, BOARD_RECT, FONTS, MARGIN, PANEL_RECT

FALL_MS = 300
BOT_PAUSE_MS = 500  # how long a bot waits after the last piece lands
WIN_LINE_MS = 400
CARD_DELAY_MS = 500  # time to see the finished line before the card covers it
CARD_IN_MS = 500  # how long the card takes to fade and slide in
CARD_SLIDE = 24
HOVER_MS = 100  # how long a button takes to grow
DOUBLE_CLICK_MS = 300  # after a button, the board ignores clicks this long, so a double-click can't drop a piece

WINDOW_SIZE = (PANEL_RECT.right + MARGIN, BOARD_RECT.bottom + MARGIN)

ARROW = pygame.Cursor(pygame.SYSTEM_CURSOR_ARROW)
HAND = pygame.Cursor(pygame.SYSTEM_CURSOR_HAND)


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Connect 4")
    title_font = pygame.font.Font(FONTS / "Montserrat-Bold.ttf", 18)
    # Segoe UI can't be shipped with the game, so computers without it use Microsoft's free lookalike.
    font = pygame.font.Font(pygame.font.match_font("segoeuisemibold") or FONTS / "Selawik-Semibold.ttf", 16)
    images = make_board_image(BOARD_COLOR), make_board_image(BOARD_LIT)
    big_font = pygame.font.Font(FONTS / "Montserrat-Bold.ttf", 22)
    logo_font = pygame.font.Font(FONTS / "Montserrat-Bold.ttf", 48)
    button_fonts = title_font, pygame.font.Font(FONTS / "Montserrat-Bold.ttf", 19)
    friend_button = Button("Play a friend", FRIEND_RECT, *button_fonts)
    computer_button = Button("Play with Computer", COMPUTER_RECT, *button_fonts)
    watch_button = Button("Watch two Bots play", WATCH_RECT, *button_fonts)
    menu_button = Button("Menu", MENU_RECT, *button_fonts)
    continue_button = Button("Continue", KEEP_RECT, *button_fonts)
    exit_button = Button("Exit game", EXIT_RECT, *button_fonts)
    rematch_button = Button("Rematch", REMATCH_RECT, *button_fonts)
    start_buttons = friend_button, computer_button, watch_button
    all_buttons = *start_buttons, menu_button, continue_button, exit_button, rematch_button
    cards = {winner: make_card_image(winner, big_font, rematch_button.image) for winner in ("red", "yellow", None)}
    exit_card = make_exit_card_image(big_font, font)
    clock = pygame.time.Clock()
    view = "menu"  # "menu", "game", or "confirm" while asking before leaving a game
    bots = {}  # the bot playing each color; a color without one is played by clicking
    board = Board()
    fall_start = -FALL_MS
    button_clicked_at = -DOUBLE_CLICK_MS
    card_progress = 0  # 0 is hidden, 1 is fully in and clickable
    card_closed = False
    buttons = []  # the ones that can be clicked right now
    frame_ms = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                now = pygame.time.get_ticks()
                clicked = next((button for button in buttons if button.rect.collidepoint(event.pos)), None)
                if clicked:
                    buttons = []
                    button_clicked_at = now
                    unfinished = board.moves and board.winner is None and not board.is_draw
                    if clicked is menu_button and unfinished:
                        view = "confirm"
                    elif clicked is continue_button:
                        view = "game"
                    else:
                        board = Board()
                        card_closed = False
                        fall_start = now  # so a bot pauses before the first move too
                        view = "menu" if clicked in (menu_button, exit_button) else "game"
                        if clicked is friend_button:
                            bots = {}
                        elif clicked is computer_button:
                            bots = {"yellow": random_bot}
                        elif clicked is watch_button:
                            bots = {"red": random_bot, "yellow": random_bot}
                elif card_progress == 1 and CLOSE_RECT.collidepoint(event.pos):
                    card_closed = True
                elif view == "game" and board.turn not in bots:
                    col = column_at(event.pos)
                    ready = now - fall_start >= FALL_MS and now - button_clicked_at >= DOUBLE_CLICK_MS
                    if ready and col is not None and board.drop(col) is not None:
                        fall_start = now

        game_over = board.winner is not None or board.is_draw
        bot_ready = pygame.time.get_ticks() - fall_start >= FALL_MS + BOT_PAUSE_MS
        if view == "game" and board.turn in bots and not game_over and bot_ready:
            play_move(board, bots)
            fall_start = pygame.time.get_ticks()

        mouse = pygame.mouse.get_pos() if pygame.mouse.get_focused() else (-1, -1)
        hover_col = column_at(mouse)
        game_over = board.winner is not None or board.is_draw
        if game_over or view != "game" or board.turn in bots:
            hover_col = None
        since_drop = pygame.time.get_ticks() - fall_start
        fall_progress = min(since_drop / FALL_MS, 1)
        win_progress = min(max(since_drop - FALL_MS, 0) / WIN_LINE_MS, 1)
        card_progress = 0
        if game_over and not card_closed:
            card_progress = min(max(since_drop - FALL_MS - WIN_LINE_MS - CARD_DELAY_MS, 0) / CARD_IN_MS, 1)

        rematch_button.rect = SIDE_REMATCH_RECT if card_closed else REMATCH_RECT
        if view == "menu":
            buttons = start_buttons
        elif view == "confirm":
            buttons = [continue_button, exit_button]
        elif card_closed or card_progress == 1:
            buttons = [menu_button, rematch_button]
        else:
            buttons = [menu_button]
        hovered = next((button for button in buttons if button.rect.collidepoint(mouse)), None)
        over_close = card_progress == 1 and CLOSE_RECT.collidepoint(mouse)
        step = frame_ms / HOVER_MS
        for button in all_buttons:
            change = step if button is hovered else -step
            button.hover_progress = min(max(button.hover_progress + change, 0), 1)
        cursor = HAND if hovered or over_close else ARROW
        if pygame.mouse.get_cursor() != cursor:
            pygame.mouse.set_cursor(cursor)

        screen.fill(BACKGROUND)
        if view == "menu":
            draw_title(screen, logo_font)
        else:
            draw_board(screen, images, font, board, hover_col, fall_progress, win_progress)
            draw_moves(screen, title_font, font, board.moves)
        if view == "confirm":
            menu_button.draw(screen)  # still visible, but not clickable
            screen.blit(exit_card, CARD_RECT)
        if card_progress > 0:
            eased = 1 - (1 - card_progress) ** 2
            card = cards[board.winner]
            card.set_alpha(round(255 * eased))
            screen.blit(card, CARD_RECT.move(0, round(CARD_SLIDE * (1 - eased))))
        for button in buttons:
            button.draw(screen)
        pygame.display.flip()
        frame_ms = clock.tick(60)


if __name__ == "__main__":
    main()
