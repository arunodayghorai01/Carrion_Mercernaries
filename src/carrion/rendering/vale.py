"""Original regional scenery using the project's baked battlefield models."""

import itertools
from functools import lru_cache
from pathlib import Path
from random import Random

import pygame as pg

from carrion.campaign.overland import river


@lru_cache(None)
def model(name: str) -> pg.Surface:
    return pg.image.load(
        str(
            Path(__file__).resolve().parents[3]
            / "assets"
            / "environment"
            / "models"
            / (name + ".png")
        )
    )


def house(s: pg.Surface, x: int, y: int, h: int, roof: str, tower: bool) -> None:
    poly = pg.draw.polygon
    poly(s, "#535638", [(x - 20, y), (x + 6, y + 12), (x + h + 20, y - 4), (x + h, y - 21)])
    poly(s, "#dac59c", [(x - 20, y), (x, y + 10), (x, y - h + 10), (x - 20, y - h)])
    poly(s, "#75624e", [(x, y + 10), (x + 23, y - 2), (x + 23, y - h - 2), (x, y - h + 10)])
    for dx in (-15, -7, 6, 14):
        for dy in range(10, h, 15):
            pg.draw.rect(s, "#302921", (x + dx, y + 5 - abs(dx) // 2 - dy, 3, 7))
    y -= h
    top = (x, y - 42) if tower else (x - 11, y - 18)
    poly(s, roof, [top, (x - 24, y), (x, y + 12), (x + 26, y - 2), (x, y - 14)])
    poly(
        s,
        "#512f26",
        [top, (x, y + 12), (x + 26, y - 2)]
        if tower
        else [top, (x, y + 12), (x + 26, y - 2), (x + 14, y - 30)],
    )
    pg.draw.line(s, "#e3a468", top, (x - 24, y), 2)
    if tower:
        pg.draw.line(s, "#322b25", top, (x, y - 67), 2)
        poly(s, "#912b23", [(x, y - 67), (x + 25, y - 62), (x, y - 55)])


def landscape(towns: tuple[tuple[int, int], ...], roads: list[list[pg.Vector2]]) -> pg.Surface:
    r = Random(1387)
    s = pg.Surface((1920, 1280))
    s.fill("#93935b")
    for scale, alpha in ((160, 155), (52, 90), (15, 64), (4, 46)):
        layer = pg.Surface((1920 // scale, 1280 // scale))
        for y in range(layer.get_height()):
            for x in range(layer.get_width()):
                layer.set_at(
                    (x, y), r.choice(("#344e38", "#d3b776", "#596e45", "#ccd087", "#627645"))
                )
        shade = pg.transform.smoothscale(layer, s.get_size())
        shade.set_alpha(alpha)
        s.blit(shade, (0, 0))
    for _ in range(43000):
        x, y = r.randrange(1920), r.randrange(1280)
        pg.draw.line(s, r.choice(("#77814b", "#bcad6e", "#59683b")), (x, y), (x + 2, y - 2))
    for x, y in ((143, 763), (779, 676), (1480, 788), (559, 894), (1280, 471), (1650, 998)):
        for j in range(3):
            a = pg.Vector2(x + j * 49, y + j * 14)
            b, c = pg.Vector2(45, 13), pg.Vector2(-69, 69)
            pg.draw.polygon(
                s, r.choice(("#b19756", "#ae9154", "#79603d")), [a, a + b, a + b + c, a + c]
            )
            for k in range(10):
                u = a + b * (k / 10)
                pg.draw.line(s, "#d0b875", u, u + c, 2)
    water = [(river(y), y) for y in range(0, 1290, 3)]
    for col, w in (
        ("#495e43", 76),
        ("#b5ac83", 62),
        ("#709695", 53),
        ("#386875", 39),
        ("#366270", 27),
    ):
        pg.draw.lines(s, col, False, water, w)
    for _ in range(850):
        y = r.randrange(1280)
        x = river(y) + r.randrange(-22, 23)
        pg.draw.line(s, "#91b4ae", (x, y), (x + r.randrange(2, 9), y))
    mask = pg.Surface(s.get_size())
    for path in roads:
        pts = [2 * p for p in path]
        pg.draw.lines(mask, "white", False, pts, 48)
        for col, w in (("#76623e", 15), ("#b59866", 12), ("#cfb47e", 7)):
            pg.draw.lines(s, col, False, pts, w)
        for a, b in itertools.pairwise(pts):
            v = (b - a).normalize().rotate(90)
            for j in range(int(a.distance_to(b))):
                p = a.lerp(b, j / a.distance_to(b))
                if abs(p.x - river(p.y)) < 39:
                    pg.draw.line(
                        s, "#573d2a" if j % 5 == 0 else "#b68e61", p - v * 14, p + v * 14, 2
                    )
                    for k in (-14, 14):
                        pg.draw.circle(s, "#493422", p + v * k, 2)
    objects = []
    for cx, cy in (
        (60, 171),
        (260, 367),
        (396, 384),
        (773, 126),
        (897, 446),
        (78, 552),
        (444, 98),
        (466, 445),
        (852, 578),
        (744, 223),
        (145, 228),
        (695, 356),
    ):
        for _ in range(145):
            x, y = int(r.gauss(cx * 2, 93)), int(r.gauss(cy * 2, 55))
            if (
                not mask.get_rect().collidepoint(x, y)
                or mask.get_at((x, y)).r
                or abs(x - river(y)) < 45
            ):
                continue
            if any((x - 2 * u) ** 2 + (y - 2 * v) ** 2 < 12000 for u, v in towns):
                continue
            objects.append((y, x, r.choice(("pine", "pine", "oak")), r.randrange(31, 65)))
    for x, y in ((479, 222), (1750, 376), (810, 1320), (47, 952), (830, 123), (1431, 175)):
        for _ in range(14):
            objects.append(
                (
                    y + r.randrange(-60, 60),
                    x + r.randrange(-125, 125),
                    "peak",
                    r.randrange(116, 229),
                )
            )
    for y, x, name, h in sorted(objects):
        img = model(name)
        sprite = pg.transform.smoothscale(img, (int(h * img.get_width() / img.get_height()), h))
        s.blit(sprite, (x - sprite.get_width() // 2, y - int(h * 0.78)))
    for i, (u, v) in enumerate(towns):
        x, y = 2 * u, 2 * v
        for dx, dy in sorted(
            [(r.randrange(-66, 67), r.randrange(-37, 26)) for _ in range((6, 10, 4, 9, 6, 5)[i])],
            key=lambda p: p[1],
        ):
            house(
                s,
                x + dx,
                y + dy,
                r.randrange(15, 29),
                r.choice(("#a05534", "#c37b49", "#89744c")),
                False,
            )
        if i in (1, 2, 3):
            for dx in {1: (-39, 0, 39), 2: (0,), 3: (-23, 23)}[i]:
                house(s, x + dx, y, 80 if not dx else 43, "#625848", True)
        if i in (0, 5):
            house(s, x - 38, y, 43, "#a97644", False)
            for dx, dy in ((28, 22), (-28, 22), (28, -22), (-28, -22)):
                pg.draw.line(s, "#473629", (x - 39, y - 29), (x - 39 + dx, y - 29 + dy), 6)
                pg.draw.line(
                    s,
                    "#e6d6ab",
                    (x - 39 + dx // 3, y - 29 + dy // 3),
                    (x - 39 + dx, y - 29 + dy),
                    5,
                )
    return s
