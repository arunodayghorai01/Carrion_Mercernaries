"""Orthographic hex columns. World Z is the combat elevation."""

import json
from functools import cache
from pathlib import Path
from random import Random

import pygame as pg

from carrion.combat import native
from carrion.combat.battlefield import Board
from carrion.combat.duel import TILES, Cell, adjacent, height
from carrion.rendering import scenery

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
    if native.enabled and 0 <= x < 20 and 0 <= y < 16:
        return native.points(height(tiles, p))[16 * x + y]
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
    if native.enabled and len(tiles) == 320:
        return native.pick(tiles, mouse)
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
    if isinstance(tiles, Board):
        ground = {"Mud": "mud", "Water": "river", "Rock": "rocky-ground"}.get(kind, "grass-meadow")
        if tiles.objects.get(p) == "Tree":
            ground = "forest-floor"
        texture = scenery.ground(ground, r.randrange(16))
        if texture is not None:
            s.blit(texture, (x - 54, y - 40))
            if ground == "grass-meadow" and p not in tiles.roads and p not in tiles.objects:
                patch = Random((x << 16) + y)
                if patch.random() < 0.32:
                    dx, dy = patch.randint(-29, 29), patch.randint(-12, 12)
                    scenery.draw(s, "vegetation/ferns", x + dx, y + dy, 24, 15, mirror=dx < 0)
                    for _ in range(9):
                        xx = x + dx + patch.randint(-14, 14)
                        yy = y + dy + patch.randint(-6, 6)
                        D.line(s, (98, 109, 49), (xx, yy), (xx + 2, yy - 5), 2)
                        D.circle(
                            s,
                            patch.choice(((224, 186, 70), (206, 194, 158), (144, 115, 165))),
                            (xx + 2, yy - 5),
                            1,
                        )
            if kind == "Water" and r.random() < 0.6:
                scenery.draw(s, "vegetation/reeds", x - 27, y + 10, 23, 25)
            return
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
    elif kind == "Rock" and not isinstance(tiles, Board):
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
        if kind == "Ridge" and not isinstance(tiles, Board):
            for dx in (-30, -16, 22):
                stone(s, x + dx, y + 13, 7, 6, (181, 161, 115))


def paint(s: pg.Surface, tiles: dict[Cell, str], seed: int) -> None:
    r = Random(seed)
    for p in sorted(tiles, key=lambda q: (q[1], q[0])):
        surface(s, p, tiles, r)

    if isinstance(tiles, Board):
        details(s, tiles, r)
        scenery.sunlight(s, seed)


MODELS = Path(__file__).resolve().parents[3] / "assets/environment/models"


@cache
def models() -> dict[str, tuple[pg.Surface, tuple[int, int]]]:
    anchors = json.loads((MODELS / "anchors.json").read_text(encoding="utf8"))
    return {
        name: (pg.image.load(MODELS / (name + ".png")), tuple(anchor))
        for name, anchor in anchors.items()
    }


