import pygame

from board import COLS, ROWS, Board
from bots import random_bot
from cards import (
    CARD_RECT, CLOSE_RECT, COMPUTER_RECT, EXIT_RECT, FRIEND_RECT, KEEP_RECT, MENU_RECT, REMATCH_RECT,
    SIDE_REMATCH_RECT, WATCH_RECT, Button, make_card_image, make_exit_card_image,
)
from simulate import play_move
from theme import (
    BACKGROUND, BOARD_COLOR, BOARD_LIT, BOARD_RECT, CELL, FONTS, MARGIN, MOVE_BOX, MUTED_TEXT,
    PANEL_COLOR, PANEL_RECT, PIECES, STRIPE_COLOR, TEXT, draw_text,
)

HOLE_RADIUS = 38
FALL_MS = 300
BOT_PAUSE_MS = 500  # how long a bot waits after the last piece lands
WIN_LINE_MS = 400
WIN_LINE_WIDTH = 14
CARD_DELAY_MS = 500  # time to see the finished line before the card covers it
CARD_IN_MS = 500  # how long the card takes to fade and slide in
CARD_SLIDE = 24
HOVER_MS = 100  # how long a button takes to grow
DOUBLE_CLICK_MS = 300  # after a button, the board ignores clicks this long, so a double-click can't drop a piece
DIMMED = 0.4  # how strong the other pieces look after a win; 1 turns dimming off

HEADER_HEIGHT = 48
MOVE_ROW_HEIGHT = 23  # small enough for all 21 rows of a full game
WINDOW_SIZE = (PANEL_RECT.right + MARGIN, BOARD_RECT.bottom + MARGIN)

ARROW = pygame.Cursor(pygame.SYSTEM_CURSOR_ARROW)
HAND = pygame.Cursor(pygame.SYSTEM_CURSOR_HAND)


def make_board_image(color):
    """The board with see-through holes, so pieces can fall behind it."""
    scale = 4  # drawn large then shrunk, which smooths the hole edges
    image = pygame.Surface((BOARD_RECT.width * scale, BOARD_RECT.height * scale), pygame.SRCALPHA)
    see_through = (color.r, color.g, color.b, 0)
    image.fill(see_through)
    pygame.draw.rect(image, color, image.get_rect(), border_radius=36 * scale)
    for row in range(ROWS):
        for col in range(COLS):
            center = ((col + 0.5) * CELL * scale, (row + 0.5) * CELL * scale)
            pygame.draw.circle(image, see_through, center, HOLE_RADIUS * scale)
    return pygame.transform.smoothscale(image, BOARD_RECT.size)


