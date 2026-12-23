"""Original Tithebreaker pixel layers. One pixel here is three world pixels."""

import math
from functools import lru_cache

import pygame as pg

INK = "#17151c"
BLACK = "#2a2229"
WINE = "#501c2d"
RED = "#922938"
FIRE = "#d94c39"
GOLD = "#d29a49"
BONE = "#f2d598"
SHADE = "#a67a55"
IRON = "#535362"
EDGE = "#abb1ac"


@lru_cache
def badge(rage: bool, design=None) -> pg.Surface:
    """Split crown and a snapped vertical link, used on both guard and bash."""
    s = pg.Surface((17, 17), pg.SRCALPHA)
    for r, c in [(8, INK), (7, EDGE), (6, IRON), (5, BLACK)]:
        pg.draw.circle(s, c, (8, 8), r)
    for x, y in [(8, 1), (8, 14), (1, 8), (14, 8)]:
        pg.draw.rect(s, GOLD, (x, y, 2, 2))
    if design:
        pg.draw.polygon(s, INK, [(1, 1), (15, 1), (15, 11), (8, 16), (1, 11)])
        pg.draw.polygon(s, design.trim, [(2, 2), (14, 2), (14, 10), (8, 15), (2, 10)])
        pg.draw.polygon(s, design.shadow, [(3, 3), (13, 3), (13, 10), (8, 14), (3, 10)])
        for y, row in enumerate(design.crest):
            for x, pixel in enumerate(row):
                if pixel == "#":
                    s.set_at((5 + x, 4 + y), design.glow if rage else design.mask)
    else:
        pg.draw.lines(
            s, FIRE if rage else GOLD, False, [(4, 6), (6, 9), (8, 5), (10, 9), (12, 6)], 2
        )
        pg.draw.line(s, BONE, (6, 11), (10, 11), 2)
    return pg.transform.scale(s, (51, 51))


