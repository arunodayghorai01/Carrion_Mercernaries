"""MAP-02. Check the same aim, roll and feedback across combat and presentation."""

from copy import deepcopy
from unittest.mock import Mock

import pygame as pg
import pytest

from carrion.combat.battlefield import PRESETS, Board, edge, ray
from carrion.combat.duel import Fighter, adjacent, distance, forecast
from carrion.combat.skirmish import Battle, Command
from carrion.ui.skirmish import View


def scene():
    teams = ([Fighter((0, 0), "Archer")], [Fighter((0, 0), "Peasant", offhand="None")])
    b = Battle(42, rosters=teams, preset=PRESETS[0])
    b.tiles = Board(PRESETS[0])
    a, t = b.units
    a.pos, t.pos = (6, 7), (9, 7)
    b.tiles.fences.add(edge((8, 7), t.pos))
    return b, a, t


def test_directional_fence_on_all_edges_and_ray_ties():
    board = Board(PRESETS[0])
    target = (9, 7)
    directions = set()
    for start in board:
        if not 2 <= distance(start, target) <= 6:
            continue
        line = ray(start, target)
        assert line == ray(target, start)[::-1]
        directions.add(line[-2])
        board.fences = {edge(line[-2], target)}
        assert board.cover(start, target).penalty == 10
        assert board.cover(target, start).penalty == 0
        board.fences = {edge(start, line[1])}
        assert board.cover(start, target).penalty == 0
    assert directions == set(adjacent(target, board))


@pytest.mark.parametrize(
    "wreck,high,expected",
    [(False, 0, 10), (False, 1, 5), (False, -1, 10), (True, 0, 20), (True, 1, 10), (True, -1, 20)],
)
def test_strongest_cover_and_elevation(wreck, high, expected):
    b, a, t = scene()
    if wreck:
        b.tiles.place("Wreck", [t.pos])
    b.tiles.heights[a.pos] = high
    for special, base in [(False, 40), (True, 90)]:
        shot = forecast(a, t, skill=special, tiles=b.tiles)
        assert shot.hit == base + 10 * (high > 0) - expected and shot.cover.penalty == expected
        assert shot.cover.downhill == (high > 0)
        assert shot.cover.source in shot.summary()
    assert b.tiles.clear(a.pos, t.pos)


def test_combined_aim_and_no_extra_damage_reduction():
    b, a, t = scene()
    a.stamina = 15
    a.morale = 40
    t = Fighter(t.pos, "Swordsman")
    b.tiles[t.pos] = "Woods"
    b.tiles.fences.clear()
    clear = forecast(a, t, tiles=b.tiles, skill=True)
    b.tiles.place("Wreck", [t.pos])
    shot = forecast(a, t, tiles=b.tiles, skill=True)
    assert clear.hit == 67 and shot.hit == 47
    assert (clear.normal, clear.blocked, clear.block) == (shot.normal, shot.blocked, shot.block)
    assert forecast(a, t, tiles=b.tiles).hit == 0
    assert not forecast(a, t, tiles=b.tiles).intercepted(18)
    assert forecast(a, t, tiles=dict(b.tiles), skill=True) == clear
    assert not forecast(Fighter((8, 7)), t, tiles=b.tiles).cover.penalty


@pytest.mark.parametrize(
    "roll,intercepted,hit",
    [(30, False, True), (31, True, False), (40, True, False), (41, False, False)],
)
def test_one_roll_no_double_spending(roll, intercepted, hit):
    b, a, t = scene()
    b.rng = Mock()
    b.rng.randint.return_value = roll
    before = t.hp
    assert b.play(Command(0, "strike", 1))
    b.rng.randint.assert_called_once_with(1, 100)
    assert (b.interception is not None) == intercepted
    assert any("intercepted" in event for event in b.log) == intercepted
    assert (t.hp < before) == hit
    assert a.stamina == a.max_stamina - 6 and b.ap[0] == 4
    assert b.play(Command(0, "wait")) and b.interception is None


def test_hard_block_and_long_shot_cost():
    b, _, _ = scene()
    b.tiles.place("Cart", [(7, 7)])
    old = deepcopy(b.units)
    state = b.rng.getstate()
    assert not b.play(Command(0, "skill", 1))
    assert b.units == old and b.rng.getstate() == state and b.ap[0] == 8
    b, a, _t = scene()
    b.rng = Mock()
    b.rng.randint.return_value = 85
    assert b.play(Command(0, "skill", 1))
    assert b.interception.source == "Fence" and a.ready_round == 3
    assert b.ap[0] == 2 and a.stamina == a.max_stamina - 12


def test_archer_flanks_only_with_shot_in_budget():
    b, a, t = scene()
    assert b.better_angle(1, True) is None  # Head-on, one step cannot clear the edge.
    a.pos = (7, 6)
    assert b.better_angle(1, True) is not None
    c = b.decide()
    assert c.action == "move" and b.play(c)
    assert not b.tiles.cover(a.pos, t.pos).penalty and b.allowed(1, True)
    b, a, t = scene()
    a.pos = (7, 6)
    b.ap[0] = 6
    assert b.better_angle(1, True) is None
    a.stamina = 12
    b.ap[0] = 8
    assert b.better_angle(1, True) is None


