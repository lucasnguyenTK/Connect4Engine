"""Colors, sizes and helpers shared by everything drawn in the window."""

from pathlib import Path

import pygame

from board import COLS, ROWS

FONTS = Path(__file__).parent / "fonts"

CELL = 90
MARGIN = 60
BOARD_RECT = pygame.Rect(MARGIN, MARGIN, COLS * CELL, ROWS * CELL)
PANEL_RECT = pygame.Rect(BOARD_RECT.right + 40, MARGIN, 260, BOARD_RECT.height)

BACKGROUND = pygame.Color("#141B27")
BOARD_COLOR = pygame.Color("#2F3E50")
BOARD_LIT = pygame.Color("#40546B")
BUTTON_GLOW = pygame.Color("#546E8B")  # top of the Rematch button while hovering
PANEL_COLOR = pygame.Color("#1C2635")
STRIPE_COLOR = pygame.Color("#202D3D")
MOVE_BOX = pygame.Color("#40546B")
TEXT = pygame.Color("#E8EDF3")
MUTED_TEXT = pygame.Color("#8D9BAD")
PIECES = {"red": pygame.Color("#E76576"), "yellow": pygame.Color("#F4C95D")}
WON = pygame.Color("#95C45F")
LOST = pygame.Color("#56657A")


def draw_text(screen, font, text, color, center):
    image = font.render(text, True, color)
    screen.blit(image, image.get_rect(center=center))
