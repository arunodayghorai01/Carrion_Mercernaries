"""Render the animation reference sheet with Pygame. GIF export needs Pillow."""

import os
from copy import copy
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame as pg

from carrion.animation.attacks import V, animate
from carrion.animation.poses import draw_pose
from carrion.combat.duel import Fighter

CLIPS = (
    ("block", "Shield block"),
    ("parry", "Parry"),
    ("dodge", "Dodge"),
    ("stagger", "Stagger"),
    ("walk", "Walk"),
    ("run", "Sprint"),
    ("limp", "Limp"),
    ("panic", "Rout"),
    ("guard", "Guard"),
    ("wall", "Spearwall"),
    ("bow", "Bow reload"),
    ("injury", "Injury"),
    ("rest", "Rest"),
    ("slump", "Exhaustion"),
    ("yield", "Yield"),
    ("fall", "Collapse"),
)


def render(t: float) -> pg.Surface:
    screen = pg.Surface((800, 744))
    screen.fill("#141d20")
    title = pg.font.SysFont("Georgia", 26, bold=True)
    label = pg.font.SysFont("Segoe UI", 16, bold=True)
    screen.blit(title.render("The Carrion Company", True, "#f1dfab"), (24, 16))
    screen.blit(label.render("BATTLE MOTION   /   16 CLIPS", True, "#d5b875"), (548, 23))
    for index, (mode, caption) in enumerate(CLIPS):
        x = 103 + 198 * (index % 4)
        y = 176 + 168 * (index // 4)
        box = pg.Rect(x - 96, y - 116, 192, 161)
        pg.draw.rect(screen, "#253031", box, border_radius=7)
        screen.set_clip(box)
        pg.draw.ellipse(screen, "#121d20", (x - 47, y - 7, 94, 15))
        kind = {"wall": "Spearman", "bow": "Archer"}.get(mode, "Swordsman")
        old = Fighter((0, 0), kind)
        unit = copy(old)
        if mode == "fall":
            unit.hp = 0
        if mode == "yield":
            unit.lost = unit.allowed_to_flee = True
        if mode == "injury":
            unit.dismembered = True
            unit.shield = 0
            unit.bleeding = 3
        p = min(1, t * 1.23)
        if mode == "bow":
            animate(screen, 0, unit, V(x, y), V(x + 160, y - 38), p, False, True)
        else:
            at = t * 1.6 - 0.5 if mode in ("block", "parry", "dodge") else p
            draw_pose(screen, 0, unit, old, V(x, y), V(1, 0), t * 1.64, mode, at)
        screen.set_clip(None)
        name = label.render(caption, True, "#ebdfc9")
        screen.blit(name, name.get_rect(center=(x, y + 25)))
    return screen


def main() -> None:
    from PIL import Image

    pg.init()
    pg.display.set_mode((1, 1))
    frames = [
        Image.frombytes("RGB", (800, 744), pg.image.tobytes(render(i / 40), "RGB"))
        for i in range(40)
    ]
    path = Path(__file__).resolve().parents[2] / "docs" / "battle-motion.gif"
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=50, loop=0)
    with Image.open(path) as gif:
        print(path.name, gif.n_frames, gif.size)
    pg.quit()


if __name__ == "__main__":
    main()
