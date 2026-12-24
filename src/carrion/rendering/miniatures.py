"""Painted waist-up pieces. The base stays on the board while the torso pitches."""

from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import pygame as pg

from carrion.combat.duel import Fighter
from carrion.combat.gear import BOSS
from carrion.combat.skirmish import NAMES
from carrion.rendering.hands import bracer, fist
from carrion.rendering.weapons import blade, bow_frame

D = pg.draw
V = pg.Vector2
BRASS = (171, 132, 77)
LIGHT = (242, 214, 153)
INK = (19, 15, 13)
SIDES = ((55, 139, 178), (177, 53, 38))
ATLAS = Path(__file__).resolve().parents[3] / "assets/characters/company-busts.png"


RECRUITS = {name: 8 + i for i, name in enumerate(NAMES[0] + NAMES[1])}


def model(f: Fighter) -> int:
    if f.design:
        return 7
    if f.kind == BOSS:
        return 6
    if f.callsign in RECRUITS:
        return RECRUITS[f.callsign]
    return {"Claymore": 0, "Spear": 1, "Bow": 2, "Axe": 3, "Short sword": 4, "Mace": 5}[f.weapon]


@lru_cache(maxsize=2)
def atlas(recruits: bool = False) -> pg.Surface:
    return pg.image.load(str(ATLAS.with_name("recruits.png") if recruits else ATLAS))


