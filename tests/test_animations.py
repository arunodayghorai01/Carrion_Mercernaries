from copy import deepcopy

import pygame as pg

from carrion.animation.attacks import V, animate, track
from carrion.combat.duel import Fighter
from carrion.combat.gear import BOSS, WEAPONS
from carrion.combat.warden import WARDEN


def test_all_attack_tracks(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pg.display.init()
    pg.display.set_mode((1, 1))
    try:
        canvas = pg.Surface((380, 300))
        for weapon in [*WEAPONS, BOSS, WARDEN]:
            f = Fighter((7, 7), weapon if weapon in (BOSS, WARDEN) else "Swordsman", weapon=weapon)
            old = deepcopy(f)
            for i in range(2):
                for dy in (-60, 0, 60):
                    poses = []
                    for skill in (False, True):
                        clip = track(f, skill)
                        assert 0 < clip.contact < 1
                        frames = set()
                        for t in (0, 0.22, clip.contact, 0.77, 0.99):
                            canvas.fill("black")
                            dx = (54 if dy else 108) * (1 - 2 * i)
                            animate(
                                canvas, i, f, V(190, 170), V(190 + dx, 132 + dy), t, skill, dy != 0
                            )
                            frames.add(hash(pg.image.tobytes(canvas, "RGB")))
                        assert len(frames) >= 4
                        poses.append(frames)
                    assert poses[0] != poses[1]
            assert old == f
    finally:
        pg.display.quit()