def test_wounded_unit_seeks_cover_from_visible_archer():
    b, _a, t = scene()
    b.tiles.fences.clear()
    b.actor = 1
    t.hp = 3
    b.tiles.place("Wreck", [(9, 8)])
    assert b.decide() == Command(1, "move", cell=(9, 8))


def test_hidden_archer_does_not_change_cover_decision():
    b, a, t = scene()
    b.actor = 1
    t.hp = 3
    b.tiles.fences.clear()
    b.tiles.place("Wreck", [(9, 8)])
    a.pos = (1, 7)
    assert not b.known(1)
    first = b.decide()
    a.pos = (18, 7)
    assert not b.known(1) and b.decide() == first


def test_visible_interception_feedback():
    pg.font.init()
    b, _a, t = scene()
    v = View(b)
    v.mode = "strike"
    v.draw(v.point(t.pos))
    b.rng = Mock()
    b.rng.randint.return_value = 35
    v.issue(Command(0, "strike", 1))
    v.update(0.26)
    v.draw(v.point(t.pos))
    assert "Fence intercepted" in v.message


def test_interception_replay_across_speeds():
    from random import Random

    pg.font.init()
    traces = []
    for speed in (1, 2, 4):
        b, _, t = scene()
        b.tiles.place("Wreck", [t.pos])
        b.rng = Random(5)  # First roll 80 misses, second roll 33 hits the wreck.
        v = View(b)
        v.speed = speed
        v.issue(Command(0, "strike", 1))
        assert b.interception is None
        while v.delay:
            v.update(0.05)
        v.issue(Command(0, "strike", 1))
        assert b.interception.source == "Wreck"
        while v.delay:
            v.draw((0, 0))
            v.update(0.05)
        traces.append((b.units, b.commands, b.ap, b.log))
    assert traces[0] == traces[1] == traces[2]


@pytest.mark.parametrize("tactics", [False, True])
def test_village_four_archers_current_round_four_trace(monkeypatch, tactics):
    """Historical v0.0.5 cart shot has diverged. Track current replay independently."""
    pg.init()
    monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    traces = []
    for speed in (1, 2, 4):
        teams = tuple([Fighter((0, 0), "Archer") for _ in range(4)] for _ in range(2))
        b = Battle(3, rosters=teams, preset="Crow's End Village", tactics=tactics)
        v = View(b)
        v.speed = speed
        v.muted = True
        v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_v), (0, 0))
        assert v.spectator and not b.commands
        for _ in range(2000):
            if b.round > 4 or b.over:
                break
            v.update(0.2)
        assert b.round == 5
        assert b.log.count("Varro / strike / Hilda") == 2
        shots = [line for line in b.log if line.startswith("R4  Varro")]
        assert len(shots) == 2 and all("Bow" in line for line in shots)
        assert "81 vs 40%" in shots[0] and "18 vs 40%" in shots[1]
        assert not any("intercepted" in line for line in b.log)
        traces.append((b.commands, b.log, b.rng.getstate()))
    assert traces[0] == traces[1] == traces[2]


@pytest.mark.parametrize("tactics", [False, True])
def test_village_seed_19_wreck_impact_at_contact(monkeypatch, tactics):
    pg.init()
    monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    traces = []
    for speed in (1, 2, 4):
        teams = tuple([Fighter((0, 0), "Archer") for _ in range(4)] for _ in range(2))
        b = Battle(19, rosters=teams, preset="Crow's End Village", tactics=tactics)
        v = View(b)
        v.muted = True
        v.speed = speed
        v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_v), (0, 0))
        assert v.spectator and not b.commands
        for _ in range(2000):
            if b.over or (b.interception and b.interception.source == "Wreck"):
                break
            v.update(0.2)
        turn, action, roll = (3, "skill", "86 vs 70%") if tactics else (6, "strike", "37 vs 17%")
        assert b.round == turn and b.commands[-1] == Command(6, action, 5)
        assert b.units[6].callsign == "Hilda" and b.units[5].callsign == "Kest"
        assert b.interception.penalty == 20 and b.units[5].hp == v.before[5].hp
        assert any(roll in line and "Arrow intercepted" in line for line in b.log[-6:])
        traces.append((list(b.commands), list(b.log), b.rng.getstate()))
        v.label = Mock(wraps=v.label)
        v.draw((0, 0))
        notice = "Wreck intercepted the arrow / Kest"
        assert not any(notice in str(call.args[0]) for call in v.label.call_args_list)
        v.label.reset_mock()
        v.update(v.duration * (v.contact + 0.05) / speed)
        v.draw((0, 0))
        assert any(notice in str(call.args[0]) for call in v.label.call_args_list)
        assert (b.commands, b.log, b.rng.getstate()) == traces[-1]
    assert traces[0] == traces[1] == traces[2]
