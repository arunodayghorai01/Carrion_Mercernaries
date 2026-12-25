from copy import deepcopy

import pygame as pg
import pytest

from carrion.ai.orders import Assignment, Orders
from carrion.combat.awareness import preview
from carrion.combat.battlefield import Board, ray
from carrion.combat.duel import Fighter, adjacent, distance
from carrion.combat.skirmish import Battle, Command
from carrion.ui.skirmish import ORDER_BUTTONS, View


def scenario() -> Battle:
    def team() -> list[Fighter]:
        return [Fighter((0, 0), k) for k in ("Spearman", "Archer", "Axeman")]

    b = Battle(19, rosters=(team(), team()))
    b.tiles = Board("Greenfields")
    b.actor = 0
    b.order = list(range(6))
    for f, p in zip(b.units, [(5, 8), (11, 8), (7, 8), (18, 5), (5, 11), (18, 12)], strict=True):
        f.pos = p
    return b


def test_hold_return_brace_and_rout():
    b = scenario()
    orders = Orders()
    orders.assign(b, 0, "hold")
    assert orders.choose(b) == Command(0, "guard")
    b.active.pos = (4, 8)
    c = orders.choose(b)
    assert c == Command(0, "move", cell=(5, 8))
    assert b.play(c)
    assert b.ap[0] == 6 and b.active.stamina == 86
    b.units[1].pos = (7, 7)
    assert orders.choose(b) == Command(0, "wall")
    b.active.stamina = 3
    assert orders.choose(b) == Command(0, "rest")
    b.active.morale = 0
    assert orders.choose(b) == b.flee()


def test_protection_lane_blocked_and_invalid():
    b = scenario()
    orders = Orders()
    for target in (0, 1, None, 99):
        with pytest.raises(ValueError):
            orders.assign(b, 0, "protect", target)
    orders.assign(b, 0, "protect", 2)
    c = orders.choose(b)
    assert c.action == "move"
    assert distance(c.cell, b.units[2].pos) == 1
    assert distance(c.cell, b.units[1].pos) <= 4
    assert c.cell not in ray(b.units[2].pos, b.units[1].pos)
    for p in adjacent(b.active.pos, b.tiles):
        b.tiles[p] = "Rock"
    assert orders.choose(b).action == "guard"
    assert "blocked" in orders.reasons[0]
    b.units[2].lost = True
    assert "Protect cleared" in orders.reconcile(b)[0]
    assert 0 not in orders.jobs and 0 in orders.auto
    assert orders.choose(b) == b.decide()


def test_advance_saves_attack_and_avoids_known_reaction():
    b = scenario()
    b.units[1].pos = (9, 8)
    orders = Orders()
    orders.assign(b, 0, "advance")
    c = orders.choose(b)
    assert c.action == "move" and preview(b, b.paths()[c.cell]).can_attack
    assert b.play(c)
    assert orders.choose(b).action in ("skill", "strike")
    b = scenario()
    b.units[1].pos = (9, 8)
    b.units[1].wall = True
    c = orders.choose(b)
    assert c.action == "move" and preview(b, b.paths()[c.cell]).wall is None


@pytest.mark.parametrize("job", ["protect", "advance", "hold"])
def test_unseen_enemy_does_not_change_orders(job):
    b = scenario()
    orders = Orders()
    orders.assign(b, 0, job, 2 if job == "protect" else None)
    assert 3 not in b.known(0)
    first = orders.choose(b)
    b.units[3].pos = (18, 14)
    assert 3 not in b.known(0)
    assert orders.choose(b) == first
    b.units[1].pos = (18, 7)
    assert not b.known(0)
    if job == "advance":
        assert orders.choose(b) == b.decide()


def click(v: View, pos: tuple[int, int]) -> None:
    v.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), pos)


def key(v: View, k: int) -> None:
    v.handle(pg.event.Event(pg.KEYDOWN, key=k), (0, 0))


