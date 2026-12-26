from pathlib import Path

import pygame

from board import COLS, ROWS, Board

CELL = 90
HOLE_RADIUS = 38
MARGIN = 60
FALL_MS = 250
WIN_LINE_MS = 400
WIN_LINE_WIDTH = 14
CARD_DELAY_MS = 500  # time to see the finished line before the card covers it
DIMMED = 0.4  # how strong the other pieces look after a win; 1 turns dimming off
FONTS = Path(__file__).parent / "fonts"

BOARD_RECT = pygame.Rect(MARGIN, MARGIN, COLS * CELL, ROWS * CELL)
PANEL_RECT = pygame.Rect(BOARD_RECT.right + 40, MARGIN, 260, BOARD_RECT.height)
HEADER_HEIGHT = 48
MOVE_ROW_HEIGHT = 23  # small enough for all 21 rows of a full game
WINDOW_SIZE = (PANEL_RECT.right + MARGIN, BOARD_RECT.bottom + MARGIN)

CARD_RECT = pygame.Rect(0, 0, 460, 260)
CARD_RECT.center = BOARD_RECT.center
CARD_HEADER = 64
CLOSE_RECT = pygame.Rect(CARD_RECT.right - 40, CARD_RECT.top, 40, 40)
REMATCH_RECT = pygame.Rect(0, 0, 160, 42)
REMATCH_RECT.midbottom = (CARD_RECT.centerx, CARD_RECT.bottom - 22)
SIDE_REMATCH_RECT = REMATCH_RECT.copy()
SIDE_REMATCH_RECT.midtop = (PANEL_RECT.centerx, PANEL_RECT.bottom + 9)

BACKGROUND = pygame.Color("#141B27")
BOARD_COLOR = pygame.Color("#2F3E50")
BOARD_LIT = pygame.Color("#40546B")
PANEL_COLOR = pygame.Color("#1C2635")
STRIPE_COLOR = pygame.Color("#202D3D")
MOVE_BOX = pygame.Color("#40546B")
TEXT = pygame.Color("#E8EDF3")
MUTED_TEXT = pygame.Color("#8D9BAD")
PIECES = {"red": pygame.Color("#E76576"), "yellow": pygame.Color("#F4C95D")}
WON = pygame.Color("#95C45F")
LOST = pygame.Color("#56657A")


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


def draw_text(screen, font, text, color, center):
    image = font.render(text, True, color)
    screen.blit(image, image.get_rect(center=center))


def rounded_rect(size, color, border_radius):
    """A rectangle with smooth rounded corners."""
    scale = 4  # drawn large then shrunk, which smooths the corners
    image = pygame.Surface((size[0] * scale, size[1] * scale), pygame.SRCALPHA)
    image.fill((color.r, color.g, color.b, 0))
    pygame.draw.rect(image, color, image.get_rect(), border_radius=border_radius * scale)
    return pygame.transform.smoothscale(image, size)


def make_button_image(font):
    image = rounded_rect(REMATCH_RECT.size, BOARD_LIT, border_radius=8)
    draw_text(image, font, "Rematch", TEXT, image.get_rect().center)
    return image


