"""The win, lose and draw card, and the Rematch button."""

import pygame

from theme import (
    BOARD_LIT, BOARD_RECT, BUTTON_GLOW, LOST, MUTED_TEXT, PANEL_COLOR, PANEL_RECT, PIECES, TEXT, WON, draw_text,
)

CARD_RECT = pygame.Rect(0, 0, 460, 260)
CARD_RECT.center = BOARD_RECT.center
CARD_HEADER = 64
CLOSE_RECT = pygame.Rect(CARD_RECT.right - 40, CARD_RECT.top, 40, 40)
REMATCH_RECT = pygame.Rect(0, 0, 160, 42)
REMATCH_RECT.midbottom = (CARD_RECT.centerx, CARD_RECT.bottom - 22)
SIDE_REMATCH_RECT = REMATCH_RECT.copy()
SIDE_REMATCH_RECT.midtop = (PANEL_RECT.centerx, PANEL_RECT.bottom + 9)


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


def make_hover_button_image(font):
    """The Rematch button while the mouse is over it: a bit bigger, fading from a lighter top."""
    image = rounded_rect(REMATCH_RECT.inflate(10, 4).size, pygame.Color("white"), border_radius=9)
    fade = pygame.Surface(image.get_size())
    for y in range(fade.height):
        fade.fill(BUTTON_GLOW.lerp(BOARD_LIT, y / (fade.height - 1)), (0, y, fade.width, 1))
    image.blit(fade, (0, 0), special_flags=pygame.BLEND_RGB_MULT)  # colors the button but keeps its rounded corners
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