def test_protect_selection_and_manual_takeover(monkeypatch):
    monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    pg.init()
    b = scenario()
    v = View(b)
    click(v, ORDER_BUTTONS["hold"].center)
    click(v, ORDER_BUTTONS["protect"].center)
    v.update(1)
    assert not b.commands and v.mode == "protect"
    key(v, pg.K_ESCAPE)
    assert v.orders.jobs[0].job == "hold"
    click(v, ORDER_BUTTONS["protect"].center)
    click(v, v.point(b.units[2].pos))
    assert v.orders.history[-1] == Assignment(0, 0, "protect", 2)
    assert 4 not in v.auto
    v.update(0.1)
    assert len(b.commands) == 1 and b.actor == 0
    click(v, ORDER_BUTTONS["hold"].center)
    assert v.orders.history[-1] == Assignment(1, 0, "hold", anchor=b.active.pos)
    click(v, ORDER_BUTTONS["auto"].center)
    assert 0 in v.auto and not v.orders.jobs
    key(v, pg.K_d)
    assert v.delay > 0
    for _ in range(3):
        v.update(1)
    assert len(b.commands) == 1 and not v.auto
    assert not View(scenario()).orders.history


def test_crowded_handoff_keeps_committed_attack(monkeypatch):
    monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    pg.init()
    b = Battle(19, rosters=tuple([Fighter((0, 0), "Swordsman") for _ in range(n)] for n in (6, 8)))
    b.actor = 0
    b.tiles = Board("Greenfields")
    b.units[0].pos = (9, 8)
    b.units[1].pos = (10, 8)
    v = View(b)
    click(v, ORDER_BUTTONS["hold"].center)
    v.update(0.1)
    assert len(b.commands) == 1 and b.commands[0].action in ("skill", "strike")
    snapshot = deepcopy((b.units, b.ap, b.commands))
    key(v, pg.K_v)
    assert v.spectator and v.orders.jobs[0].job == "hold"
    key(v, pg.K_v)
    assert not v.spectator and not v.auto and not v.orders.jobs
    v.update(1)
    v.update(1)
    assert snapshot == (b.units, b.ap, b.commands)


def test_playback_speeds_match(monkeypatch):
    monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    pg.init()

    def run(speed: int) -> tuple:
        b = scenario()
        v = View(b)
        v.speed = speed
        v.assign("protect", 2)
        v.inspect = 4
        v.assign("advance")
        key(v, pg.K_v)
        for _ in range(4000):
            if b.over:
                break
            if v.offer_end:
                key(v, pg.K_RETURN)
            v.update(0.15)
        assert b.over and b.round <= 100
        return v.orders.history, b.commands, b.units, b.ap, b.rng.getstate()

    assert run(1) == run(2) == run(4)


def test_manual_axeman_moves_while_spearman_has_orders(monkeypatch):
    monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    pg.init()
    b = scenario()
    b.actor = 4
    v = View(b)
    click(v, v.point(b.units[0].pos))
    click(v, ORDER_BUTTONS["protect"].center)
    click(v, v.point(b.units[2].pos))
    assert v.orders.jobs[0].target == 2 and not v.automatic
    key(v, pg.K_1)
    click(v, v.point((6, 11)))
    assert b.commands == [Command(4, "move", cell=(6, 11))]
    assert v.orders.jobs[0].target == 2 and not v.automatic
    click(v, v.point(b.units[0].pos))
    click(v, ORDER_BUTTONS["hold"].center)
    assert v.orders.jobs[0].anchor == (5, 8) and v.orders.jobs[0].target is None
    key(v, pg.K_d)
    assert not v.orders.jobs and not v.auto


def test_protector_loses_ward_during_attack():
    pg.init()
    b = scenario()
    b.actor = 1
    b.active.pos = (8, 8)
    b.units[2].hp = 1
    b.units[2].armour = 0
    b.rng.seed(1)
    v = View(b)
    v.inspect = 0
    v.assign("protect", 2)
    v.issue(Command(1, "strike", 2))
    assert not b.units[2].on_field and "Protect cleared" in v.message
    assert not v.orders.jobs and 0 in v.auto
    assert v.orders.history[-1] == Assignment(1, 0, "auto")


@pytest.mark.parametrize("web", [False, True])
def test_normal_play_blocks_auto_controls(monkeypatch, web):
    from carrion.ui import runtime

    monkeypatch.setattr(runtime, "WEB", web)
    if web:
        monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    else:
        monkeypatch.delenv("CARRION_TEST_AUTOBATTLE", raising=False)
    v = View(scenario())
    assert not v.show_orders()
    for box in ORDER_BUTTONS.values():
        click(v, box.center)
        assert not v.mode
    for shortcut in (pg.K_d, pg.K_v):
        key(v, shortcut)
        assert not v.spectator and not v.auto and not v.orders.history
