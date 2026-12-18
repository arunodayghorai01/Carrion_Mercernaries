import pygame as pg

from carrion.combat.duel import BOARD, LEVEL, TILES
from carrion.combat.skirmish import Battle
from carrion.rendering import terrain
from carrion.ui.skirmish import View, pick, point


def test_projection_matches_simulation():
    for p in BOARD:
        pos = terrain.point(p)
        assert terrain.pick(pos) == p
        assert pos[1] == 270 + 60 * p[1] - terrain.RISE * LEVEL.get(TILES[p], 0)
    for seed in range(10):
        tiles = Battle(seed).tiles
        for p in BOARD:
            assert pick(point(p, tiles), tiles) == p


def test_rear_cliff_and_front_water():
    tiles = dict.fromkeys(BOARD, "Grass")
    tiles[4, 4] = "Ridge"
    tiles[4, 5] = "Water"
    x, y = terrain.point((4, 4), tiles)
    assert terrain.pick((x + 26, y + 42), tiles) == (4, 4)
    assert terrain.pick((x + 26, y + 75), tiles) == (4, 5)
    assert terrain.pick((0, 0), tiles) is None


def test_camera_actions_preserve_target():
    b = Battle(42)
    v = View(b)
    pos = v.point(b.active.pos)
    v.handle(pg.event.Event(pg.MOUSEWHEEL, y=5), pos)
    assert v.zoom > 2
    assert v.pick(v.point(b.active.pos)) == b.active.pos
    v.handle(pg.event.Event(pg.MOUSEMOTION, buttons=(0, 1, 0), rel=(32, -20)), pos)
    assert v.pick(v.point(b.active.pos)) == b.active.pos
    v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_HOME), pos)
    assert v.point(b.active.pos) == pos and not b.commands