def boss_sprite(f, t, walking, left, slope, body_only, gait=""):
    s = pg.Surface((58, 53), pg.SRCALPHA)

    def box(x, y, w, h, color):
        pg.draw.rect(s, color, (x, y, w, h))

    def poly(color, *points):
        pg.draw.polygon(s, color, points)

    rage = f.enraged
    if not f.hp:
        t = 0
    fast = gait in ("run", "panic")
    phase = math.sin(t * (25 if fast else 17)) if walking else 0
    step = round((6 if fast else 4) * phase)
    y = round(math.sin(t * 3)) - round(abs(phase) * 2) + (2 if f.guard else 0)
    gust = round(math.sin(t * 5) * 2) - (3 if walking else 0)
    # Torn standard worn as a cloak, with three uneven tails.
    poly(
        INK,
        (23, 19 + y),
        (36, 21 + y),
        (30, 39),
        (20, 42),
        (21, 37),
        (8 + gust, 41),
        (12 + gust, 35),
        (4 + gust, 36),
        (14, 26),
    )
    poly(
        WINE,
        (24, 19 + y),
        (29, 36),
        (21, 39),
        (23, 33),
        (11 + gust, 39),
        (15 + gust, 33),
        (7 + gust, 35),
        (16, 25),
    )
    poly(RED, (21, 22 + y), (24, 29), (13 + gust, 36), (17, 29), (10 + gust, 33))
    for x, d in [(21, -step), (30, step)]:
        if gait == "limp" and x == 21:
            d = round(d * 0.3)
        lift = (4 if fast else 2) if d > 1 else 0
        box(x + d, 32, 8, 13 - lift, INK)
        box(x + d + 1, 34, 6, 6, BLACK)
        box(x + d + 1, 37 - lift, 6, 2, SHADE)
        box(x + d, 41 - lift, 10, 4, INK)
        box(x + d + 2, 42 - lift, 7, 1, IRON)
    # Tunic, rope sash and tally marks.
    poly(INK, (17, 20 + y), (38, 19 + y), (37, 30 + y), (40, 36), (17, 36), (20, 29))
    box(21, 23 + y, 14, 10, BLACK)
    box(32, 21 + y, 3, 13, RED)
    for k in range(3):
        box(23 + k * 2, 25 + y, 1, 3, SHADE)
    box(19, 30 + y, 18, 2, SHADE)
    box(27, 29 + y, 5, 4, GOLD)
    box(28, 30 + y, 3, 2, INK)
    # Hood framing a bone mask and broken brass circlet.
    poly(
        INK,
        (15, 23 + y),
        (19, 11 + y),
        (24, 7 + y),
        (34, 7 + y),
        (40, 14 + y),
        (38, 23 + y),
        (30, 27 + y),
    )
    poly(
        WINE,
        (17, 22 + y),
        (21, 12 + y),
        (26, 9 + y),
        (34, 9 + y),
        (38, 17 + y),
        (36, 23 + y),
        (29, 25 + y),
    )
    poly(RED, (18, 22 + y), (23, 11 + y), (28, 9 + y), (24, 17 + y), (29, 24 + y))
    box(24, 12 + y, 14, 10, INK)
    if slope >= 0:
        box(27, 13 + y, 11, 7, SHADE)
        box(29, 13 + y, 9, 6, BONE)
        box(30, 18 + y, 6, 4, BONE)
        box(28, 15 + y, 5, 3, INK)
        box(35, 15 + y, 3, 3, INK)
        box(31, 16 + y, 2, 1, FIRE if rage else GOLD)
        box(36, 16 + y, 2, 1, FIRE if rage else GOLD)
        for x in (30, 32, 34):
            box(x, 20 + y, 1, 2, BLACK)
    else:
        box(23, 12 + y, 14, 9, WINE)
        box(25, 14 + y, 3, 6, RED)
    for x, h in [(21, 6), (25, 4), (30, 8), (35, 3), (38, 5)]:
        box(x, 12 + y - h, 3, h, INK)
        box(x + 1, 13 + y - h, 1, h, GOLD)
    box(21, 11 + y, 19, 2, GOLD)
    box(29, 10 + y, 4, 4, INK)
    box(30, 11 + y, 2, 2, FIRE)
    box(18, 22 + y, 19, 2, FIRE if rage else RED)
    d = f.design
    if d:
        # Hide the circlet and rebuild the head with a long marsh bird mask.
        s.fill((0, 0, 0, 0), (16, 0, 26, 15 + y))
        poly(INK, (17, 20 + y), (20, 10 + y), (26, 6 + y), (34, 6 + y), (40, 12 + y), (38, 22 + y))
        poly(
            d.shadow,
            (18, 19 + y),
            (22, 10 + y),
            (29, 7 + y),
            (37, 10 + y),
            (39, 15 + y),
            (36, 22 + y),
        )
        if d.antlers:
            for x, sign in ((24, -1), (35, 1)):
                pg.draw.lines(
                    s, d.trim, False, [(x, 12 + y), (x + sign * 6, 7 + y), (x + sign * 7, 3 + y)], 2
                )
                pg.draw.lines(
                    s,
                    d.mask,
                    False,
                    [(x + sign * 4, 9 + y), (x + sign * 3, 6 + y), (x + sign * 3, 3 + y)],
                    1,
                )
        if slope >= 0:
            poly(
                d.mask,
                (24, 11 + y),
                (37, 11 + y),
                (42, 19 + y),
                (36, 17 + y),
                (31, 22 + y),
                (27, 17 + y),
            )
            poly(INK, (26, 12 + y), (34, 14 + y), (32, 17 + y), (29, 16 + y))
            box(30, 14 + y, 3, 1, d.glow if not rage else FIRE)
            box(36, 13 + y, 2, 2, INK)
            poly(SHADE, (35, 15 + y), (41, 19 + y), (35, 18 + y))
        else:
            box(25, 13 + y, 8, 7, d.cloak)
        for k in range(3):
            box(17 - k, 20 + y + k * 2, 11, 2, d.mask if not k else d.cloak)
        if f.armour:
            box(22, 24 + y, 12, 6, IRON if f.suit not in ("Leather", "Gambeson") else SHADE)
            for j in range(3):
                box(22 + j * 4, 25 + y, 2, 4, d.trim)
        for old, new in ((WINE, d.shadow), (RED, d.cloak), (GOLD, d.trim)):
            pg.transform.threshold(s, s, pg.Color(old), (1, 1, 1, 1), pg.Color(new), 1, None, True)
        box(18, 22 + y, 19, 2, d.glow if rage else d.cloak)
    if not body_only:
        box(35, 24 + y, 7, 6, INK)
        box(36, 25 + y, 5, 3, IRON)
        if f.weapon in ("Axe", "Mace"):
            pg.draw.line(s, SHADE, (40, 28 + y), (47, 9 + y), 3)
            if f.weapon == "Axe":
                poly(INK, (42, 6 + y), (53, 8 + y), (52, 18 + y), (43, 14 + y))
                poly(EDGE, (43, 7 + y), (52, 9 + y), (51, 17 + y), (44, 13 + y))
                box(46, 8 + y, 2, 6, d.trim)
            else:
                pg.draw.circle(s, IRON, (47, 11 + y), 5)
                box(46, 7 + y, 2, 9, d.trim)
        else:
            poly(INK, (38, 25 + y), (44, 10 + y), (49, 7 + y), (49, 14 + y), (43, 26 + y))
            poly(EDGE, (39, 25 + y), (45, 11 + y), (48, 9 + y), (47, 14 + y), (42, 25 + y))
            pg.draw.line(s, BONE, (47, 11 + y), (42, 23 + y))
            box(36, 23 + y, 10, 2, GOLD)
        box(39, 25 + y, 3, 5, BLACK)
        box(17, 24 + y, 6, 6, IRON)
    sprite = pg.transform.scale(s, (174, 159))
    if f.shield and not body_only:
        sprite.blit(badge(rage, d), (75 if f.guard else 33, 56 + y * 3))
    if left:
        sprite = pg.transform.flip(sprite, True, False)
    if not f.hp:
        fallen = pg.transform.rotate(sprite, 90 if left else -90)
        sprite = pg.Surface((174, 159), pg.SRCALPHA)
        bounds = fallen.get_bounding_rect()
        fallen = fallen.subsurface(bounds)
        if bounds.height > 130:
            fallen = pg.transform.scale_by(fallen, 130 / bounds.height)
        sprite.blit(fallen, fallen.get_rect(midbottom=(87, 133)))
    return sprite
