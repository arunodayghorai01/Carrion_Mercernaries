from copy import deepcopy

import pygame as pg

from carrion.combat.awareness import incoming, preview
from carrion.combat.battlefield import Board, edge
from carrion.combat.duel import Fighter, adjacent, forecast
from carrion.combat.skirmish import Battle, Command
from carrion.ui.skirmish import View


def field() -> Battle:
    b = Battle(
        7, rosters=([Fighter((0, 0), "Spearman")], [Fighter((0, 0), "Archer") for _ in range(2)])
    )
    b.actor = 0
    b.order = [0, 1, 2]
    b.tiles = Board("Greenfields")
    for unit, pos in zip(b.units, [(9, 9), (6, 8), (12, 8)], strict=True):
        unit.pos = pos
    return b


def test_budget_and_actual_move():
    for ground, ap, sta in [("Grass", 6, 86), ("Mud", 5, 82)]:
        b = field()
        dest = (9, 8)
        b.tiles[dest] = ground
        plan = preview(b, b.paths()[dest])
        assert (plan.ap, plan.stamina) == (ap, sta)
        assert plan.actions["Spearwall"] == ("" if ap == 6 else "Needs 6 AP")
        assert b.play(Command(0, "move", cell=dest))
        assert (b.ap[0], b.active.stamina, b.active.fatigue.name) == (
            plan.ap,
            plan.stamina,
            plan.fatigue,
        )
        for k, cover in plan.shots.items():
            assert forecast(b.units[k], b.active, tiles=b.tiles).cover == cover


def test_directional_cover():
    b = field()
    dest = (9, 8)
    b.tiles.fences.add(edge((8, 8), dest))
    shots = preview(b, b.paths()[dest]).shots
    assert shots[1].penalty == 10 and not shots[2].penalty
    b.tiles.heights[(6, 8)] = 1
    assert incoming(b, dest)[1].penalty == 5
    b.tiles.objects[dest] = "Wreck"
    assert [s.penalty for s in incoming(b, dest).values()] == [10, 20]
    b.tiles.objects[(11, 8)] = "Tree"
    assert 2 not in incoming(b, dest)
    for source in adjacent(dest, Board("Greenfields")):
        b = field()
        b.units[1].pos = source
        b.active.pos = next(p for p in adjacent(dest, b.tiles) if p != source)
        b.tiles.fences.add(edge(source, dest))
        plan = preview(b, b.paths()[dest])
        assert b.play(Command(0, "move", cell=dest))
        assert plan.shots[1] == forecast(b.units[1], b.active, tiles=b.tiles).cover
        assert plan.shots[1].penalty == 10


def test_reaction_and_fatigue():
    b = field()
    b.active.pos = (7, 8)
    b.active.stamina = 46
    b.units[1] = Fighter((10, 8), "Spearman")
    b.units[1].wall = True
    dest = (10, 9)
    path = b.paths()[dest]
    plan = preview(b, path)
    assert plan.wall == 1 and plan.steps < len(path)
    assert b.play(Command(0, "move", cell=dest))
    assert (b.ap[0], b.units[0].stamina, b.units[0].fatigue.name) == (
        plan.ap,
        plan.stamina,
        plan.fatigue,
    )
    assert plan.fatigue == "Fatigued"


def test_hidden_archer_and_cancel(monkeypatch):
    monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    pg.init()
    b = field()
    b.units[2].pos = (19, 15)
    dest = (9, 8)
    v = View(b)
    pos = v.point(dest)
    v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_1), pos)
    assert v.mode == "move_mode"
    before = b.rng.getstate()
    plan = preview(b, v.paths[dest])
    v.draw(pos)
    frame = pg.image.tobytes(v.screen, "RGB")
    b.units[2].pos = (18, 15)
    assert preview(b, b.paths()[dest]) == plan
    units = deepcopy(b.units)
    v.draw(pos)
    assert frame == pg.image.tobytes(v.screen, "RGB")
    v.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=3), pos)
    assert not v.mode and b.units == units and b.ap[0] == 8 and b.active.stamina == 90
    assert b.rng.getstate() == before and not b.commands
    v.mode = "move_mode"
    v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_d), pos)
    assert not v.mode and v.automatic
    v.auto.clear()
    v.mode = "move_mode"
    v.issue(Command(0, "wait"))
    assert b.actor != 0 and not v.mode


def test_low_stamina_cooldown_and_road_remainder():
    b = field()
    dest = (9, 8)
    b.active.stamina = 26
    b.active.ready_round = 3
    plan = preview(b, b.paths()[dest])
    assert plan.actions["Spearwall"] == "Needs 23 STA incl. reserve"
    assert plan.actions["Long Thrust"] == "Ready in round 3"
    assert not plan.can_attack
    b.ap[0] = 3
    assert preview(b, b.paths()[dest]).ap == 0
    b.tiles.roads.update([dest, (10, 8)])
    assert preview(b, b.paths()[dest]).ap == 1
    assert b.play(Command(0, "move", cell=dest))
    assert b.actor == 0 and b.ap[0] == 1


def test_vacated_origin_and_archer_screen():
    b = field()
    dest = (9, 8)
    b.active.pos = (8, 8)
    assert 1 in incoming(b, dest)
    b.units[2].pos = (7, 8)
    assert 1 in incoming(b, dest)
    b.units[2].morale = 0
    assert set(incoming(b, dest)) == {1}
