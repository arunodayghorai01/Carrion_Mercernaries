"""Orthographic hex columns. World Z is the combat elevation."""

from random import Random

import pygame as pg

from carrion.combat.battlefield import Board
from carrion.combat.duel import TILES, Cell, adjacent, height

D = pg.draw
SOIL = {
    "Grass": (122, 132, 72),
    "Ridge": (177, 152, 86),
    "Woods": (74, 97, 56),
    "Rock": (103, 103, 74),
    "Mud": (136, 101, 66),
    "Water": (52, 111, 123),
}
CORNERS = ((0, -40), (54, -20), (54, 20), (0, 40), (-54, 20), (-54, -20))
RISE = 19


def point(p: Cell, tiles: dict[Cell, str] = TILES) -> tuple[int, int]:
    x, y = p
    return 173 + 108 * x + 54 * (y % 2), 270 + 60 * y - RISE * height(tiles, p)


def hexagon(p: Cell, k: float = 1, tiles: dict[Cell, str] = TILES) -> list[tuple[int, int]]:
    x, y = point(p, tiles)
    corners = list(CORNERS)
    if k < 1:
        # Trace the exposed top only. Higher foreground neighbours can
        # obscure different amounts of the left and right half.
        def overlap(dx: int) -> int:
            front = p[0] + dx, p[1] + 1
            if front not in tiles:
                return 0
            return max(0, RISE * (height(tiles, front) - height(tiles, p)))

        right = overlap(p[1] % 2)
        left = overlap(p[1] % 2 - 1)
        corners[2:5] = [(54, 20 - right), (0, 40 - right), (0, 40 - left), (-54, 20 - left)]
    return [(round(x + dx * k), round(y + dy * k)) for dx, dy in corners]


def pick(mouse: tuple[float, float], tiles: dict[Cell, str] = TILES) -> Cell | None:
    x, y = mouse
    # Test visible caps in reverse paint order. The two forward faces
    # extend to the common foundation, hidden by nearer cells.
    row = round((y - 270) / 60)
    for j in range(min(15, row + 1), max(-1, row - 2), -1):
        i = round((x - 173 - 54 * (j % 2)) / 108)
        p = i, j
        if p not in tiles:
            continue
        a, b = point(p, tiles)
        dx = abs(x - a)
        reach = 40 - dx * 20 / 54
        if dx <= 54 and b - reach <= y <= 270 + 60 * j + 36 + reach:
            return p
    return None


def shade(rgb: tuple[int, int, int], n: int) -> tuple[int, int, int]:
    return tuple(max(0, min(255, v + n)) for v in rgb)


