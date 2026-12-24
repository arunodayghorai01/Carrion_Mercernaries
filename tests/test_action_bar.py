from carrion.combat.duel import Duel, Fighter
from carrion.ui.action_bar import END, SLOTS, at, cards, entries, layout


def test_slots():
    assert tuple(at(r.center) for r in SLOTS) == cards(False)[:5]
    assert at(END.center) == "wait"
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
    from carrion.ui.action_bar import icons

    names = set()
    for weapon in ("Short sword", "Claymore", "Axe", "Spear", "Bow", "Mace"):
        game = Duel([Fighter((7, 7), weapon=weapon), Fighter((9, 7))])
        names.update(row[0] for row in entries(game, True))
    assert names == set(icons())
    assert at(SLOTS[-1].center, True, 1) == "wall"


def test_compact_tray_bounds():
    for spear in (False, True):
        reached = set()
        for offset in range(len(cards(spear))):
            for action, box in layout(spear, offset):
                assert at(box.center, spear, offset) == action
                assert box.top >= 592 and box.bottom <= 720
                assert not box.colliderect(END)
                reached.add(action)
        assert reached == set(cards(spear))


def test_scroll_tray_without_zoom_or_spending_ap():
    import pygame as pg

    from carrion.combat.skirmish import Battle
    from carrion.ui.action_bar import NEXT, PREV, TRAY
    from carrion.ui.skirmish import View

    pg.font.init()
    b = Battle(4, "Spearman")
    b.actor = 0
    v = View(b)
    click = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
    v.input_event(pg.event.Event(pg.MOUSEWHEEL, y=-1), TRAY.center)
    assert v.skill_offset == 1 and v.zoom == 1
    v.input_event(click, NEXT.center)
    assert v.skill_offset == 2
    v.input_event(click, SLOTS[-1].center)
    assert v.details
    v.input_event(click, PREV.center)
    assert v.skill_offset == 1
    v.input_event(pg.event.Event(pg.KEYDOWN, key=pg.K_PAGEUP), (0, 0))
    assert v.skill_offset == 0 and not b.commands
    v.input_event(pg.event.Event(pg.KEYDOWN, key=pg.K_PAGEDOWN), (0, 0))
    v.input_event(click, SLOTS[-1].center)
    assert b.commands[-1].action == "wall" and v.skill_offset == 0


def test_tactical_cards_and_pinned_end_turn():
    import pygame as pg

    from carrion.combat.skirmish import Battle
    from carrion.ui.action_bar import TRAY
    from carrion.ui.skirmish import FIELD, View

    pg.font.init()
    b = Battle(4, "Spearman", tactics=True)
    b.actor = 0
    v = View(b)
    v.handle(pg.event.Event(pg.MOUSEWHEEL, y=-20), TRAY.center)
    assert v.skill_offset == 3
    assert at(END.center, True, 3, True) == "wait"
    assert at(SLOTS[3].center, True, 3, True) == "pivot"
    v.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), SLOTS[3].center)
    assert v.mode == "pivot" and not b.commands
    for p in b.tiles:
        assert FIELD.contains(v.move_callout(p))
        assert not v.move_callout(p).collidepoint(v.point(p))