def slot_center(row, col):
    return (BOARD_RECT.left + col * CELL + CELL // 2, BOARD_RECT.bottom - row * CELL - CELL // 2)


def column_at(pos):
    return (pos[0] - BOARD_RECT.left) // CELL if BOARD_RECT.collidepoint(pos) else None


def draw_win_line(screen, start, end):
    """A thick white line with fully rounded ends."""
    scale = 3  # drawn large then shrunk, so the line and its ends blend into one smooth shape
    radius = WIN_LINE_WIDTH / 2
    area = pygame.Rect(min(start.x, end.x), min(start.y, end.y), abs(start.x - end.x), abs(start.y - end.y))
    area.inflate_ip(WIN_LINE_WIDTH * 2, WIN_LINE_WIDTH * 2)
    image = pygame.Surface((area.width * scale, area.height * scale), pygame.SRCALPHA)
    image.fill((255, 255, 255, 0))

    a, b = (start - area.topleft) * scale, (end - area.topleft) * scale
    side = (b - a).normalize().rotate(90) * radius * scale
    pygame.draw.polygon(image, "white", (a + side, b + side, b - side, a - side))
    for center in (a, b):
        pygame.draw.circle(image, "white", center, radius * scale)
    screen.blit(pygame.transform.smoothscale(image, area.size), area)


def draw_board(screen, images, font, board, hover_col, fall_progress, win_progress):
    """fall_progress runs from 0 (just dropped) to 1 (landed) for the newest piece.

    win_progress then runs from 0 to 1 while the winning line is drawn.
    """
    newest = None
    if board.moves:
        col = board.moves[-1]
        newest = (max(row for row in range(ROWS) if board.grid[row][col]), col)

    # Slightly larger than the hole, so the board hides the piece's edge.
    radius = HOLE_RADIUS + 2
    winners = {cell for line in board.winning_lines for cell in line}
    dimming = 1 - (1 - DIMMED) * win_progress if winners else 1
    for row in range(ROWS):
        for col in range(COLS):
            if board.grid[row][col] and (row, col) != newest:
                color = PIECES[board.grid[row][col]]
                if (row, col) not in winners:
                    color = BACKGROUND.lerp(color, dimming)
                pygame.draw.circle(screen, color, slot_center(row, col), radius)

    if hover_col is not None and fall_progress == 1:
        row = board.landing_row(hover_col)
        if row is not None:
            faint = BACKGROUND.lerp(PIECES[board.turn], 0.3)
            pygame.draw.circle(screen, faint, slot_center(row, hover_col), radius)

    if newest:
        x, end_y = slot_center(*newest)
        start_y = BOARD_RECT.top - CELL // 2
        eased = fall_progress * fall_progress * (3 - 2 * fall_progress)
        center = (x, start_y + (end_y - start_y) * eased)
        pygame.draw.aacircle(screen, PIECES[board.grid[newest[0]][newest[1]]], center, radius)
        if not winners:  # the winning line replaces the dot
            pygame.draw.aacircle(screen, "white", center, 5)

    normal, lit = images
    screen.blit(normal, BOARD_RECT)
    if hover_col is not None:
        column = pygame.Rect(hover_col * CELL, 0, CELL, BOARD_RECT.height)
        screen.blit(lit, (BOARD_RECT.left + column.left, BOARD_RECT.top), column)

    if win_progress > 0:
        for line in board.winning_lines:
            start = pygame.Vector2(slot_center(*line[0]))
            draw_win_line(screen, start, start.lerp(slot_center(*line[-1]), win_progress))

    for col in range(COLS):
        color = TEXT if col == hover_col else MUTED_TEXT
        draw_text(screen, font, str(col + 1), color, (slot_center(0, col)[0], BOARD_RECT.bottom + 24))


def draw_moves(screen, title_font, font, moves):
    pygame.draw.rect(screen, PANEL_COLOR, PANEL_RECT, border_radius=16)
    header = pygame.Rect(PANEL_RECT.topleft, (PANEL_RECT.width, HEADER_HEIGHT))
    draw_text(screen, title_font, "Moves", TEXT, header.center)
    pygame.draw.line(screen, BOARD_COLOR, header.bottomleft, (header.right - 1, header.bottom))

    for index, col in enumerate(moves):
        turn, player = divmod(index, 2)
        y = header.bottom + 5 + turn * MOVE_ROW_HEIGHT + MOVE_ROW_HEIGHT // 2
        if player == 0:
            if turn % 2 == 1:  # rows 2, 4, 6...
                stripe = pygame.Rect(PANEL_RECT.left, y - MOVE_ROW_HEIGHT // 2, PANEL_RECT.width, MOVE_ROW_HEIGHT)
                pygame.draw.rect(screen, STRIPE_COLOR, stripe)
            draw_text(screen, font, f"{turn + 1}.", MUTED_TEXT, (PANEL_RECT.left + 36, y))
        center = (PANEL_RECT.left + 110 + player * 90, y)
        if index == len(moves) - 1:
            box = pygame.Rect(0, 0, 32, MOVE_ROW_HEIGHT - 1)
            box.center = center
            pygame.draw.rect(screen, MOVE_BOX, box, border_radius=4)
        draw_text(screen, font, str(col + 1), TEXT, center)


def draw_title(screen, font):
    """The start screen, apart from its buttons."""
    x = FRIEND_RECT.centerx
    for index, player in enumerate(("red", "yellow", "red", "yellow")):
        pygame.draw.aacircle(screen, PIECES[player], (x - 90 + index * 60, 190), 24)
    draw_text(screen, font, "Connect 4", TEXT, (x, 275))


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
