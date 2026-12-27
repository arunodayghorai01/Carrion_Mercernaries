import pygame as pg

from carrion.campaign.travel import Journey, route
from carrion.ui.atlas import Atlas


def test_crossing():
    for free, hours, toll in [(True, 18, 0), (False, 12, 12)]:
        j = Journey()
        assert route(0, 3, free)[:2] == (hours, toll)
        assert j.depart(3, free)
        for _ in range(hours):
            j.tick()
        assert (j.town, j.food, j.gold, j.hour) == (3, 36 - hours, 120 - toll, 8 + hours)
        assert not j.stops
    assert not Journey(food=1).depart(3)
    assert not Journey(gold=0).depart(3)


def test_map_stops():
    pg.font.init()
    v = Atlas()

    def key(k):
        return v.handle(pg.event.Event(pg.KEYDOWN, key=k), (0, 0))

    key(pg.K_RETURN)
    v.update(2)
    key(pg.K_SPACE)
    v.update(8)
    assert v.trip.progress == 2
    key(pg.K_x)
    key(pg.K_3)
    v.update(1)
    assert v.trip.town == 1 and not v.trip.stops
    v.draw(pg.Surface((1280, 720)))
    key(pg.K_b)
    assert v.trip.food == 36 and v.trip.gold == 110
    assert key(pg.K_ESCAPE)


def test_zoom_pan_select_and_follow():
    from carrion.ui.atlas import XY

    pg.font.init()
    v = Atlas()
    v.handle(pg.event.Event(pg.MOUSEWHEEL, y=4), XY[1])
    assert v.zoom > 2 and v.screen_point(XY[1]).distance_to(XY[1]) < 1
    v.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=3), (400, 300))
    v.handle(pg.event.Event(pg.MOUSEMOTION), (310, 300))
    v.handle(pg.event.Event(pg.MOUSEBUTTONUP, button=3), (310, 300))
    assert abs(v.screen_point(XY[1]).x - XY[1][0] + 90) < 1
    v.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), tuple(v.screen_point(XY[1])))
    assert v.target == 1
    v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN), (0, 0))
    v.update(4.5)
    v.draw(pg.Surface((1280, 720)))
    assert v.follow and v.trip.progress == 4
    v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_0), (0, 0))
    v.draw(pg.Surface((1280, 720)))
    assert v.zoom == 1 and v.screen_point(XY[1]) == XY[1]


def test_bandit_crossing_and_return():
    from carrion.campaign.bandits import GANGS, Patrols, ambush

    for outcome, gold, hour in [("Victory", 138, 20), ("Evade", 108, 23), ("Defeat", 88, 20)]:
        t = Journey()
        patrols = Patrols()
        assert t.depart(3)
        for _ in range(12):
            patrols.tick(t)
        assert patrols.contact == GANGS[0] and t.hour == 17
        b = ambush(patrols.contact, t.hour)
        assert b.tactics and len(b.units) == 6
        assert patrols.resolve(t, outcome)
        assert not patrols.resolve(t, outcome)
        for _ in range(6):
            patrols.tick(t)
        assert (t.town, t.gold, t.hour, t.food) == (3, gold, hour, 24)
        assert (GANGS[0] in patrols.defeated) == (outcome == "Victory")


def test_southern_patrol_reverse():
    from carrion.campaign.bandits import GANGS, Patrols

    t = Journey(town=4)
    patrols = Patrols()
    assert t.depart(5)
    for _ in range(7):
        patrols.tick(t)
    assert patrols.contact == GANGS[1]


def test_road_control_and_turnaround():
    from carrion.ui.atlas import XY, road

    pg.font.init()
    v = Atlas()
    click = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
    v.handle(click, tuple(road(0, 1)[24]))
    assert v.waypoint == 3
    v.update(12)
    assert v.trip.progress == 3 and v.speed == 0 and v.trip.food == 33
    v.handle(click, XY[0])
    v.update(5)
    assert v.trip.town == 0 and not v.trip.stops and v.trip.food == 30


def test_paid_turn_and_patrol_routes():
    from carrion.campaign.bandits import GANGS, Patrols, ambush

    t = Journey(town=1)
    assert t.depart(3)
    t.tick()
    assert t.redirect(1)
    t.tick()
    assert t.gold == 108 and t.town == 1 and t.food == 34
    assert len(GANGS) == 6
    for gang in GANGS:
        for a, b in ((gang.a, gang.b), (gang.b, gang.a)):
            t = Journey(town=a)
            patrols = Patrols()
            assert t.depart(b)
            for _ in range(8):
                patrols.tick(t)
            assert patrols.contact == gang
            assert ambush(gang, t.hour).tactics


