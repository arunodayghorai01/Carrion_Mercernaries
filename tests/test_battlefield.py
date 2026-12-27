"""Regression cases for the Living Battlefield."""

import pytest

from carrion.combat.battlefield import PRESETS, Board, connected, generate_field, ray, vision
from carrion.combat.duel import Fighter, adjacent, forecast
from carrion.combat.skirmish import EDGES, Battle, Command


def field():
    b = Battle(1, "Archer", preset=PRESETS[0])
    b.actor = 0
    b.order = list(range(len(b.units)))
    b.tiles = Board(PRESETS[0])
    for f, p in zip(b.units, [(2, 6), (7, 6), (7, 5), (19, 15)], strict=True):
        f.pos = p
    return b


def test_scout_reveals_but_cannot_lend_shot():
    b = field()
    b.tiles.place("Cart", [(4, 6), (5, 6)])
    assert 1 in b.known(0)
    assert 0 not in b.known(1)
    assert not b.play(Command(0, "skill", 1))
    assert b.ap[0] == 8 and not b.commands
    b.units[2].hp = 0
    assert 1 not in b.known(0)


def test_friendly_screen_and_enemy_obstruction():
    b = field()
    b.units[2].pos = (4, 6)
    assert 1 in b.known(0) and b.allowed(1, True)
    assert b.forecast(b.active, b.units[1], skill=True).hit == 90
    b.units[3].pos = (5, 6)
    assert not b.allowed(1, True)
    b.units[3].pos = (19, 15)
    b.units[2].pos = (4, 4)
    assert b.allowed(1, True)


def test_travel_and_sight():
    b = field()
    a, c = (2, 6), (3, 6)
    t = b.tiles
    t.fences.add((a, c))
    assert c not in adjacent(a, t) and a not in adjacent(c, t)
    assert t.clear(a, c) and not t.clear(c, a, melee=True)
    assert b.allowed(1, True)
    t.place("Tree", [(6, 6)])
    assert not t.clear(a, (7, 6))
    assert not t.clear((7, 6), a)
    t.place("Wreck", [(4, 5)])
    assert t.step((3, 5), (4, 5)) == 4
    with pytest.raises(ValueError):
        t.place("House", [(4, 5)])


def test_shrub_cost_only():
    b = field()
    a, e = b.units[:2]
    before = forecast(a, e, skill=True, tiles=b.tiles)
    b.tiles.place("Shrub", [e.pos])
    assert b.tiles.step((6, 6), e.pos) == 3
    assert before == forecast(a, e, skill=True, tiles=b.tiles)
    assert b.allowed(1, True)
    b.tiles.heights[e.pos] = 1
    assert b.tiles.step((6, 6), e.pos) == 6


def test_contact_and_last_ap():
    b = field()
    a = b.active
    b.units[2].pos = (0, 15)
    b.units[1].pos = (vision(a) + 4, 6)
    b.tiles.roads.update((x, 6) for x in range(10))
    assert not b.known(0)
    assert b.play(Command(0, "move", cell=(8, 6)))
    assert b.contact and a.pos == (4, 6) and b.ap[0] == 6
    b.ap[0] = 2
    assert b.play(Command(0, "move", cell=(5, 6)))
    assert b.actor == 0 and b.ap[0] == 1
    assert b.play(Command(0, "move", cell=(6, 6)))
    assert b.actor == 1


def test_class_and_equipment():
    f = Fighter((0, 0), "Archer", suit="Plate")
    assert vision(f) == 7
    f.suit = "Unarmoured"
    assert vision(f) == 10
    assert vision(Fighter((0, 0), "Peasant")) == 7


@pytest.mark.parametrize("preset", PRESETS)
def test_maps(preset):
    for seed in range(100):
        t, left, right = generate_field(seed, preset)
        assert len(set(left + right)) == 16
        assert all(t[p] != "Rock" for p in left + right)
        assert connected(t) and any(t[p] != "Rock" for p in EDGES)
        if t.roads:
            todo = [min(t.roads)]
            seen = set(todo)
            while todo:
                for q in adjacent(todo.pop(), t):
                    if q in t.roads and q not in seen:
                        seen.add(q)
                        todo.append(q)
            assert seen == t.roads
        for p, q in zip(left, right, strict=True):
            assert ray(p, q) == ray(q, p)[::-1]


