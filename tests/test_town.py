from copy import deepcopy

import pygame as pg

from carrion.campaign.bandits import GANGS, ambush
from carrion.campaign.company import Company
from carrion.campaign.travel import Journey
from carrion.ui.atlas import Atlas
from carrion.ui.town import BACK, ENTER, row


def test_first_journey_with_live_controls():
    pg.font.init()
    atlas = Atlas()
    screen = pg.Surface((1280, 720))

    def click(r):
        assert not atlas.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), r.center)
        atlas.update(0)
        atlas.draw(screen)

    def key(k):
        assert not atlas.handle(pg.event.Event(pg.KEYDOWN, key=k), (0, 0))

    t, c = atlas.trip, atlas.company
    click(ENTER)
    for r in (row(0), row(0), row(0), BACK, BACK):
        click(r)
    assert c.hired == ["ines"] and t.gold == 90
    battle = ambush(GANGS[0], t.hour, tuple(c.hired))
    assert any(f.callsign == "Ines Vale" for f in battle.units)
    for r in (row(1), row(0), row(0), row(2), BACK, BACK, row(2), row(0)):
        click(r)
    atlas.update(10)
    assert (t.hour, t.gold, c.cargo["Linen"], c.deadline) == (8, 80, 2, 16)
    click(BACK)
    click(BACK)
    key(pg.K_x)
    key(pg.K_RIGHT)
    key(pg.K_RETURN)
    key(pg.K_t)
    assert atlas.visit is None
    atlas.update(6)
    assert (t.town, t.hour, t.food) == (1, 14, 30)
    key(pg.K_t)
    for r in (row(1), row(0), row(0), BACK, row(0), row(0), row(0), row(3), BACK, BACK):
        click(r)
    assert c.paid and t.gold == 118 and c.cargo["Linen"] == 0
    click(row(3))
    key(pg.K_ESCAPE)
    assert t.hour == 14
    click(row(3))
    key(pg.K_RETURN)
    atlas.update(1)
    assert (t.hour, t.gold, t.food) == (30, 114, 28)


def test_invalid_transactions_leave_state_intact():
    t, c = Journey(gold=1), Company()
    before = deepcopy((t, c))
    c.hire(t, "ines")
    for n in (-1, 0, 2, 99):
        for buy in (False, True):
            c.trade(t, "Linen", n, buy=buy)
    assert before == (t, c)
    t.gold = 30
    c.hire(t, "ines")
    t.gold = 60
    c.hire(t, "ines")
    assert c.hired == ["ines"] and t.gold == 60


def test_late_delivery_and_payroll():
    t, c = Journey(), Company()
    c.hire(t, "beric")
    c.parcel(t)
    t.hour, t.town = 17, 1
    c.parcel(t)
    assert not c.paid and t.gold == 96
    t.town = 0
    c.parcel(t)
    assert c.deadline is None
    t.hour = 54
    c.settle(t)
    c.settle(t)
    assert t.gold == 84 and c.next_pay == 78