def make_card_image(winner, big_font, button):
    """The result card: red's half on the left, yellow's on the right. A winner of None is a draw."""
    width, height = CARD_RECT.size
    half = width // 2
    image = pygame.Surface(CARD_RECT.size, pygame.SRCALPHA)
    image.blit(rounded_rect(CARD_RECT.size, BOARD_LIT, border_radius=16), (0, 0))  # a thin edge around the card
    image.blit(rounded_rect((width - 4, height - 4), PANEL_COLOR, border_radius=14), (2, 2))

    if winner is None:
        draw_text(image, big_font, "Draw", MUTED_TEXT, (half, 36))
        image.blit(rounded_rect((width - 32, 4), LOST, border_radius=2), (16, CARD_HEADER - 2))

    square_y = CARD_HEADER + 66
    for player, left in (("red", 0), ("yellow", half)):
        won = player == winner
        color = WON if won else LOST
        if winner is not None:
            title = f"{player.capitalize()} {'Won!' if won else 'Lost'}"
            draw_text(image, big_font, title, WON if won else MUTED_TEXT, (left + half // 2, 36))
            line = rounded_rect((half - 32, 4), color, border_radius=2)
            image.blit(line, line.get_rect(center=(left + half // 2, CARD_HEADER)))

        for size, fill, radius in ((88, color, 18), (76, PIECES[player], 12)):  # the outline, then the square
            square = rounded_rect((size, size), fill, border_radius=radius)
            image.blit(square, square.get_rect(center=(left + half // 2, square_y)))

    result = {"red": "1-0", "yellow": "0-1", None: "½-½"}[winner]
    draw_text(image, big_font, result, TEXT, (half, square_y))
    x, y = CLOSE_RECT.centerx - CARD_RECT.left, CLOSE_RECT.centery - CARD_RECT.top
    pygame.draw.aaline(image, MUTED_TEXT, (x - 6, y - 6), (x + 6, y + 6), 3)
    pygame.draw.aaline(image, MUTED_TEXT, (x - 6, y + 6), (x + 6, y - 6), 3)
    image.blit(button, (REMATCH_RECT.left - CARD_RECT.left, REMATCH_RECT.top - CARD_RECT.top))
    return image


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


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Connect 4")
    title_font = pygame.font.Font(FONTS / "Montserrat-Bold.ttf", 18)
    # Segoe UI can't be shipped with the game, so computers without it use Microsoft's free lookalike.
    font = pygame.font.Font(pygame.font.match_font("segoeuisemibold") or FONTS / "Selawik-Semibold.ttf", 16)
    images = make_board_image(BOARD_COLOR), make_board_image(BOARD_LIT)
    big_font = pygame.font.Font(FONTS / "Montserrat-Bold.ttf", 22)
    button = make_button_image(title_font)
    cards = {winner: make_card_image(winner, big_font, button) for winner in ("red", "yellow", None)}
    clock = pygame.time.Clock()
    board = Board()
    fall_start = -FALL_MS
    card_visible = card_closed = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                rematch_rect = SIDE_REMATCH_RECT if card_closed else REMATCH_RECT
                if (card_visible or card_closed) and rematch_rect.collidepoint(event.pos):
                    board = Board()
                    card_visible = card_closed = False
                    # Ignores clicks for a moment, so a double-click doesn't also drop a piece.
                    fall_start = pygame.time.get_ticks()
                elif card_visible and CLOSE_RECT.collidepoint(event.pos):
                    card_visible, card_closed = False, True

                col = column_at(event.pos)
                landed = pygame.time.get_ticks() - fall_start >= FALL_MS
                if landed and col is not None and board.drop(col) is not None:
                    fall_start = pygame.time.get_ticks()

        hover_col = column_at(pygame.mouse.get_pos()) if pygame.mouse.get_focused() else None
        game_over = board.winner is not None or board.is_draw
        if game_over:
            hover_col = None
        since_drop = pygame.time.get_ticks() - fall_start
        fall_progress = min(since_drop / FALL_MS, 1)
        win_progress = min(max(since_drop - FALL_MS, 0) / WIN_LINE_MS, 1)
        card_ready = since_drop >= FALL_MS + WIN_LINE_MS + CARD_DELAY_MS
        card_visible = game_over and card_ready and not card_closed
        screen.fill(BACKGROUND)
        draw_board(screen, images, font, board, hover_col, fall_progress, win_progress)
        draw_moves(screen, title_font, font, board.moves)
        if card_visible:
            screen.blit(cards[board.winner], CARD_RECT)
        elif card_closed:
            screen.blit(button, SIDE_REMATCH_RECT)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
