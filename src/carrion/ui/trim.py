"""Cached leather panels with inset brass trim."""

from functools import lru_cache
from random import Random

import pygame as pg


@lru_cache(maxsize=64)
def leather(w: int, h: int, lit: bool = False) -> pg.Surface:
    s = pg.Surface((w, h))
    rng = Random(31)
    for y in range(h):
        n = round(14 * (1 - y / h)) + 15 * lit
        pg.draw.line(s, (29 + n, 24 + n * 3 // 4, 21 + n // 2), (0, y), (w - 1, y))
    for _ in range(w * h // 7):
        x, y = rng.randrange(w), rng.randrange(h)
        delta = rng.randrange(-9, 10)
        s.set_at((x, y), tuple(max(0, min(255, c + delta)) for c in s.get_at((x, y))[:3]))
    for i, c in enumerate(
        ((12, 10, 9), (215, 170, 91) if lit else (139, 106, 67), (66, 48, 31), (17, 14, 11))
    ):
        pg.draw.rect(s, c, s.get_rect().inflate(-2 * i, -2 * i), 1, 5)
    for x in (6, w - 7):
        for y in (6, h - 7):
            pg.draw.circle(s, (86, 56, 29), (x, y), 2)
            pg.draw.circle(s, (218, 179, 116), (x, y - 1), 1)
    return s
