"""Grip-anchored painted weapons shared by all tabletop poses."""

from functools import lru_cache
from pathlib import Path

import pygame as pg

from carrion.rendering.hands import bracer, fist

V = pg.Vector2
ATLAS = Path(__file__).resolve().parents[3] / "assets/characters/weapons.png"

# Horizontal cell edges, silhouette width at normal scale and grip fractions.
SPECS = {
    "Claymore": (0, 286, 25, 0.50, 0.82),
    "Short sword": (286, 541, 21, 0.50, 0.79),
    "Spear": (541, 720, 12, 0.5, 0.70),
    "Axe": (720, 1026, 21, 0.21, 0.80),
    "Mace": (1026, 1272, 20, 0.5, 0.80),
    "Bow": (1272, 1536, 20, 0.70, 0.5),
}


@lru_cache(maxsize=6)
def source(name: str) -> pg.Surface:
    sheet = atlas()
    left, right, *_ = SPECS[name]
    area = sheet.subsurface((left, 0, right - left, sheet.get_height()))
    return area.subsurface(area.get_bounding_rect(min_alpha=110))


@lru_cache(maxsize=1)
def atlas() -> pg.Surface:
    return pg.image.load(str(ATLAS))


@lru_cache(maxsize=80)
def scaled(name: str, width: int, height: int, mirror: bool) -> pg.Surface:
    # Rotate at double resolution to preserve fine edges on diagonal blades.
    pic = pg.transform.smoothscale(source(name).premul_alpha(), (2 * width, 2 * height))
    return pg.transform.flip(pic, True, False) if mirror else pic


def place(
    s: pg.Surface,
    name: str,
    anchor: V,
    up: V,
    height: int,
    mirror: bool = False,
    boss: bool = False,
) -> None:
    _, _, width, gx, gy = SPECS[name]
    width = round(width * 1.32) if boss else width
    if mirror:
        gx = 1 - gx
    if name == "Spear":
        gy = 0
    centre = anchor + up * ((gy - 0.5) * height) + up.rotate(90) * ((0.5 - gx) * width)
    pic = scaled(name, width, height, mirror)
    rotated = pg.transform.rotozoom(pic, -V(0, -1).angle_to(up), 0.5)
    s.blit(rotated, rotated.get_rect(center=centre), special_flags=pg.BLEND_PREMULTIPLIED)


def bow_frame(s: pg.Surface, hand: V, direction: V, nock: V | None = None) -> None:
    up = direction.rotate(-90)
    top = hand - direction * 12 + up * 30
    bottom = hand - direction * 12 - up * 30
    pg.draw.aalines(
        s, (250, 222, 164), False, [top, nock if nock is not None else (top + bottom) / 2, bottom]
    )
    place(s, "Bow", hand, up, 62)


def blade(
    s: pg.Surface,
    grip: V,
    axis: V,
    length: float,
    weapon: str,
    boss: bool,
    pole: float = 0,
    *,
    facing: int = 1,
    shoulder: V | None = None,
) -> None:
    if weapon == "Spear":
        tip = grip + axis * length
        place(s, weapon, tip, axis, round(pole or length + 24))
    else:
        sword = weapon in ("Claymore", "Short sword")
        if weapon == "Claymore":
            rear = grip - axis * (15 if boss else 12)
            if shoulder is not None:
                elbow = shoulder.lerp(rear, .26) + V(-9 * facing, 13)
                pg.draw.line(s, (35, 29, 26), shoulder, elbow, 12)
                pg.draw.line(s, (75, 70, 62), shoulder, elbow, 9)
                pg.draw.circle(s, (38, 32, 30), elbow, 6)
                pg.draw.circle(s, (112, 102, 86), elbow, 4)
                bracer(s, elbow, rear)
        anchor = grip + axis * 2 if sword else grip
        place(s, weapon, anchor, axis, round(length / SPECS[weapon][4]), facing < 0, boss)
        if sword:
            end = rear if weapon == "Claymore" else grip
            pommel = end - axis * (10 if boss else 8)
            pg.draw.line(s, (39, 25, 20), anchor, pommel, 5)
            pg.draw.line(s, (141, 88, 51), anchor, pommel, 2)
            pg.draw.circle(s, (46, 32, 21), pommel, 4)
            pg.draw.circle(s, (177, 127, 63), pommel, 3)
            pg.draw.circle(s, (250, 218, 147), pommel - V(1, 1), 1)
            if weapon == "Claymore":
                fist(s, rear, axis, facing, boss, support=True)
