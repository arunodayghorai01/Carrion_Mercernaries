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


def test_cart_atomic_rejection_and_expiry(monkeypatch):
    from carrion.campaign.company import PRICES

    c, t = Company(), Journey()

    def reject(cart, reason, *, buy=True, quote=None):
        before = deepcopy((c, t))
        assert reason in c.checkout(t, cart, buy=buy, quote=quote or c.quote(t))
        assert (c, t) == before

    cart = {"Linen": 1, "Iron": 1}
    q = c.quote(t)
    t.hour += 1
    reject(cart, "expired", quote=q)
    q = c.quote(t)
    c.stalls[0]["Iron"] = 0
    reject(cart, "expired", quote=q)
    reject(cart, "stock")
    c.stalls[0]["Iron"] = 8
    q = c.quote(t)
    monkeypatch.setitem(PRICES, "Iron", ((9, 6), (5, 3)))
    reject(cart, "expired", quote=q)
    reject({"Linen": 1, "Iron": True}, "Invalid")
    t.gold = 10
    reject(cart, "crowns")
    t.gold = 120
    c.parcel(t)
    c.trade(t, "Iron", 6, buy=True)
    assert c.load == 19
    reject(cart, "capacity")
    c.trade(t, "Linen", 1, buy=True)
    assert c.load == 20
    c.cash[0] = 1
    reject(cart, "Merchant", buy=False)
    reject({"Linen": 2}, "goods", buy=False)


def test_same_stall_roundtrips_and_stale_click():
    from carrion.campaign.company import PRICES
    from carrion.ui.town import Visit

    for town in (0, 1):
        for item in PRICES:
            c, t = Company(), Journey(town=town)
            start = t.gold
            c.trade(t, item, 1, buy=True)
            c.trade(t, item, 1, buy=False)
            assert t.gold < start and c.load == 0 and c.stalls[town][item] == 8
            assert t.gold + c.cash[town] == start + 100
    c, t = Company(), Journey()
    v = Visit(t, c)

    def click(i):
        v.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), row(i).center)

    click(1)
    click(2)
    click(4)
    assert v.qty == 6
    t.hour += 1
    click(2)
    assert "expired" in v.notice and c.load == 0
    click(2)
    assert c.load == 18 and t.gold == 72


def test_trader_road_contact_and_return():
    from carrion.campaign.company import TRADER, trader_here
    from carrion.campaign.snapshot import decode

    a = Atlas()
    t, c = a.trip, a.company
    a.target = 1

    def key(k):
        assert not a.handle(pg.event.Event(pg.KEYDOWN, key=k), (0, 0))

    def click(r):
        assert not a.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), r.center)

    key(pg.K_RETURN)
    a.update(3)
    assert trader_here(t) and not a.patrols.contact
    before = deepcopy(a.patrols)
    click(ENTER)
    a.update(9)
    assert a.visit.road and t.hour == 11 and t.progress == 3
    click(row(0))
    click(row(2))
    assert t.gold == 111 and c.stalls[TRADER]["Linen"] == 2 and c.cash[TRADER] == 54
    assert c.stalls[0]["Linen"] == 8 and c.cash[0] == 100
    key(pg.K_ESCAPE)
    click(BACK)
    assert not a.visit and not a.speed
    for _ in range(2):
        a.restore(decode(a.snapshot().encode()), False)
        key(pg.K_t)
        assert a.visit.road and a.trip.gold == 111 and a.company.cash[TRADER] == 54
        key(pg.K_ESCAPE)
        assert a.patrols == before
    q = a.company.quote(a.trip)
    key(pg.K_SPACE)
    a.update(1)
    assert not trader_here(a.trip)
    assert "expired" in a.company.checkout(a.trip, {"Linen": 1}, buy=False, quote=q)
    a.update(2)
    assert a.trip.town == 1 and a.trip.hour == 14 and a.trip.gold == 111
    assert a.trip.depart(0)
    for _ in range(3):
        a.trip.tick()
    assert trader_here(a.trip) and a.company.stalls[TRADER]["Linen"] == 2
    a.company.trade(a.trip, "Linen", 1, buy=False)
    assert a.trip.gold == 114 and a.company.stalls[TRADER]["Linen"] == 3


def test_trader_limits_are_atomic():
    from carrion.campaign.company import TRADER

    c, t = Company(), Journey()
    c.cargo["Iron"] = 4
    assert t.depart(1)
    for _ in range(3):
        t.tick()
    for cart, buy in [({"Iron": 3}, False), ({"Linen": 1, "Tools": 4}, True)]:
        before = deepcopy((t, c))
        c.checkout(t, cart, buy=buy, quote=c.quote(t))
        assert before == (t, c)
    c.cash[TRADER] = 0
    before = deepcopy((t, c))
    c.trade(t, "Iron", 1, buy=False)
    assert before == (t, c)


