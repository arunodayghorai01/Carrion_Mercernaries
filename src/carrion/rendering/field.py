import math
import random

import pygame as pg

from carrion.combat.duel import BOARD, ROCKS, TILES
from carrion.combat.gear import ARMOUR
from carrion.rendering.tithebreaker import boss_sprite

D = pg.draw
GOLD = (226, 187, 112)
BLUE = (86, 201, 198)
RED = (241, 104, 77)
INK = (18, 22, 25)


def point(p):
    x, y = p
    return 173 + 108 * x + 54 * (y % 2), 270 + 60 * y


def hexagon(p, k=1):
    x, y = point(p)
    return [
        (x + i * k, y + j * k)
        for i, j in [(0, -40), (54, -20), (54, 20), (0, 40), (-54, 20), (-54, -20)]
    ]


def landscape():
    s = pg.Surface((2560, 1440))
    r = random.Random(71)
    for y in range(1440):
        D.line(
            s, (max(29, 200 - y), max(34, 150 - y // 2), max(33, 106 - y // 3)), (0, y), (2560, y)
        )
    D.circle(s, (248, 207, 136), (1280, 152), 48)
    for layer, c in enumerate([(115, 94, 76), (77, 75, 66), (47, 54, 50), (29, 37, 36)]):
        for x in range(-10, 2600, 14):
            y = int(152 + layer * 37 - 70 * abs(x - 1280) / 640) + r.randrange(30)
            h = r.randrange(24, 89)
            for j in range(4):
                w = 7 + j * 4
                t = y - h + j * h // 5
                D.polygon(s, c, [(x, t), (x - w, t + h // 2), (x + w, t + h // 2)])
            D.rect(s, c, (x - 7, y, 15, 1440 - y))
    for x, y in [(64, 370), (2370, 199), (37, 509), (2450, 424), (2410, 466), (106, 247)]:
        D.rect(s, INK, (x, y - 86, 9, 91))
        D.rect(s, INK, (x - 20, y - 66, 50, 8))
    for p in sorted(BOARD, key=lambda p: p[1]):
        x, y = point(p)
        D.polygon(s, (19, 23, 22), [(a, b + 12) for a, b in hexagon(p)])
        v = r.randrange(-7, 8)
        kind = TILES[p]
        base = {
            "Water": (48, 91, 103),
            "Woods": (47, 70, 46),
            "Ridge": (135, 112, 68),
            "Mud": (104, 68, 49),
        }.get(kind, (80, 85, 58))
        D.polygon(s, tuple(z + v for z in base), hexagon(p, 0.98))
        D.lines(
            s, (112 + v, 104 + v, 76 + v), False, hexagon(p, 0.95)[4:] + hexagon(p, 0.95)[:2], 2
        )
        for _ in range(42):
            a, b = x + r.randrange(-42, 42), y + r.randrange(-20, 21)
            D.line(
                s, r.choice([(61, 65, 48), (103, 98, 71)]), (a, b), (a + r.randrange(2, 8), b), 2
            )
            if r.random() < 0.12:
                D.line(s, (44, 53, 42), (a, b), (a - 3, b - 8), 2)
        if kind == "Water":
            for _ in range(16):
                a, b = x + r.randint(-37, 23), y + r.randint(-18, 18)
                D.line(s, (108, 160, 165), (a, b), (a + r.randint(6, 19), b), 2)
        if kind == "Mud":
            for dx, dy in [(-30, 6), (0, -13), (-5, 14)]:
                D.ellipse(s, (69, 45, 34), (x + dx, y + dy, 30, 7))
                D.line(s, (159, 113, 78), (x + dx + 5, y + dy + 6), (x + dx + 20, y + dy + 6))
        if kind == "Ridge":
            for h in [0, 10, 20]:
                D.lines(
                    s,
                    (213, 176, 100),
                    False,
                    [(x - 26, y + h - 3), (x, y + h - 17), (x + 26, y + h - 3)],
                    4,
                )
        if kind == "Woods":
            for dx, dy in [(0, -9), (-22, 9), (20, 15)]:
                a, b = x + dx, y + dy
                D.rect(s, (46, 33, 24), (a - 3, b - 15, 6, 21))
                for h, w in [(0, 18), (-10, 14), (-20, 10)]:
                    D.polygon(s, (21, 42, 36), [(a - w, b + h), (a, b + h - 24), (a + w, b + h)])
                    D.polygon(s, (80, 115, 73), [(a - w, b + h), (a, b + h - 24), (a, b + h - 6)])
        if p in ROCKS:
            for a, b, w in [(x, y, 30), (x - 20, y + 8, 16), (x + 18, y + 9, 12)]:
                D.polygon(
                    s,
                    (45, 46, 43),
                    [
                        (a - w, b),
                        (a - w // 2, b - w),
                        (a + 9, b - w - 4),
                        (a + w, b - 5),
                        (a + 8, b + 6),
                    ],
                )
                D.polygon(
                    s,
                    (126, 121, 101),
                    [(a - w, b), (a - w // 2, b - w), (a + 9, b - w - 4), (a, b - 11)],
                )
    return s


def pose(positions, moving, route, progress):
    """Return foot positions and facing vectors for the current movement segment."""
    feet = [pg.Vector2(point(p)) for p in positions]
    if moving is not None:
        step = progress * (len(route) - 1)
        k = min(int(step), len(route) - 2)
        start, end = (pg.Vector2(point(cell)) for cell in route[k : k + 2])
        feet[moving] = start.lerp(end, step - k)
    headings = [feet[1] - feet[0], feet[0] - feet[1]]
    if moving is not None:
        headings[moving] = end - start
    return feet, headings


def equipped(
    i,
    f,
    t,
    walking=False,
    swing=0,
    heading=None,
    *,
    body_only=False,
    braced=None,
    hide_weapon=False,
):
    if not f.hp:
        t = 0
    left = bool(i) if heading is None else heading.x < 0 or (heading.x == 0 and bool(i))
    slope = 0 if heading is None else (1 if heading.y > 0 else -1 if heading.y < 0 else 0)
    if f.boss:
        return boss_sprite(f, t, walking, left, slope, body_only)
    style = "Short sword" if f.arm.style == "Peasant" else f.arm.style
    suit = f.suit if f.armour else "Unarmoured"
    shield = f.offhand if f.shield else "None"
    sprite = knight(
        i,
        t,
        walking,
        swing,
        f.guard,
        not f.hp,
        style,
        suit,
        shield,
        f.armour,
        slope,
        body_only,
        f.wall if braced is None else braced,
        hide_weapon,
    )
    return pg.transform.flip(sprite, left, False)


def knight(
    i,
    t,
    walking,
    swing,
    guard,
    dead,
    kind,
    suit,
    shield,
    integrity,
    slope,
    body_only=False,
    braced=False,
    hide_weapon=False,
):
    s = pg.Surface((48, 48), pg.SRCALPHA)
    c = [BLUE, RED][i]
    dark = [(26, 93, 101), (132, 43, 34)][i]
    steel = (155, 159, 151)
    light = (228, 218, 188)

    def box(x, y, w, h, col):
        D.rect(s, col, (x, y, w, h))

    step = round(math.sin(t * 23) * 3) if walking else 0
    for x, d in [(17, step), (24, -step)]:
        box(x + d, 32, 6, 10, INK)
        box(x + d, 35, 5, 3, steel)
        box(x + d, 40, 8, 3, INK)
    y = round(math.sin(t * 3)) + abs(step) // 2
    D.polygon(s, dark, [(17, 20 + y), (25, 22), (20, 37), (6, 36), (12, 30)])
    box(15, 18 + y, 16, 17, INK)
    box(17, 20 + y, 12, 13, dark)
    box(24, 21 + y, 3, 12, c)
    box(16, 27 + y, 14, 3, (75, 49, 32))
    box(23, 27 + y, 3, 3, GOLD)
    box(17, 7 + y, 14, 13, INK)
    box(19, 5 + y, 10, 4, INK)
    box(18, 9 + y, 12, 9, steel)
    box(20, 7 + y, 8, 3, light)
    box(25, 8 + y, 3, 11, light)
    box(22, 12 + y, 9, 3, INK)
    box(17, 18 + y, 14, 3, c)
    box(15, 8 + y, 3, 9, dark)
    box(29, 21 + y, 7, 6, steel)
    metal = (142, 162, 173)
    palette = {
        "Leather": (141, 84, 49),
        "Gambeson": (191, 151, 90),
        "Brigandine": (115, 60, 46),
        "Chainmail": (103, 119, 126),
        "Plate": metal,
    }
    if suit == "Unarmoured":
        box(17, 6 + y, 13, 12, (200, 133, 81))
        box(16, 5 + y, 14, 5, (73, 45, 31))
        box(25, 12 + y, 3, 2, INK)
    else:
        col = palette[suit]
        box(15, 20 + y, 16, 13, col)
        box(16, 6 + y, 15, 5, col)
        if suit == "Plate":
            box(12, 18 + y, 22, 6, metal)
            box(12, 18 + y, 22, 2, light)
            box(25, 22 + y, 2, 9, light)
            box(16, 10 + y, 16, 2, light)
            box(19, 3 + y, 7, 3, c)
        elif suit in ("Brigandine", "Chainmail"):
            for dy in range(21, 33, 3):
                for dx in range(16, 31, 3):
                    box(dx, dy + y, 2, 1, GOLD if suit == "Brigandine" else light)
        elif suit == "Gambeson":
            for dx in range(17, 31, 4):
                box(dx, 20 + y, 1, 13, (112, 77, 42))
        else:
            D.line(s, GOLD, (16, 21 + y), (29, 32 + y), 2)
        box(15, 30 + y, 16, 2, INK)
        if integrity * 2 < ARMOUR[suit].durability:
            D.lines(s, INK, False, [(28, 20 + y), (23, 24 + y), (26, 25 + y), (22, 29 + y)], 2)
    if body_only or hide_weapon:
        pass
    elif kind == "Mace":
        tip = (34 + int(swing * 8), 10 + y + int(swing * 14))
        D.line(s, GOLD, (30, 31 + y), tip, 3)
        D.circle(s, INK, tip, 6)
        D.circle(s, metal, tip, 5)
        D.line(s, light, (tip[0], tip[1] - 5), (tip[0], tip[1] + 5), 2)
    elif kind == "Archer":
        D.arc(s, GOLD, (20, 9 + y, 23, 33), -1.5, 1.5, 3)
        D.lines(s, light, False, [(32, 9 + y), (30 - int(swing * 9), 25 + y), (32, 41 + y)])
        D.line(s, light, (23, 25 + y), (47, 25 + y), 2)
        box(17, 6 + y, 13, 6, dark)
    elif kind == "Spearman" and braced and not dead:
        grip = pg.Vector2(34, 26 + y)
        axis = pg.Vector2(7, -40).normalize().rotate(20)
        across = axis.rotate(90)
        tip = grip + axis * 25
        base = tip - axis * 8
        D.line(s, INK, grip - axis * 16, base, 4)
        D.line(s, GOLD, grip - axis * 16, base, 2)
        D.polygon(s, light, [tip, base - across * 3, base + across * 3])
        D.polygon(s, steel, [tip, base, base + across * 3])
    elif kind == "Spearman":
        tip = (37 + int(9 * swing), 2 + y + int(20 * swing))
        D.line(s, GOLD, (30 - int(12 * swing), 42 + y), tip, 2)
        D.polygon(s, light, [tip, (tip[0] - 5, tip[1] + 7), (tip[0] + 2, tip[1] + 8)])
    elif kind == "Axeman":
        tip = (34 + int(swing * 8), 10 + y + int(swing * 14))
        D.line(s, GOLD, (30, 31 + y), tip, 3)
        D.polygon(
            s,
            steel,
            [
                (tip[0] - 6, tip[1] - 4),
                (tip[0] + 5, tip[1] - 6),
                (tip[0] + 5, tip[1] + 6),
                (tip[0] - 6, tip[1] + 3),
            ],
        )
        box(18, 8 + y, 13, 4, dark)
    else:
        angle = 0.18 + swing * 1.55
        blade = 12 if kind == "Short sword" else 17
        for length, width, col in [(blade, 5, INK), (blade - 1, 3, light)]:
            D.line(
                s,
                col,
                (34, 25 + y),
                (34 + length * math.sin(angle), 25 + y - length * math.cos(angle)),
                width,
            )
        box(30, 23 + y, 10, 2, GOLD)
    if not body_only and not hide_weapon:
        box(32, 25 + y, 5, 4, INK)
    if not body_only and shield != "None":
        x = 22 if guard else 11
        D.circle(s, INK, (x + 5, 27 + y), 9)
        D.circle(s, GOLD, (x + 5, 27 + y), 8)
        D.circle(s, metal if shield == "Iron" else (102, 63, 38), (x + 5, 27 + y), 7)
        box(x + 4, 21 + y, 3, 13, c)
        box(x, 25 + y, 11, 3, c)
        box(x + 4, 26 + y, 3, 3, light)
    if slope < 0:
        # Show the back of the head and cloak while moving up the field.
        box(17, 10 + y, 11, 8, steel if suit != "Unarmoured" else (73, 45, 31))
        box(17, 16 + y, 11, 2, INK)
        box(18, 19 + y, 9, 6, dark)
        box(19, 20 + y, 7, 1, c)
    elif slope > 0:
        box(20, 13 + y, 10, 2, INK)
        box(23, 13 + y, 2, 2, steel if suit != "Unarmoured" else (200, 133, 81))
    if dead:
        s = pg.transform.rotate(s, 90)
    return pg.transform.scale(s, (96, 96))