def prop(s: pg.Surface, name: str, x: int, y: int, scale: float = 1.0) -> None:
    sprite, (u, v) = models()[name]
    if scale != 1:
        sprite = pg.transform.smoothscale_by(sprite, scale)
    if name == "hill":
        if scale == 1:
            sprite = sprite.copy()
        sprite.set_alpha(145)
        s.blit(sprite, (x - round(u * scale), y - round(v * scale)))
        return
    width = round(sprite.get_width() * 0.82)
    shadow = pg.Surface((width, 26), pg.SRCALPHA)
    D.ellipse(shadow, (34, 25, 15, 100), shadow.get_rect())
    s.blit(shadow, (x - width // 2 + 6, y - 9))
    s.blit(sprite, (x - round(u * scale), y - round(v * scale)))


def road_texture(s: pg.Surface, b: Board, r: Random) -> None:
    links = [
        (pg.Vector2(point(p, b)), pg.Vector2(point(q, b)))
        for p in sorted(b.roads)
        for q in adjacent(p, b)
        if q in b.roads and p < q
    ]
    if links and scenery.road(108, 0) is not None:
        for a, z in links:
            segment = scenery.road(int(z.x - a.x), int(z.y - a.y))
            s.blit(segment, segment.get_rect(center=a.lerp(z, 0.5)))
        return
    for width, col in [(47, (105, 88, 54)), (42, (153, 125, 80)), (35, (180, 149, 99))]:
        for a, z in links:
            D.line(s, col, a, z, width)
            for end in (a, z):
                D.circle(s, col, end, width // 2)
    for a, z in links:
        normal = (z - a).normalize().rotate(90)
        for off in (-10, 10):
            for delta, col, width in [(1, (206, 168, 111), 4), (0, (124, 94, 60), 3)]:
                offset = normal * (off + delta)
                D.line(s, col, a + offset, z + offset, width)
        for _ in range(170):
            p = a.lerp(z, r.random()) + normal * r.uniform(-23, 23)
            col = r.choice([(206, 171, 111), (136, 105, 68), (169, 134, 89), (99, 80, 56)])
            D.line(s, col, p, p + (r.randint(1, 4), 0), r.choice([1, 1, 2]))


def fence_edge(a: Cell, c: Cell, b: Board) -> tuple[int, int, int, int]:
    """Project the shared edge at mean elevation, accounting for staggered rows."""
    x, y = point(a, b)
    u, v = point(c, b)
    if a[1] == c[1]:
        dx, dy = 0, 20
    else:
        dx, dy = 27, -10 if (u - x) * (c[1] - a[1]) > 0 else 10
    return (x + u) // 2, (y + v) // 2, dx, dy


def details(s: pg.Surface, b: Board, r: Random) -> None:
    road_texture(s, b, r)
    for p in sorted(b):
        if b.heights[p] > 0 and p not in b.objects and p not in b.roads:
            x, y = point(p, b)
            if not scenery.draw(
                s,
                "landforms/hills",
                x,
                y,
                108,
                r.choice((61, 70, 76)),
                mirror=r.choice((True, False)),
                foot=0.61,
                shade=False,
            ):
                prop(s, "hill", x, y - 8, 0.78)
    for a, c in sorted(b.fences):
        x, y, dx, dy = fence_edge(a, c, b)
        for h in (4, 14):
            D.line(s, (65, 40, 22), (x - dx, y - dy - h), (x + dx, y + dy - h), 6)
            D.line(s, (189, 142, 82), (x - dx, y - dy - h - 2), (x + dx, y + dy - h - 2), 2)
        for m in (-1, 1):
            xx, yy = x + m * dx, y + m * dy
            D.rect(s, (76, 48, 31), (xx - 3, yy - 22, 7, 26))
            D.rect(s, (214, 175, 102), (xx - 3, yy - 22, 7, 3))
    footprints: dict[Cell, list[Cell]] = {}
    for p, anchor in b.anchors.items():
        footprints.setdefault(anchor, []).append(p)
    for p in sorted(b.objects, key=lambda q: (q[1], q[0])):
        kind = b.objects[p]
        x, y = point(p, b)
        if kind == "Tree":
            tree, w, h = r.choice(
                [
                    ("broadleaf-tree", 104, 98),
                    ("pine-tree", 58, 107),
                    ("broadleaf-tree", 89, 83),
                    ("dead-tree", 85, 85),
                ]
            )
            if not scenery.draw(
                s, "vegetation/" + tree, x, y, w, h, mirror=r.choice((True, False)), foot=0.87
            ):
                prop(s, "oak", x, y)
            else:
                scenery.draw(s, "vegetation/ferns", x - 20, y + 9, 31, 19)
        if kind == "Rock":
            rock = r.choice(("landforms/mountain", "rocks/outcrop", "rocks/boulder"))
            if not scenery.draw(s, rock, x, y, 102, 77, mirror=r.choice((True, False)), foot=0.71):
                prop(s, "peak", x, y, 0.88)
        if kind == "Shrub" and not scenery.draw(s, "vegetation/shrub", x, y, 55, 36):
            for dx, dy in [(-13, 0), (12, 1), (0, -6)]:
                D.circle(s, (55, 76, 32), (x + dx, y + dy), 11)
                D.circle(s, (148, 159, 63), (x + dx - 3, y + dy - 5), 8)
                D.circle(s, (201, 171, 63), (x + dx - 6, y + dy - 7), 3)
        if kind in ("House", "Cart", "Wreck") and b.anchors[p] == p:
            cells = footprints[p]
            points = [point(q, b) for q in cells]
            cx = sum(q[0] for q in points) // len(points)
            cy = sum(q[1] for q in points) // len(points)
            if kind == "House":
                large = len(cells) > 4
                name = "structures/ruined-farmhouse" if large else "structures/ruined-cottage"
                if scenery.draw(
                    s, name, cx, cy, 263 if large else 209, 180 if large else 157, foot=0.64
                ):
                    continue
                for a, c in points:
                    for _ in range(6):
                        stone(
                            s,
                            a + r.randint(-32, 32),
                            c + r.randint(-15, 15),
                            r.randint(6, 13),
                            9,
                            (119, 105, 87),
                        )
                prop(s, "ruin", cx, cy, 1.28 if len(cells) > 4 else 1.03)
            else:
                intact = kind == "Cart"
                name = "props/covered-cart" if intact else "props/broken-cart"
                if not scenery.draw(s, name, cx, cy, 159, 127 if intact else 95, foot=0.71):
                    prop(s, "wagon" if intact else "wreck", cx, cy)
