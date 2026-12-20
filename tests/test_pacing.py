"""UX-01 fatigue-aware decisions and balance instrumentation."""

import pytest

from carrion.ai.orders import best_attack
from carrion.combat.battlefield import Board
from carrion.combat.skirmish import Battle, Fighter


def encounter(kind: str = "Axeman") -> Battle:
    b = Battle(5, rosters=([Fighter((0, 0), kind)], [Fighter((0, 0), "Swordsman")]))
    b.tiles = Board("Greenfields")
    b.actor = 0
    b.units[0].pos, b.units[1].pos = (8, 8), (9, 8)
    return b


@pytest.mark.parametrize("reserve,action", [(29, "strike"), (44, "strike"), (45, "skill")])
def test_melee_reserve_boundaries(reserve: int, action: str) -> None:
    b = encounter()
    b.active.stamina = reserve
    assert b.allowed(1, True)
    assert b.standard_attack([1]).action == action
    assert best_attack(b, [1]).action == action
    b.tactics = True
    assert b.tactical_attack([1]).action == action
    assert b.active.stamina == reserve


def test_keep_finishing_blow_and_long_shot() -> None:
    b = encounter()
    b.active.stamina = 44
    b.units[1].hp = 3
    assert b.paced_attack(1, True).action == "skill"
    assert b.play(b.paced_attack(1, True))
    assert b.units[0].stamina == 23
    b = encounter("Archer")
    b.units[1].pos = (12, 8)
    b.active.stamina = 30
    assert b.allowed(1, True)
    assert b.paced_attack(1, True).action == "skill"


def test_scout_shortens_route_then_recovers_out_of_contact() -> None:
    b = encounter()
    a, enemy = b.units
    a.pos, enemy.pos = (3, 8), (18, 8)
    full = b.decide()
    a.stamina = 30
    short = b.decide()
    assert full.action == short.action == "move"
    assert len(b.paths()[short.cell]) < len(b.paths()[full.cell])
    assert b.play(short)
    assert a.stamina > 23 and b.decide().action == "wait"
    left = a.stamina
    assert b.play(b.decide()) and a.stamina > left


def test_balance_observation_preserves_replay() -> None:
    from tools.simulation.check_awareness import match

    row = match("Greenfields", 1, 6, True, balance=True)
    assert row["digest"] == match("Greenfields", 1, 6, True)["digest"]
    kits = row["pacing"].values()
    assert sum(k["kills"] for k in kits) == row["deaths"]
    count = sum(row["stages"].values())
    for prefix in ("start_", "end_"):
        assert sum(n for k in kits for key, n in k.items() if key.startswith(prefix)) == count


def test_merchants_road_guard_deadlock() -> None:
    from tools.simulation.check_awareness import match

    row = match("Merchant's Road", 13, 6, True, balance=True)
    assert row["result"] in ("left", "right")
    assert not row["rejected"] and not row["stalls"]