def stone(s: pg.Surface, x: int, y: int, w: int, h: int, c: tuple[int, int, int]) -> None:
    left = (x - w, y)
    peak = (x - w // 3, y - h)
    edge = (x + w // 2, y - h + 3)
    foot = (x, y + 5)
    D.polygon(s, shade(c, -45), [left, peak, edge, (x + w, y), foot])
    D.polygon(s, c, [left, peak, edge, (x, y - h // 3)])
    D.polygon(s, shade(c, -20), [left, (x, y - h // 3), foot])
    D.line(s, shade(c, 33), peak, edge, 2)


def pine(s: pg.Surface, x: int, y: int, h: int, r: Random) -> None:
    D.ellipse(s, (43, 61, 36), (x - 9, y - 5, 36, 12))
    D.rect(s, (54, 39, 25), (x - 3, y - 18, 6, 21))
    for i in range(4):
        w = h * (8 - i) // 23
        v = y - 8 - i * h // 6
        top = (x, v - h // 2)
        D.polygon(s, (26, 52 + i * 4, 38), [(x - w, v), top, (x + w, v), (x, v + 4)])
        D.polygon(s, (58 + i * 5, 82 + i * 6, 44), [(x - w, v), top, (x - 2, v - 6)])
        for k in range(4):
            a = x - r.randint(1, w)
            D.line(s, (90 + i * 6, 111 + i * 5, 59), (a, v), (a + 4, v - 7), 2)


def surface(s: pg.Surface, p: Cell, tiles: dict[Cell, str], r: Random) -> None:
    x, y = point(p, tiles)
    kind = tiles[p]
    if isinstance(tiles, Board) and tiles.objects.get(p) != "Rock":
        kind = "Ridge" if height(tiles, p) > 0 else "Grass" if tiles[p] == "Rock" else tiles[p]
    cap = hexagon(p, 1, tiles)
    depth = 36 + RISE * height(tiles, p)
    for i in (2, 3):
        a, b = cap[i : i + 2]
        face = (105, 75, 48) if i == 3 else (72, 51, 38)
        D.polygon(s, face, [a, b, (b[0], b[1] + depth), (a[0], a[1] + depth)])
        for u in range(0, 54, 3):
            xx = a[0] - u
            yy = a[1] + (b[1] - a[1]) * u // 54
            D.line(
                s, shade(face, r.randint(-19, 15)), (xx, yy), (xx - 1, yy + r.randint(5, depth)), 3
            )
        for h in range(5, depth, 9):
            for u in range(0, 49, 12):
                xx = a[0] - u
                yy = a[1] + (b[1] - a[1]) * u // 54 + h
                D.line(
                    s,
                    shade(face, r.randint(-24, 24)),
                    (xx, yy),
                    (xx - 9, yy + (b[1] - a[1]) // 6),
                    2,
                )
    base = shade(SOIL[kind], r.randint(-6, 6))
    D.polygon(s, base, cap)
    D.lines(s, shade(base, -21), False, cap[1:6], 2)
    D.lines(s, shade(base, 16), False, cap[5:] + cap[:2], 1)
    for _ in range(90):
        dx = r.randint(-48, 44)
        dy = 33 - abs(dx) * 20 // 54
        a, b = x + dx, y + r.randint(-dy, dy)
        D.line(
            s, shade(base, r.randint(-17, 14)), (a, b), (a + r.randint(2, 8), b), r.randint(1, 3)
        )
    # Ambient shade falls on the low side of the two rear banks.
    for edge, dx in ((5, p[1] % 2 - 1), (0, p[1] % 2)):
        rear = (p[0] + dx, p[1] - 1)
        drop = (height(tiles, rear) if rear in tiles else 0) - height(tiles, p)
        if drop <= 0 or rear not in tiles:
            continue
        a, b = cap[edge], cap[(edge + 1) % 6]
        for offset in range(6 * drop, 0, -1):
            c = shade(base, -42 + offset * 5 // drop)
            D.line(s, c, (a[0], a[1] + offset), (b[0], b[1] + offset), 2)
    if kind == "Water":
        for _ in range(16):
            a, b = x + r.randint(-40, 26), y + r.randint(-18, 18)
            D.line(s, (106, 167, 163), (a, b), (a + r.randint(5, 16), b), 2)
        D.lines(s, (161, 191, 164), False, cap[2:5], 2)
    elif kind == "Rock":
        for dx, dy, w, h in [(-17, -6, 18, 25), (11, 1, 23, 34), (-7, 12, 16, 15), (25, 13, 9, 10)]:
            stone(s, x + dx, y + dy, w, h, (147, 145, 120))
    elif kind == "Woods":
        for dx, dy in [(0, -6), (-23, 9), (19, 14)]:
            pine(s, x + dx, y + dy, r.randint(42, 63), r)
    elif kind == "Mud":
        for dx, dy in [(-25, 7), (3, -10), (10, 14)]:
            D.ellipse(s, (99, 73, 50), (x + dx - 12, y + dy, 28, 7))
            D.line(s, (174, 137, 92), (x + dx - 7, y + dy + 7), (x + dx + 12, y + dy + 7))
    else:
        for _ in range(r.randint(2, 5)):
            a, b = x + r.randint(-36, 36), y + r.randint(-18, 19)
            D.ellipse(s, shade(base, -18), (a - 7, b - 3, 20, 6))
            for k in range(9):
                v = a + r.randint(-6, 6)
                D.line(
                    s,
                    shade(base, r.choice([-48, -33, 28, 39])),
                    (v, b),
                    (v + r.randint(-5, 5), b - r.randint(4, 14)),
                    2,
                )
        if kind == "Ridge":
            for dx in (-30, -16, 22):
                stone(s, x + dx, y + 13, 7, 6, (181, 161, 115))


def paint(s: pg.Surface, tiles: dict[Cell, str], seed: int) -> None:
    r = Random(seed)
    for p in sorted(tiles, key=lambda q: (q[1], q[0])):
        surface(s, p, tiles, r)

    if isinstance(tiles, Board):
        details(s, tiles, r)


def details(s: pg.Surface, b: Board, r: Random) -> None:
    for width, col in [(49, (111, 93, 58)), (43, (178, 145, 91)), (29, (198, 164, 110))]:
        for p in sorted(b.roads):
            for q in adjacent(p, b):
                if q in b.roads and p < q:
                    D.line(s, col, point(p, b), point(q, b), width)
    for p in sorted(b.roads):
        x, y = point(p, b)
        for _ in range(35):
            a = x + r.randint(-46, 46)
            v = y + r.randint(-16, 16)
            D.line(s, (151, 118, 74), (a, v), (a + r.randint(2, 8), v), 1)
    for a, c in sorted(b.fences):
        x, y = point(a, b)
        u, v = point(c, b)
        x, y = (x + u) // 2, (y + v) // 2
        dx, dy = (0, 20) if a[1] == c[1] else (27, -10 if c[1] > a[1] else 10)
        for h in (4, 14):
            D.line(s, (65, 40, 22), (x - dx, y - dy - h), (x + dx, y + dy - h), 6)
            D.line(s, (189, 142, 82), (x - dx, y - dy - h - 2), (x + dx, y + dy - h - 2), 2)
        for m in (-1, 1):
            xx, yy = x + m * dx, y + m * dy
            D.rect(s, (76, 48, 31), (xx - 3, yy - 22, 7, 26))
            D.rect(s, (214, 175, 102), (xx - 3, yy - 22, 7, 3))
    for p in sorted(b.objects, key=lambda q: (q[1], q[0])):
        kind = b.objects[p]
        x, y = point(p, b)
        if kind == "Tree":
            D.ellipse(s, (54, 70, 40), (x - 34, y - 9, 79, 24))
            D.rect(s, (67, 43, 26), (x - 8, y - 53, 16, 59))
            D.line(s, (151, 104, 56), (x - 5, y - 47), (x - 5, y), 4)
            for dx, dy in [(-21, -42), (21, -42), (0, -62), (0, -36)]:
                for h, col in [(0, (32, 53, 34)), (-7, (53, 83, 40)), (-14, (83, 111, 47))]:
                    D.ellipse(s, col, (x + dx - 23, y + dy - 13 + h, 45, 32))
                for _ in range(9):
                    D.circle(
                        s,
                        r.choice([(110, 136, 60), (68, 99, 43)]),
                        (x + dx + r.randint(-16, 9), y + dy - r.randint(9, 24)),
                        r.randint(3, 7),
                    )
        if kind == "Shrub":
            for dx, dy in [(-13, 0), (12, 1), (0, -6)]:
                D.circle(s, (55, 76, 32), (x + dx, y + dy), 11)
                D.circle(s, (148, 159, 63), (x + dx - 3, y + dy - 5), 8)
                D.circle(s, (201, 171, 63), (x + dx - 6, y + dy - 7), 3)
        if kind in ("Cart", "Wreck"):
            if b.anchors[p] != p:
                continue
            x += 54
            intact = kind == "Cart"
            D.ellipse(s, (72, 59, 37), (x - 95, y - 12, 190, 30))
            for h in range(4):
                D.line(
                    s,
                    (84, 45, 24),
                    (x - 82, y - h * 7),
                    (x + 81, y - h * 7 if intact else y + h * 3),
                    7,
                )
                D.line(
                    s,
                    (161, 100, 56),
                    (x - 82, y - h * 7),
                    (x + 81, y - h * 7 if intact else y + h * 3),
                    2,
                )
            if intact:
                D.rect(
                    s,
                    (222, 191, 140),
                    (x - 80, y - 59, 160, 36),
                    border_top_left_radius=19,
                    border_top_right_radius=19,
                )
                for dx in (-68, -34, 0, 34, 68):
                    D.line(s, (116, 76, 42), (x + dx, y - 56), (x + dx, y - 21), 5)
            else:
                for dx in (-74, 22, 54):
                    D.line(s, (103, 62, 37), (x + dx, y + 7), (x + dx + 18, y - 18), 7)
            for dx in (-54, 54):
                v = y + 10 if not intact and dx > 0 else y
                D.circle(s, (47, 30, 19), (x + dx, v), 17)
                for j in (-10, 0, 10):
                    D.line(s, (179, 122, 70), (x + dx - j, v - 11), (x + dx + j, v + 11), 3)
                D.circle(s, (198, 153, 81), (x + dx, v), 5)
        if kind == "House":
            D.ellipse(s, (75, 65, 47), (x - 49, y - 16, 98, 43))
            if b.anchors[p][1] != p[1]:
                for dx in (-39, -21, 1, 20, 37):
                    stone(s, x + dx, y, 14, 12, (150, 138, 114))
                continue
            for dy in range(3):
                for ix in range(5):
                    if dy == 2 and ix in (1, 2):
                        continue
                    block = pg.Rect(x - 46 + ix * 18 + (dy % 2) * 6, y - 10 - dy * 14, 18, 15)
                    D.rect(s, (60, 50, 43), block)
                    D.rect(s, shade((137, 121, 99), r.randint(-20, 16)), block.inflate(-2, -2))
                    D.line(s, (195, 170, 136), block.topleft, block.topright, 2)
            D.line(s, (64, 39, 21), (x - 42, y - 35), (x - 15, y - 62), 7)
            D.line(s, (88, 50, 29), (x - 15, y - 62), (x + 28, y - 17), 7)
            for dx in (-28, 12, 30):
                stone(s, x + dx, y + 12, 9, 9, (150, 138, 114))