def test_random_replay():
    b = Battle(42, preset="Random")
    replay = Battle(42, preset=b.preset)
    assert b.tiles.objects == replay.tiles.objects
    while not b.over:
        c = b.decide()
        assert b.play(c) and replay.play(c)
    assert b.log == replay.log and b.units == replay.units


def test_hidden_positions_and_pursuit():
    b = field()
    b.units[2].pos = (0, 15)
    b.units[1].pos = (14, 6)
    b.units[1].morale = b.units[3].morale = 0
    assert not b.can_end_battle
    paths = b.paths(full=True)
    plan = b.decide()
    b.units[1].pos = (16, 6)
    assert b.paths(full=True) == paths and b.decide() == plan


def test_playback_and_hidden_queue(monkeypatch):
    monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    import pygame as pg

    from carrion.ui.skirmish import View

    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pg.init()
    try:
        pg.display.set_mode((800, 450))
        traces = []
        for speed in (1, 2, 4):
            b = Battle(42, preset=PRESETS[0])
            v = View(b)
            assert v.order() == [i for i in b.order if i in b.living(0)]
            assert v.target(v.point(b.units[1].pos)) is None
            v.draw((0, 0))
            v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_v), (0, 0))
            assert v.shown(1) and not b.known(0)
            v.speed = speed
            for _ in range(5000):
                if b.over:
                    break
                v.update(0.1)
            assert b.over
            traces.append((b.commands, b.units, b.log, b.ap))
        assert traces[0] == traces[1] == traces[2]
    finally:
        pg.quit()


@pytest.mark.parametrize("preset", PRESETS)
def test_generation_fallback(monkeypatch, preset):
    from carrion.combat import battlefield

    retries = iter([False] * 12 + [True])
    monkeypatch.setattr(battlefield, "connected", lambda board: next(retries) and connected(board))
    t, left, right = generate_field(12, preset)
    assert connected(t) and len(set(left + right)) == 16

@pytest.mark.parametrize("high,normal,long", [(False, 12, 27), (True, 15, 30)])
def test_archer_pressure_and_elevation(high, normal, long):
    b = field()
    a, target, _, threat = b.units
    target.pos = (6, 6)
    threat.pos = (2, 5)
    b.tiles.heights[a.pos] = int(high)
    assert b.forecast(a, target).hit == normal
    shot = b.forecast(a, target, skill=True)
    assert shot.hit == long and shot.close and shot.high == high
    assert b.forecast(a, threat).hit == normal
    assert b.allowed(1, True)
    g = b.pair(1)
    assert g.play("skill")
    assert f"vs {long}%" in g.log[-1]
    threat.hp = 0
    assert b.forecast(a, target).hit == 40 + 10 * high


def test_pressure_scales_cover_threshold_once():
    b = field()
    a, target, _, threat = b.units
    target.pos, threat.pos = (6, 6), (2, 5)
    from carrion.combat.battlefield import edge
    b.tiles.fences.add(edge((5, 6), target.pos))
    shot = b.forecast(a, target)
    assert shot.hit == 9 and shot.prevented == 3
    assert shot.intercepted(10) and shot.intercepted(12) and not shot.intercepted(13)
    target.pos = (3, 6)
    assert b.forecast(a, target).hit == 12


@pytest.mark.parametrize("row", [6, 7])
def test_fence_rails_follow_all_shared_hex_edges(row):
    from carrion.rendering.terrain import CORNERS, fence_edge, point

    board = Board(PRESETS[0])
    origin = (8, row)

    def corners(cell):
        x, y = point(cell, board)
        return {(x + dx, y + dy) for dx, dy in CORNERS}

    neighbors = list(adjacent(origin, board))
    assert len(neighbors) == 6
    for other in neighbors:
        x, y, dx, dy = fence_edge(origin, other, board)
        assert fence_edge(other, origin, board) == (x, y, dx, dy)
        assert {(x - dx, y - dy), (x + dx, y + dy)} == corners(origin) & corners(other)
