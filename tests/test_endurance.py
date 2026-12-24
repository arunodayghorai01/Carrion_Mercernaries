from copy import deepcopy

import pygame as pg
import pytest

from carrion.ai.duelist import decide
from carrion.combat.battlefield import PRESETS, Board
from carrion.combat.duel import BOARD, Duel, Fighter, exertion, forecast, opening_order
from carrion.combat.skirmish import Battle, Command
from carrion.ui import action_bar
from carrion.ui.skirmish import View


def soldier(x=7, weapon="Claymore"):
    return Fighter((x, 7), weapon=weapon, suit="Unarmoured", offhand="None")


@pytest.mark.parametrize(
    "sta,name,aim,damage,ap",
    [
        (74, "Fresh", 0, 0, 8),
        (73, "Winded", 3, 0, 8),
        (49, "Winded", 3, 0, 8),
        (48, "Fatigued", 8, 8, 7),
        (24, "Fatigued", 8, 8, 7),
        (23, "Exhausted", 18, 18, 6),
        (9, "Exhausted", 18, 18, 6),
        (8, "Collapsing", 33, 28, 4),
        (0, "Collapsing", 33, 28, 4),
    ],
)
def test_stage(sta, name, aim, damage, ap):
    a, b = soldier(7, "Axe"), soldier(8)
    base = forecast(a, b, skill=True)
    a.stamina = sta
    assert (a.fatigue.name, a.fatigue.ap) == (name, ap)
    shot = forecast(a, b, skill=True)
    assert shot.hit == base.hit - aim
    assert shot.raw == (base.raw * (100 - damage) + 50) // 100


def test_gear_and_seeded_opening():
    a = Fighter((7, 7), weapon="Short sword", suit="Plate", offhand="Iron")
    b = Fighter((8, 7), "Archer")
    assert (a.max_stamina, a.base_resolve, a.load_penalty) == (60, 60, 23)
    g = Duel([a, b])
    g.deploy()
    assert g.turn == 1 and 61 <= b.initiative <= 71
    assert g.play("wait") and g.round == 1 and g.turn == 0
    assert g.play("wait") and g.round == 2 and g.turn == 1
    fighters = [soldier() for _ in range(16)]
    order = opening_order(fighters, 9)
    assert order == opening_order(fighters, 9)
    ratings = [fighters[i].initiative for i in order]
    assert ratings == sorted(ratings, reverse=True)
    pair = next(
        [i, j]
        for i in order
        for j in order
        if i != j and fighters[i].initiative == fighters[j].initiative
    )
    fighters[pair[0]].stamina = 1
    updated = opening_order(fighters, 9)
    assert updated.index(pair[1]) < updated.index(pair[0])


def test_rest_wait_guard_and_injury_floor():
    a = soldier()
    g = Duel([a, soldier(8)])
    a.stamina = 0
    assert decide(g) == ("rest", None)
    assert g.play("rest") and a.stamina == 30 and not a.guard
    assert g.play("wait") and a.stamina == 40 and g.ap == 7
    assert g.play("wait") and a.stamina == 54
    assert g.play("wait") and g.play("guard") and a.stamina == 65 and a.guard
    a.stamina = 0
    a.staggered = a.dismembered = True
    assert g.play("wait") and g.ap == 2


def test_no_spending_on_rejection_and_miss_costs():
    a = soldier(7, "Bow")
    g = Duel([a, soldier(9)], seed=5)
    a.stamina = 5
    before = deepcopy(g)
    state = g.rng.getstate()
    for action in ("strike", "skill", "wall"):
        assert not g.play(action)
    assert g == before and g.rng.getstate() == state
    a.stamina = 100
    assert g.play("strike")[-1] is None and a.stamina == 94
    assert g.play("wait") and a.stamina == 100


def test_route_cost_and_interrupted_entry():
    board = Board(PRESETS[0])
    start = (7, 7)
    route = [(8, 7), (9, 7), (10, 7)]
    board.roads.update([start, route[0]])
    board.objects[route[1]] = "Shrub"
    board.heights[route[1]] = 1
    board[route[2]] = "Water"
    assert exertion(start, route, board) == 2 + 12 + 8
    a, b = soldier(7, "Spear"), soldier(9)
    g = Duel([a, b], ap=6, tiles=dict.fromkeys(BOARD, "Grass"))
    a.stamina = 23
    assert g.play("wall") and a.stamina == 5
    assert g.turn == 1 and g.ap == 8
    b.stamina = 3
    assert not g.play("move", (8, 7)) and b.stamina == 3
    b.stamina = 50
    assert g.play("move", (8, 8))[1] in ("repelled", "intercepted")
    assert b.stamina == 46 and g.ap == 6
    assert not a.wall and a.stamina == 0


def test_gear_load_and_route_preview():
    for suit, cap in [("Plate", 70), ("Unarmoured", 100)]:
        a = soldier()
        a = Fighter(a.pos, suit=suit, offhand="None")
        game = Duel([a, soldier(10)], tiles=dict.fromkeys(BOARD, "Grass"))
        path = game.paths(affordable=True)[(9, 7)]
        price = exertion(a.pos, path, game.tiles)
        assert game.play("move", (9, 7)) and a.stamina == cap - price
        assert game.play("strike") and a.stamina == cap - price - 8


def test_exhausted_routed_fighter_recovers_and_flees():
    b = Battle(42)
    b.tiles = dict.fromkeys(BOARD, "Grass")
    f = b.active
    f.pos = (1, 6)
    f.morale = 5
    f.stamina = 0
    assert b.decide() == Command(b.actor, "wait")
    assert b.play(b.decide()) and f.stamina == 16
    while b.active is not f:
        assert b.play(Command(b.actor, "wait"))
    assert b.play(b.decide()) and f.lost


def test_squad_rest_input_and_replay():
    pg.font.init()
    for event, pos in [
        (pg.event.Event(pg.KEYDOWN, key=pg.K_t), (0, 0)),
        (pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), action_bar.REST.center),
    ]:
        b = Battle(42)
        a = b.active
        a.stamina = 0
        v = View(b)
        assert b.decide() == Command(b.actor, "rest")
        v.handle(event, pos)
        assert a.stamina == 30 and b.actor == b.order[1]
        assert b.commands == [Command(b.order[0], "rest")]
        replay = Battle(42)
        replay.active.stamina = 0
        assert replay.play(b.commands[0])
        assert replay.units == b.units and replay.log == b.log
