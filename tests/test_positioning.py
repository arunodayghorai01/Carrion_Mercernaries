"""A1/A2 defensive decisions with deterministic visibility and movement budgets."""

from copy import deepcopy

from carrion.ai.orders import Orders
from carrion.ai.positioning import defensive_move, exposure
from carrion.combat.awareness import incoming, preview
from carrion.combat.battlefield import Board, edge
from carrion.combat.duel import Fighter, distance
from carrion.combat.skirmish import Battle, Command


def scene(
    kind: str = "Archer", foes: tuple[str, ...] = ("Archer",), *, tactics: bool = False
) -> Battle:
    teams = ([Fighter((0, 0), kind)], [Fighter((0, 0), name) for name in foes])
    b = Battle(2, rosters=teams, tactics=tactics)
    b.tiles = Board("Greenfields")
    b.actor = 0
    b.order = list(range(len(b.units)))
    b.units[0].pos = (8, 8)
    b.units[1].pos = (12, 8)
    return b


def test_healthy_archer_uses_fence_and_retains_long_shot():
    b = scene()
    b.tiles.fences.add(edge((9, 7), (8, 7)))
    assert incoming(b, (8, 7))[1].penalty == 10
    before = deepcopy(b.units), b.rng.getstate()
    c = b.decide()
    assert c == Command(0, "move", cell=(8, 7))
    assert (b.units, b.rng.getstate()) == before
    assert b.play(c)
    assert b.allowed(1, True) and b.decide() == Command(0, "skill", 1)


def test_attack_budget_and_hold_override_cover():
    b = scene()
    b.tiles.fences.add(edge((9, 7), (8, 7)))
    b.ap[0] = 6
    assert b.decide().action == "skill"
    b.ap[0] = 8
    orders = Orders()
    orders.assign(b, 0, "hold")
    assert orders.choose(b).action == "skill"
    orders.assign(b, 0, "advance")
    assert orders.choose(b).cell == (8, 7)


def test_defensive_step_does_not_open_second_angle():
    b = scene(foes=("Archer", "Archer"))
    b.units[2].pos = (8, 2)
    b.tiles.fences.add(edge((9, 7), (8, 7)))
    b.tiles.fences.add(edge((7, 7), (8, 8)))
    assert incoming(b, (8, 8))[2].penalty == 10 and not incoming(b, (8, 7))[2].penalty
    assert b.decide().cell != (8, 7)


def test_wounded_fighter_breaks_line_and_ignores_hidden_archer():
    b = scene("Swordsman", ("Archer", "Archer"))
    b.active.hp = 3
    b.units[2].pos = (19, 15)
    b.tiles.place("Tree", [(10, 7)])
    assert set(incoming(b, b.active.pos)) == {1}
    c = b.decide()
    assert c.action == "move" and not incoming(b, c.cell)
    b.units[2].pos = (18, 15)
    assert b.decide() == c
    assert b.play(c)
    assert defensive_move(b, [1], None) is None


def test_archer_retreat_keeps_shot_and_avoids_known_spearwall():
    b = scene(foes=("Swordsman", "Spearman"))
    b.units[1].pos = (9, 8)
    b.units[2].pos = (6, 8)
    b.units[2].wall = True
    assert b.decide().action in ("strike", "skill")  # Avoid an available opportunity strike.
    b.units[1].reacted = True
    c = b.decide()
    assert c.action == "move" and distance(c.cell, b.units[1].pos) > 1
    plan = preview(b, b.paths()[c.cell])
    assert plan.wall is None and plan.can_attack


def test_tactical_archer_does_not_provoke_opportunity_strike():
    b = scene(foes=("Swordsman",), tactics=True)
    b.units[1].pos = (9, 8)
    assert b.decide().action == "strike"
    assert exposure(b, [(7, 8)], [1]) > exposure(b, [], [1])


def test_archer_uses_frontline_screen_without_losing_shot():
    b = Battle(
        12,
        rosters=(
            [Fighter((0, 0), "Archer"), Fighter((0, 0), "Spearman")],
            [Fighter((0, 0), "Swordsman")],
        ),
    )
    b.actor = 0
    b.tiles = Board("Greenfields")
    archer, enemy, spear = b.units
    archer.pos, enemy.pos, spear.pos = (8, 8), (9, 8), (8, 7)
    assert b.decide().action == "strike"  # Avoid an available opportunity strike.
    b.units[1].reacted = True
    c = b.decide()
    assert c.action == "move"
    assert distance(c.cell, spear.pos) == 1
    assert distance(c.cell, enemy.pos) > distance(spear.pos, enemy.pos)
    assert b.play(c) and b.allowed(1, False)


def test_no_return_to_origin_this_activation_even_on_cheap_road():
    b = scene()
    b.tiles.roads.update([(8, 8), (7, 8)])
    b.ap[0] = 2
    assert b.play(Command(0, "move", cell=(7, 8)))
    assert b.ap[0] == 1 and b.actor == 0
    assert (8, 8) in b.paths() and not b.safe_approach([(8, 8)])
    assert b.decide().action == "wait"
    assert b.play(b.decide()) and not b.visited


def test_protector_respects_shot_lane_when_only_direct_post_is_open():
    b = Battle(
        5,
        rosters=(
            [Fighter((0, 0), "Spearman"), Fighter((0, 0), "Archer")],
            [Fighter((0, 0), "Archer")],
        ),
    )
    b.tiles = Board("Greenfields")
    b.actor = 0
    spear, enemy, archer = b.units
    spear.pos, enemy.pos, archer.pos = (8, 7), (12, 8), (7, 8)
    orders = Orders()
    orders.assign(b, 0, "protect", 2)
    for p in list(b.paths()):
        if p not in (spear.pos, (8, 8)) and p[1] != 8:
            b.tiles[p] = "Rock"
    assert (8, 8) in b.paths()
    assert orders.choose(b).action != "move"
