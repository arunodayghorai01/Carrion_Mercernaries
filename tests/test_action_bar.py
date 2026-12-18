from carrion.combat.duel import Duel, Fighter
from carrion.ui.action_bar import ACTIONS, SLOTS, at, entries


def test_slots():
    assert tuple(at(r.center) for r in SLOTS) == ACTIONS
    assert at((48, 696)) == "reset"
    assert at((310, 415)) is None


def test_live_actions():
    g = Duel()
    assert entries(g, True)[1][2] == "Out of range"
    g.fighters[1].pos = (8, 7)
    assert entries(g, True)[2][:3] == ("Feint", "4 AP", "")
    g.play("skill")
    assert entries(g, True)[2][2] == "Ready in round 3"
    g = Duel([Fighter((7, 7), weapon="Bow"), Fighter((12, 7))])
    assert entries(g, True)[1][0] == "Shoot"
    assert entries(g, True)[2][:3] == ("Long Shot", "6 AP", "")
    g.ap = 2
    assert entries(g, False)[2][2] == "Needs 6 AP"
    assert entries(g, False)[0][2] == "No route"
