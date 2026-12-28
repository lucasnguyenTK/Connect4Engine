"""Draws the board, the moves panel and the start screen title."""

import pygame

from board import COLS, ROWS
from cards import FRIEND_RECT
from theme import (
    BACKGROUND, BOARD_COLOR, BOARD_RECT, CELL, MOVE_BOX, MUTED_TEXT, PANEL_COLOR, PANEL_RECT, PIECES,
    STRIPE_COLOR, TEXT, draw_text,
)

HOLE_RADIUS = 38
WIN_LINE_WIDTH = 14
DIMMED = 0.4  # how strong the other pieces look after a win; 1 turns dimming off
HEADER_HEIGHT = 48
MOVE_ROW_HEIGHT = 23  # small enough for all 21 rows of a full game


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
