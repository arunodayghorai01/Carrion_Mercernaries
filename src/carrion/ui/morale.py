"""Shared morale gauge. The cloth grows as resolve falls."""

import pygame as pg


def flag_width(morale: int) -> int:
    return 3 + round(23 * max(0, min(80, 90 - morale)) / 80)


def gauge(s: pg.Surface, x: int, y: int, morale: int, width: int = 92) -> None:
    cloth = flag_width(morale)
    pg.draw.line(s, (181, 156, 108), (x, y), (x, y + 17), 2)
    pg.draw.polygon(
        s, (246, 243, 231), [(x + 1, y), (x + cloth, y + 2), (x + cloth, y + 11), (x + 1, y + 9)]
    )
    pg.draw.rect(s, (61, 59, 56), (x + 32, y + 6, width - 32, 6))
    pg.draw.rect(
        s,
        (230, 225, 207) if morale >= 30 else (218, 108, 81),
        (x + 32, y + 6, round((width - 32) * morale / 100), 6),
    )
