import pytest

from carrion.combat.duel import Duel, Fighter, forecast
from carrion.ui.action_bar import at, entries, layout


class Rolls:
    def __init__(self, *values):
        self.values = iter(values)

    def randint(self, lo, hi):
        value = next(self.values)
        assert lo <= value <= hi
        return value


def duel(weapon, suit="Unarmoured"):
    return Duel([Fighter((7, 7), weapon=weapon), Fighter((8, 7), suit=suit, offhand="None")])


def test_wall():
    g = duel("Spear")
    a, b = g.fighters
    b.pos = (11, 7)
    assert len(entries(g, True)) == 6 and at(layout(True, 1)[-1][1].center, True, 1) == "wall"
    g.ap = 5
    assert not g.play("wall")
    g.ap = 8
    assert g.play("wall") and g.ap == 2
    g.rng = Rolls(90, 70, 90, 71)
    g.play("guard")
    event = g.play("move", (8, 7))
    assert event[1] == "repelled" and event[2][-2:] == [(8, 7), (9, 7)]
    assert b.pos == (9, 7) and b.hp == 7 and g.ap == 2 and a.wall
    assert g.play("move", (8, 7)) and b.hp == 4 and not a.wall


@pytest.mark.parametrize("hit", [90, 91])
@pytest.mark.parametrize("push", [70, 71])
def test_wall_independent_rolls(hit, push):
    g = duel("Spear")
    a, b = g.fighters
    b.pos = (9, 7)
    g.rng = Rolls(hit, push)
    assert g.play(at(layout(True, 1)[-1][1].center, True, 1))
    assert a.wall and g.paths() == {a.pos: []}
    assert entries(g, False)[0][2] == "Braced"
    assert not g.play("move", (6, 7))
    assert a.pos == (7, 7) and g.ap == 2
    g.play("wait")
    _, action, path, damage = g.play("move", (8, 7))
    assert action == ("repelled" if push <= 70 else "intercepted")
    assert b.pos == path[-1] == ((9, 7) if push <= 70 else (8, 7))
    assert damage == (3 if hit <= 90 else None)
    assert b.hp == (7 if hit <= 90 else 10)
    assert g.ap == 6


def test_wall_expires():
    g = duel("Spear")
    g.play("wall")
    g.play("wait")
    g.play("wait")
    assert not g.fighters[0].wall
    g.play("wall")
    assert not g.play("move", (6, 7))
    assert g.fighters[0].wall
    assert not duel("Claymore").play("wall")


@pytest.mark.parametrize(
    "suit,chance", [("Leather", 50), ("Plate", 25), ("Chainmail", 25), ("Brigandine", 25)]
)
def test_cleave(suit, chance):
    for roll in (chance, chance + 1):
        g = duel("Axe", suit)
        g.rng = Rolls(1, roll)
        g.play("skill")
        assert g.ap == 2 and g.fighters[1].dismembered == (roll == chance)
        g.play("wait")
        assert g.ap == (6 if roll == chance else 8)


@pytest.mark.parametrize("weapon", ["Claymore", "Short sword"])
def test_bleed(weapon):
    for roll in (10, 11):
        g = duel(weapon)
        g.rng = Rolls(1, roll)
        g.play("strike")
        b = g.fighters[1]
        assert b.bleeding == (3 if roll == 10 else 0)
        hp = b.hp
        for _ in range(8):
            g.play("wait")
        assert b.hp == hp - (3 if roll == 10 else 0) and not b.bleeding
    g = duel(weapon, "Plate")
    g.rng = Rolls(1)
    g.play("strike")
    assert not g.fighters[1].bleeding


@pytest.mark.parametrize("action,accuracy,price", [("strike", 40, 4), ("skill", 90, 6)])
def test_bow(action, accuracy, price):
    for roll in (accuracy, accuracy + 1):
        g = duel("Bow")
        a, b = g.fighters
        b.pos = (9, 7)
        g.rng = Rolls(roll)
        assert forecast(a, b, skill=action == "skill").hit == accuracy
        assert (g.play(action)[-1] is not None) == (roll == accuracy)
        assert g.ap == 8 - price
        a.pos = (12, 6)
        assert forecast(a, b, skill=action == "skill").hit == accuracy + 10
