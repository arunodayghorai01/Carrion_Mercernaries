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


def test_field_drag_preserves_orders_and_captures_release() -> None:
    b = Battle(42)
    view = View(b)
    origin = view.point(b.active.pos)
    camera = view.camera.copy()
    down = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
    up = pg.event.Event(pg.MOUSEBUTTONUP, button=1)
    view.input_event(down, origin)
    view.input_event(
        pg.event.Event(pg.MOUSEMOTION, buttons=(1, 0, 0)), (origin[0] + 40, origin[1] - 35)
    )
    assert view.camera.x < camera.x and view.camera.y > camera.y
    assert not view.input_event(up, (45, 679))
    assert not b.commands and view.mode == ""
    view.input_event(pg.event.Event(pg.KEYDOWN, key=pg.K_HOME), origin)
    assert view.camera == camera


def test_small_pointer_motion_is_click_only_on_same_turn() -> None:
    from carrion.ui.runtime import FieldDrag
    from carrion.ui.skirmish import FIELD

    drag = FieldDrag()
    down = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
    up = pg.event.Event(pg.MOUSEBUTTONUP, button=1)
    assert drag.route(down, (5, 10), FIELD, 0)[0]
    for turn in (0, 1):
        assert not drag.route(down, (200, 200), FIELD, 0)[0]
        assert drag.route(up, (202, 203), FIELD, turn)[0] == (turn == 0)
    drag.route(down, (200, 200), FIELD, 0)
    assert drag.route(up, (206, 200), FIELD, 0) == (False, pg.Vector2(-6, 0))