def test_free_march_retarget_pause_and_arrive():
    from carrion.ui.atlas import XY

    pg.font.init()
    v = Atlas()
    v.zoom = 1.5
    v.focus(pg.Vector2(XY[0]))
    v.steer(tuple(v.screen_point((120, 210))))
    v.update(0.5)
    assert v.march and v.march.pos != XY[0]
    here = v.march.pos
    v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE), (0, 0))
    v.update(10)
    assert v.march.pos == here
    v.steer(tuple(v.screen_point((80, 230))))
    assert v.march.pos == here
    v.update(8)
    assert v.march.pos == (80, 230) and not v.speed
    v.steer(tuple(v.screen_point(XY[0])))
    v.update(8)
    assert v.march is None and v.trip.town == 0 and v.trip.food < 36


def test_scouting_and_night():
    from carrion.campaign.bandits import GANGS, Patrols
    from carrion.campaign.overland import sight

    patrols = Patrols()
    gang = GANGS[0]
    x, y = gang.location(8)
    p = (x + 130, y)
    assert gang in patrols.visible(p, 8) and not gang.sees(p, 8)
    assert gang.radius(22) < gang.radius(8) and sight(22, 172) < sight(8, 172)
    assert gang not in patrols.visible((x + 200, y), 8)
    patrols.scout((x, y), 8)
    assert patrols.contact == gang
    patrols.resolve(Journey(), "Victory")
    assert gang not in patrols.visible((x, y), 8)


def test_cross_country_public_bridge_and_interception():
    from carrion.campaign.overland import XY, bank, river, trail

    assert not trail(XY[0], (river(400) / 2, 200))
    path = trail(XY[0], XY[3])
    assert path[-1] == XY[3] and any(abs(bank(p)) < 14 for p in path)
    v = Atlas()
    v.steer((302, 454))
    v.update(8)
    assert v.patrols.contact and v.speed == 0 and v.march.path
    v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_e), (0, 0))
    v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE), (0, 0))
    v.update(1)
    assert not v.patrols.contact


def test_woodland_conceals_patrol_and_peak_rejects_order():
    from carrion.campaign.bandits import GANGS, Patrols
    from carrion.campaign.overland import March, clear_view

    wolves = GANGS[0]
    hidden = (695, 378)
    patrols = Patrols()
    assert not clear_view(hidden, wolves.location(7))
    assert wolves not in patrols.visible(hidden, 7) and not wolves.sees(hidden, 7)
    patrols.scout(hidden, 7)
    assert not patrols.contact
    assert wolves in patrols.visible((745, 310), 7)
    m = March((180, 111), [])
    assert m.order((180, 166))
    original = m.path.copy()
    assert not m.order((300, 111)) and m.path == original


def test_free_march_speed_parity_through_woods():
    def run(speed):
        a = Atlas()
        a.steer((302, 454))
        a.speed = speed
        for _ in range(100):
            a.update(0.125)
            if a.patrols.contact:
                return a.snapshot().encode()
        raise AssertionError("Expected patrol interception")

    assert run(1) == run(4)


def test_bounty_search_road_never_tracks_hidden_patrol(monkeypatch):
    from unittest.mock import Mock

    from carrion.campaign.bandits import Gang
    from carrion.campaign.snapshot import GANG_IDS, decode
    from carrion.ui import atlas

    pg.font.init()
    a = Atlas()
    a.trip.town = 3
    for key in (pg.K_t, pg.K_1, pg.K_RETURN, pg.K_ESCAPE, pg.K_ESCAPE):
        a.handle(pg.event.Event(pg.KEYDOWN, key=key), (0, 0))
    assert a.company.bounty.accepted == 8 and a.visit is None
    a.trip.town = 0
    a.restore(decode(a.snapshot().encode()), False)
    before = a.snapshot().encode()
    label = Mock(wraps=atlas.label)
    monkeypatch.setattr(atlas, "label", label)
    screen = pg.Surface((1280, 720))

    def frame(active):
        label.reset_mock()
        a.draw(screen)
        names = [call.args[1] for call in label.call_args_list]
        assert ("Red Sash search area" in names) == active
        assert "Red Sashes" not in names
        return pg.image.tobytes(screen, "RGB")

    original = Gang.location
    target = GANG_IDS["sashes"]

    def displaced(gang, hour):
        return (910, 556) if gang == target else original(gang, hour)

    expected = frame(True)
    monkeypatch.setattr(Gang, "location", displaced)
    assert frame(True) == expected
    assert a.snapshot().encode() == before
    a.trip.town = 3
    a.company.bounty_action(a.trip, "abandon")
    a.trip.town = 0
    assert frame(False) != expected