def test_inbound_report_tracks_delay_and_delivery_without_advancing_clock():
    from carrion.ui.town import inbound

    a = Atlas()
    c, t = a.company, a.trip
    t.hour = 30
    c.settle(t)
    assert inbound(c, 2) == ""
    assert "Tools from Greyford" in inbound(c, 0)
    assert "2 Linen from Dunmere   /   Due day 2, 12:00" == inbound(c, 1)
    c.supply["Linen"].closed_until = 204
    before = a.snapshot().encode()
    assert "Delayed until day 9, 12:00" in inbound(c, 1)
    assert before == a.snapshot().encode()
    t.hour = 204
    c.settle(t)
    assert "No shipment in transit" in inbound(c, 1)


def test_escape_returns_to_same_goods_and_building_without_time_or_reentry():
    a = Atlas()
    before = a.snapshot().encode()

    def key(k):
        a.handle(pg.event.Event(pg.KEYDOWN, key=k), (0, 0))
        a.update(0)

    for k in (pg.K_t, pg.K_DOWN, pg.K_RETURN, pg.K_DOWN, pg.K_RETURN):
        key(k)
    assert a.visit.page == "Herbs"
    key(pg.K_ESCAPE)
    assert a.visit.page == "market" and a.visit.index == 1
    key(pg.K_ESCAPE)
    assert a.visit.page == "town" and a.visit.index == 1
    key(pg.K_ESCAPE)
    a.update(2)
    assert a.visit is None and a.snapshot().encode() == before


def test_final_hire_cancel_double_click_and_reload(monkeypatch):
    from carrion.campaign.snapshot import decode

    a = Atlas()
    a.company.hire(a.trip, "ines")
    a.company.recovering.append("ines")
    a.company.formation.remove("founder-1")
    assert a.company.hiring_pool == ("beric",) and a.company.openings == 1

    def click(rect):
        a.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), rect.center)
        a.update(0)

    before = a.snapshot().encode()
    for rect in (ENTER, row(0), row(0), BACK, BACK, BACK):
        click(rect)
    assert a.snapshot().encode() == before
    a.restore(decode(before), False)
    monkeypatch.setattr("carrion.campaign.company.ROSTER_LIMIT", 4)
    assert a.company.hire(a.trip, "beric") == "Roster full"
    assert a.snapshot().encode() == before
    monkeypatch.setattr("carrion.campaign.company.ROSTER_LIMIT", 5)
    for rect in (ENTER, row(0), row(0), row(0), row(0)):
        click(rect)
    paid = a.snapshot().encode()
    for _ in range(2):
        a.restore(decode(paid), False)
        assert a.company.hired == ["ines", "beric"] and a.trip.gold == 66
        assert not a.company.hiring_pool and not a.company.openings
        a.company.hire(a.trip, "beric")
        assert a.snapshot().encode() == paid


def test_market_basket_controls_and_reload():
    from carrion.campaign.snapshot import decode

    for road in (False, True):
        a = Atlas()
        c, t = a.company, a.trip

        def key(code, a=a):
            a.handle(pg.event.Event(pg.KEYDOWN, key=code), (0, 0))

        def click(i, button=1, a=a):
            a.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=button), row(i).center)

        if road:
            a.target = 1
            key(pg.K_RETURN)
            a.update(3)
        key(pg.K_t)
        if not road:
            click(1)
        click(5)
        click(0)
        click(0)
        click(1)
        click(1, 3)
        assert a.visit.cart == {"Linen": 1}
        key(pg.K_RIGHT)
        assert a.visit.cart == {"Linen": 1, "Herbs": 1}
        before = deepcopy((c, t))
        key(pg.K_ESCAPE)
        assert not a.visit.cart and (c, t) == before
        click(0)
        click(0)
        click(1)
        t.gold -= 1
        before = deepcopy((c, t))
        click(5)
        assert "expired" in a.visit.notice and (c, t) == before
        click(5)
        assert c.load == 2 and not a.visit.cart
        after = deepcopy((c, t))
        click(5)
        assert (c, t) == after
        restored = decode(a.snapshot().encode())
        assert (restored.company, restored.trip) == after
        key(pg.K_ESCAPE)
        click(1)
        click(0)
        click(1)
        click(5)
        assert c.load == 0 and t.gold < before[1].gold
        assert c.trade_revision == before[0].trade_revision + 2


def test_numbered_services_pause_and_restore_selection():
    from carrion.campaign.travel import TOWNS

    a = Atlas()

    def press(*keys):
        for key in keys:
            assert not a.handle(pg.event.Event(pg.KEYDOWN, key=key), (0, 0))
            a.update(1)

    for town in range(len(TOWNS)):
        a.trip.town = town
        before = a.snapshot().encode()
        press(pg.K_t, pg.K_9)
        assert a.visit.page == "town"
        for index, (page, _) in enumerate(a.visit.options()):
            press(pg.K_1 + index, pg.K_1 + index)
            assert a.visit.page == page
            press(pg.K_ESCAPE)
            assert (a.visit.page, a.visit.index) == ("town", index)
        press(pg.K_ESCAPE)
        assert a.visit is None and before == a.snapshot().encode()

    a.trip.town = 0
    press(pg.K_t, pg.K_2, pg.K_DOWN, pg.K_RETURN, pg.K_ESCAPE)
    assert (a.visit.page, a.visit.index) == ("market", 1)
    press(pg.K_ESCAPE, pg.K_4, pg.K_DOWN, pg.K_RETURN, pg.K_ESCAPE)
    assert (a.visit.page, a.visit.index) == ("party", 1)
    press(pg.K_ESCAPE, pg.K_5, pg.K_UP, pg.K_RETURN, pg.K_DOWN, pg.K_RETURN, pg.K_ESCAPE)
    assert (a.visit.page, a.visit.index) == ("duties", 1)
    press(pg.K_ESCAPE)
    assert a.visit.options()[a.visit.index][0] == "shift:1"


