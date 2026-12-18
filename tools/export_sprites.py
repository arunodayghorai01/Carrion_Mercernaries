from carrion.combat import warden

"""Rebuild the transparent reference sheets using the same drawing code as the game."""

import os
from pathlib import Path

import pygame as pg

from carrion.animation.attacks import animate
from carrion.combat.duel import UNITS, Fighter
from carrion.combat.gear import BOSS
from carrion.rendering.field import equipped

ROOT = Path(__file__).resolve().parents[1]
ROSTER = [*UNITS, "Mace", BOSS, warden.WARDEN]
STATES = ("idle", "walk", "attack", "skill", "guard", "broken", "wounded", "defeat")
FRAMES = 16


def draw_pose(name: str, state: str, n: int) -> pg.Surface:
    f = Fighter((7, 7), "Swordsman", weapon="Mace") if name == "Mace" else Fighter((7, 7), name)
    s = pg.Surface((384, 192), pg.SRCALPHA)
    feet = pg.Vector2(114, 155)
    if state in ("attack", "skill"):
        reach = f.skill.reach if state == "skill" else f.arm.reach
        goal = feet + pg.Vector2({1: 108, 2: 178, 3: 211, 4: 215, 6: 240}[reach], -38)
        animate(s, 0, f, feet, goal, n / (FRAMES - 1), state == "skill", True)
    else:
        if state == "broken":
            f.shield = 0
        if state == "wounded":
            f.hp = f.hp // 2
            f.armour //= 3
        if state == "defeat":
            f.hp = 0
        f.guard = state == "guard"
        walking = state == "walk"
        t = n / FRAMES * 6.283185 / (17 if walking and f.boss else 23 if walking else 3)
        sprite = equipped(0, f, t, walking)
        anchor = (137 if f.boss else 86) if f.hp else (100 if f.boss else 53)
        s.blit(sprite, (feet.x - sprite.get_width() / 2, feet.y - anchor))
    return s


def export():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pg.display.init()
    pg.display.set_mode((1, 1))
    out = ROOT / "assets" / "sprites" / "original"
    out.mkdir(exist_ok=True, parents=True)
    for name in ROSTER:
        sheet = pg.Surface((384 * FRAMES, 192 * len(STATES)), pg.SRCALPHA)
        for j, state in enumerate(STATES):
            for n in range(FRAMES):
                frame = draw_pose(name, state, n)
                bounds = frame.get_bounding_rect()
                if not pg.Rect(1, 1, 382, 190).contains(bounds):
                    print("Check edges", name, state, n, bounds)
                sheet.blit(frame, (384 * n, 192 * j))
        pg.image.save(sheet, out / (name.lower().replace(" ", "_") + ".png"))
    pg.display.quit()


if __name__ == "__main__":
    export()