@lru_cache(maxsize=96)
def art(index: int, left: bool, size: int, close: bool = False) -> pg.Surface:
    sheet = atlas(index >= 8)
    rows = 4 if index >= 8 else 2
    w, h = sheet.get_size()
    col, row = index % 4, (index - 8 if index >= 8 else index) // 4
    rect = pg.Rect(col * w // 4, row * h // rows, w // 4, h // rows)
    cell = sheet.subsurface(rect)
    bounds = cell.get_bounding_rect(min_alpha=120)
    if close:
        edge = round(min(bounds.size) * (0.86 if index == 7 else 0.76))
        bounds = pg.Rect(bounds.centerx - edge // 2, bounds.top, edge, edge)
    cut = cell.subsurface(bounds)
    out = pg.transform.smoothscale(cut, (size, size))
    return pg.transform.flip(out, True, False) if left else out


@lru_cache(maxsize=64)
def portrait(index: int, side: int, size: int) -> pg.Surface:
    s = pg.Surface((size, size))
    s.fill((33, 26, 22))
    for i in range(size // 2, 0, -1):
        c = 95 - round(110 * i / size)
        D.circle(s, (c, c * 4 // 5, c * 3 // 5), (size // 2, size // 2), i)
    s.blit(art(index, bool(side), size - 4, True), (2, 2))
    D.rect(s, BRASS, s.get_rect(), 1)
    D.line(s, LIGHT, (2, 1), (size - 3, 1))
    D.line(s, SIDES[side], (2, size - 3), (size - 3, size - 3), 2)
    return s


@lru_cache(maxsize=32)
def pedestal(side: int, width: int, active: bool = False) -> pg.Surface:
    w = width * 2
    s = pg.Surface((w + 20, w // 2 + 26), pg.SRCALPHA)
    mid = V(s.get_rect().center)

    def ring(dy, inset, c):
        D.ellipse(
            s,
            c,
            (
                10 + inset,
                mid.y - w * 0.18 + dy + inset * 0.36,
                w - 2 * inset,
                w * 0.36 - 0.72 * inset,
            ),
        )

    ring(10, -6, (10, 8, 5, 125))
    ring(7, 0, INK)
    ring(5, 2, (85, 54, 27))
    ring(2, 1, LIGHT if active else BRASS)
    ring(0, 3, INK)
    ring(-2, 5, SIDES[side])
    ring(-3, 12, LIGHT if active else (184, 151, 95))
    ring(-4, 15, (43, 36, 28))
    for j in range(7):
        theta = 0.25 + j * (pi - 0.5) / 6
        D.circle(
            s, LIGHT, mid + V((w / 2 - 9) * cos(theta), (w / 2 - 9) * 0.36 * sin(theta) - 2), 2
        )
    return pg.transform.smoothscale_by(s, 0.5)


def base(
    s: pg.Surface, feet: V, side: int, width: int, active: bool = False, alpha: float = 1.0
) -> None:
    disc = pedestal(side, width, active)
    if alpha < 1:
        disc = disc.copy()
        disc.set_alpha(round(255 * alpha))
    s.blit(disc, disc.get_rect(center=feet))


@lru_cache(maxsize=32)
def shield(side: int, iron: bool, size: int) -> pg.Surface:
    s = pg.Surface((120, 120), pg.SRCALPHA)
    for r, col in [
        (59, INK),
        (56, BRASS),
        (53, LIGHT),
        (51, (65, 43, 22)),
        (47, INK),
        (44, SIDES[side]),
    ]:
        D.circle(s, col, (60, 60), r)
    for y in range(18, 104, 5):
        half = int((43**2 - (y - 60) ** 2) ** 0.5)
        D.line(s, (255, 229, 170, 42) if y < 60 else (0, 0, 0, 60), (60 - half, y), (60 + half, y))
    for j in range(12):
        xy = V(60, 60) + V(0, 50).rotate(j * 30)
        D.circle(s, INK, xy, 4)
        D.circle(s, LIGHT, xy - V(1, 1), 2)
    for sign in (-1, 1):
        D.polygon(
            s,
            LIGHT,
            [
                (60 + sign * x, y)
                for x, y in [(0, 58), (37, 33), (26, 59), (17, 56), (21, 71), (0, 66)]
            ],
        )
    D.polygon(s, LIGHT, [(53, 48), (57, 32), (72, 40), (64, 43), (65, 70), (60, 93), (54, 67)])
    D.circle(s, INK, (60, 60), 13)
    D.circle(s, (146, 151, 144) if iron else (130, 77, 35), (60, 60), 10)
    D.circle(s, LIGHT, (57, 56), 4)
    return pg.transform.smoothscale(s, (size, size))


@lru_cache(maxsize=224)
def outfitted(index: int, left: bool, size: int, suit: str) -> pg.Surface:
    """Shade the existing folds and clip the material pattern to the body."""
    bust = art(index, left, size)
    if index in (6, 7) or suit == "Unarmoured":
        return bust
    cloth = bust.copy()
    tint = {
        "Gambeson": (182, 149, 95),
        "Leather": (154, 98, 62),
        "Chainmail": (133, 149, 166),
        "Brigandine": (126, 61, 42),
        "Plate": (169, 182, 189),
    }[suit]
    for y in range(size * 3 // 5, size):
        for x in range(size):
            r, g, b, a = cloth.get_at((x, y))
            if not a:
                continue
            depth = y - size * 0.61 - abs(x - size * 0.35) * 0.09
            if depth < 0:
                continue
            seam = int(depth + abs(x - size * 0.35) * 0.17)
            if suit == "Plate":
                relief = (38 if seam % 9 == 1 else -36 if seam % 9 == 0 else 0) + max(
                    0, 44 - abs(x - size * 0.28) * 4
                )
            elif suit == "Chainmail":
                relief = 35 if (x + seam // 2 * 2) % 4 < 2 and seam % 2 else -12
            elif suit == "Brigandine":
                relief = (
                    102
                    if seam % 6 == 1 and (x + seam // 6 * 4) % 8 == 0
                    else -16
                    if seam % 6 == 0
                    else 0
                )
            elif suit == "Gambeson":
                relief = -21 if (x + seam) % 9 == 0 or (x - seam) % 9 == 0 else 0
            else:
                relief = 35 if (x + seam) % 17 == 1 else -24 if (x + seam) % 17 == 0 else 0
            light = (r + g + b) / 330
            cloth.set_at((x, y), (*[max(0, min(255, round(light * c + relief))) for c in tint], a))
    return cloth


def armed(
    side: int,
    f: Fighter,
    t: float,
    walking: bool,
    heading: V | None,
    body_only: bool,
    braced: bool | None,
    hide_weapon: bool,
    hide_shield: bool,
    gait: str,
) -> pg.Surface:
    left = bool(side) if heading is None or not heading.x else heading.x < 0
    sign = -1 if left else 1
    size = 174 if f.boss else 96
    anchor = 137 if f.boss else 86
    s = pg.Surface((size, 159 if f.boss else size), pg.SRCALPHA)
    width = 124 if f.boss else 74
    speed = {"panic": 22, "run": 18, "limp": 9}.get(gait, 12)
    wave = sin(t * speed) if walking else 0
    lift = round(abs(wave) * (4 if gait in ("run", "panic") else 2)) if walking else 0
    bottom = anchor - 4 - lift
    centre = size // 2
    cut = outfitted(model(f), left, width, f.suit if f.armour else "Unarmoured")
    breath = round(sin(t * (4 if f.fatigue.ap <= 6 else 2)) * 1.2) if f.hp else 0
    if breath:
        cut = pg.transform.smoothscale(cut, (width, width + breath))
    s.blit(cut, cut.get_rect(midbottom=(centre + round(wave * 2), bottom)))
    if not body_only:
        pos = V(centre, bottom - width * 0.28)
        if not hide_weapon:
            offset = {"Bow": 36, "Mace": 31, "Axe": 27, "Claymore": 25}.get(f.weapon, 28)
            hand = pos + V(sign * (offset if not f.boss else width * 0.34), -3)
            bracer(s, pos + V(sign * width * 0.11, 6), hand)
            pole = f.weapon == "Spear"
            raised = f.wall if braced is None else braced
            tilt = {"Axe": 2, "Mace": 10, "Bow": 8, "Spear": 14}.get(f.weapon, 20)
            axis = V(0, -1).rotate(sign * ((8 if raised else tilt) + wave * 2))
            if f.weapon == "Bow":
                bow_frame(s, hand, axis.rotate(90) * sign)
            else:
                reach = {"Claymore": 55, "Short sword": 32, "Mace": 36, "Axe": 38, "Spear": 54}[
                    f.weapon
                ]
                blade(s, hand, axis, reach, f.weapon, f.boss, 75 if pole else 0, facing=sign, shoulder=pos)
            fist(s, hand, axis, sign, f.boss)
        if f.shield and not hide_shield:
            disc = shield(side, f.offhand == "Iron", round(width * 0.51))
            s.blit(disc, disc.get_rect(center=pos + V(sign * (3 if f.guard else -width * 0.27), 0)))
    if not f.hp:
        fallen = pg.transform.rotate(s, 90 * sign)
        s.fill((0, 0, 0, 0))
        s.blit(fallen, fallen.get_rect(center=s.get_rect().center))
    return s