def test_recruit_comparison_and_equipment_handoff(monkeypatch):
    from carrion.ui import town

    def press(*keys):
        for key in keys:
            a.handle(pg.event.Event(pg.KEYDOWN, key=key), (0, 0))

    a = Atlas()
    t, c = a.trip, a.company
    c.hire(t, "ines")
    c.assign("ines", None)
    c.recovering.append("ines")
    before = a.snapshot().encode()
    press(pg.K_t, pg.K_1, pg.K_RETURN, pg.K_LEFT)
    labels = []
    monkeypatch.setattr(town, "text", lambda surface, value, *args: labels.append(value))
    a.visit.draw(pg.Surface((1280, 720)), pg.Surface((754, 648)))
    assert "Ines Vale   /   Reserve" in labels
    assert "Recovering   /   Loyalty +0   /   Daily wage 4" in labels
    assert "Day 2 at 06:00   /   Payroll 10   /   56 left" in labels
    assert "Long Shot   /   6 AP   /   Range 2-6" in labels
    assert "Long Thrust   /   4 AP   /   Range 2-3" in labels
    labels.clear()
    press(pg.K_RIGHT)
    a.visit.draw(pg.Surface((1280, 720)), pg.Surface((754, 648)))
    assert sum("Two hands / no shield" in line for line in labels) == 2
    assert "Feint   /   4 AP   /   Range 1" in labels
    assert a.snapshot().encode() == before
    press(pg.K_RETURN, pg.K_RETURN, pg.K_DOWN, pg.K_RETURN)
    assert a.visit.page == "kit" and a.visit.selected == "beric"
    assert t.gold == 66 and c.wages == 10 and c.kit("beric")[2] == "None"


def test_gear_preview_includes_other_soldiers_shield_without_mutation():
    from carrion.ui.town import equipment_preview

    a = Atlas()
    c = a.company
    c.hire(a.trip, "ines")
    before = a.snapshot().encode()
    for key, item in (("ines", "founder-1:0"), ("founder-1", "ines:0")):
        assert "Ines Vale stows" in equipment_preview(c, key, item)[1]
    assert "Cannot" in equipment_preview(c, "founder-1", "ines:2")[0]
    assert "Already" in equipment_preview(c, "ines", "ines:0")[0]
    assert a.snapshot().encode() == before
    c.equip("founder-1", "ines:0")
    assert c.owners["ines:2"] == "stash"
    assert "stash" in equipment_preview(c, "founder-1", "ines:2")[1]
    c.validate_gear()


def test_departed_road_trader_rejects_open_quote_without_repricing():
    from carrion.campaign.company import PRICES, trader_here

    pg.font.init()
    for path in ((0,), (len(PRICES), 2), (len(PRICES), 0, 0)):
        a = Atlas()
        a.target = 1
        a.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN), (0, 0))
        a.update(3)
        assert trader_here(a.trip)

        def click(rect, atlas=a):
            atlas.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), rect.center)

        click(ENTER)
        for index in path:
            click(row(index))
        assert a.visit.quote is not None
        a.trip.hour += 1
        assert not trader_here(a.trip)
        before = a.snapshot().encode()
        a.draw(pg.Surface((1280, 720)))
        click(row({1: 2, 2: 0, 3: len(PRICES)}[len(path)]))
        assert a.visit is None and not a.speed
        assert "expired" in a.notice
        assert a.snapshot().encode() == before


def test_journal_index_is_read_only_and_pauses_active_travel():
    from carrion.ui.town import REPORT_PAGES, report_row

    pg.font.init()
    a = Atlas()
    screen = pg.Surface((1280, 720))

    def key(code):
        a.handle(pg.event.Event(pg.KEYDOWN, key=code), (0, 0))

    key(pg.K_RETURN)
    a.update(1)
    assert a.speed and a.trip.progress == 1
    before = a.snapshot().encode()
    key(pg.K_j)
    for i, page in enumerate(REPORT_PAGES):
        key(pg.K_1 + i)
        assert a.visit.page == page
        a.visit.draw(screen, a.world)
        key(pg.K_1 if i else pg.K_2)
        a.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), report_row(i).center)
        assert a.visit.page == page
        a.update(30)
        assert not a.speed and a.snapshot().encode() == before
    key(pg.K_ESCAPE)
    assert a.visit is None and not a.speed
