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


def test_skill_sheet_and_spear_slots():
    from carrion.ui.action_bar import icons, layout

    names = set()
    for weapon in ("Short sword", "Sword", "Axe", "Spear", "Bow", "Mace"):
        game = Duel([Fighter((7, 7), weapon=weapon), Fighter((9, 7))])
        names.update(row[0] for row in entries(game, True))
    assert names == set(icons())
    assert tuple(at(r.center, True) for r in layout(True)) == (*ACTIONS, "wall")


def test_compact_tray_bounds():
    from carrion.ui.action_bar import layout

    for spear in (False, True):
        slots = layout(spear)
        assert slots[0].union(slots[-1]).centerx == 640
        assert at((640, 640), spear) is None
        assert all(r.top >= 650 and r.bottom <= 720 for r in slots)
