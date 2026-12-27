import json
import sqlite3
from contextlib import closing

import pygame as pg
import pytest

from carrion.campaign.bandits import GANGS, Patrols
from carrion.campaign.company import Company
from carrion.campaign.desktop_save import load, save
from carrion.campaign.overland import XY, March
from carrion.campaign.snapshot import Incompatible, Snapshot, decode
from carrion.campaign.travel import Journey
from carrion.ui.atlas import Atlas


def press(a, *keys):
    for k in keys:
        assert not a.handle(pg.event.Event(pg.KEYDOWN, key=k), (0, 0))


def test_restart_to_greyford(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Atlas()
    c, t = a.company, a.trip
    c.hire(t, "ines")
    c.trade(t, "Linen", 2, buy=True)
    c.parcel(t)
    a.target = 1
    press(a, pg.K_RETURN)
    a.update(3.6)
    press(a, pg.K_F5)
    a.update(10)
    assert t.hour == 11
    press(a, pg.K_y)
    b = Atlas()
    press(b, pg.K_F9, pg.K_y)
    b.update(10)
    assert b.elapsed == b.speed == 0
    assert b.snapshot() == a.snapshot()
    press(b, pg.K_SPACE)
    b.update(3)
    t, c = b.trip, b.company
    c.parcel(t)
    c.trade(t, "Linen", 2, buy=False)
    c.rest(t)
    press(b, pg.K_F5, pg.K_y)
    press(a, pg.K_F9, pg.K_y)
    a.company.parcel(a.trip)
    a.update(0)
    assert (a.trip.food, a.trip.gold, a.trip.hour) == (28, 114, 30)
    assert a.snapshot() == b.snapshot()


def test_toll_and_halt():
    t = Journey()
    assert t.depart(3)
    for _ in range(7):
        t.tick()
    t.halt = True
    a = Snapshot(t, None, Company(), Patrols(passed=True), 3, False, 4)
    b = decode(a.encode())
    assert a == b
    for _ in range(5):
        b.trip.tick()
    assert (b.trip.hour, b.trip.food, b.trip.gold) == (20, 24, 108)


def test_partial_march():
    m = March(XY[0], [])
    assert m.order(XY[3], 3)
    a = Snapshot(
        Journey(), m, Company(), Patrols({GANGS[1]}, GANGS[0], False, {GANGS[2]}), 3, True, None
    )
    for _ in range(13):
        m.tick(a.trip)
    b = decode(a.encode())
    assert a == b and b.march.ticks == 13
    while m.path:
        m.tick(a.trip)
        b.march.tick(b.trip)
    assert a == b


def test_bad_payloads_and_future_version(tmp_path):
    path = tmp_path / "test.db"
    a = Snapshot(Journey(), None, Company(), Patrols(), 1, False, None)
    for field, key, value in [
        ("trip", "town", "other"),
        ("trip", "food", True),
        ("trip", "stops", ["eastbank"]),
        ("company", "cash", [-1, 8]),
        ("company", "hired", ["ines", "ines"]),
        ("patrols", "contact", "ghost"),
    ]:
        data = json.loads(a.encode())
        data[field][key] = value
        with pytest.raises(ValueError):
            decode(json.dumps(data))
    save(path, a)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "INSERT INTO quicksave(body) VALUES (?)",
            (json.dumps(dict(json.loads(a.encode()), schema=99)),),
        )
    with pytest.raises(Incompatible):
        load(path)
    with pytest.raises(Incompatible):
        save(path, a)


def test_recovery_and_cancel(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Atlas()
    press(a, pg.K_F9, pg.K_y)
    assert a.trip.gold == 120 and "No quicksave" in a.notice
    press(a, pg.K_F5, pg.K_y)
    a.trip.gold = 75
    press(a, pg.K_F9, pg.K_ESCAPE)
    assert a.trip.gold == 75
    press(a, pg.K_F5, pg.K_y)
    path = next(tmp_path.rglob("*.sqlite3"))
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("UPDATE quicksave SET body='{' WHERE revision=2")
    press(a, pg.K_F9, pg.K_y)
    assert a.trip.gold == 120 and "recovered" in a.notice
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("UPDATE quicksave SET body='{'")
    a.trip.gold = 12
    press(a, pg.K_F9, pg.K_y)
    assert a.trip.gold == 12 and "failed" in a.notice


def test_schema_one_fixture_and_failed_rotation(tmp_path):
    from pathlib import Path

    raw = (Path(__file__).parent / "fixtures/blackwater-v1.json").read_text(encoding="utf8")
    state = decode(raw)
    assert state.trip.hour == 11 and state.trip.stops == (1,)
    assert state.company.hired == ["ines"] and state.company.deadline == 16
    path = tmp_path / "rollback.db"
    save(path, state)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "CREATE TRIGGER fail_rotation BEFORE DELETE ON quicksave "
            "BEGIN SELECT RAISE(ABORT, 'interrupted'); END"
        )
    state.trip.tick()
    save(path, state)
    state.trip.tick()
    with pytest.raises(sqlite3.Error):
        save(path, state)
    assert load(path)[0].trip.hour == 12


def test_manual_upgrade_and_recovery(tmp_path):
    from pathlib import Path

    from carrion.campaign.desktop_save import manuals, save_manual

    path = tmp_path / "old.db"
    raw = (Path(__file__).parent / "fixtures/blackwater-v1.json").read_text(encoding="utf8")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE quicksave(revision INTEGER PRIMARY KEY, body TEXT NOT NULL)")
        db.execute("INSERT INTO quicksave VALUES(7,?)", (raw,))
    assert manuals(path, "vale") == []
    state, _ = load(path)
    save_manual(path, state, "vale", "Bridge")
    (first,) = manuals(path, "vale")
    assert first.saved_utc.endswith("Z") and first.state == state
    state.trip.tick()
    save_manual(path, state, "other", "Bridge")
    with pytest.raises(FileExistsError):
        save_manual(path, state, "vale", "Bridge")
    save_manual(path, state, "vale", "Bridge", expected_head=first.head)
    with pytest.raises(FileExistsError):
        save_manual(path, state, "vale", "Bridge", expected_head=first.head)
    (latest,) = manuals(path, "vale")
    assert latest.state.trip.hour == 12
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("UPDATE manual SET body='{' WHERE revision=?", (latest.head,))
        assert db.execute("SELECT * FROM quicksave").fetchall() == [(7, raw)]
    (backup,) = manuals(path, "vale")
    assert backup.recovered and backup.state == first.state and backup.head == latest.head
    assert manuals(path, "other")[0].state == state
    assert load(path) == (first.state, False)


def test_picker_resume_and_cancel(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Atlas()
    a.company.hire(a.trip, "ines")
    a.target = 1
    press(a, pg.K_RETURN)
    expected = a.snapshot().encode()
    press(a, pg.K_F6, pg.K_n)
    a.update(10)
    for ch in "Vale":
        a.handle(pg.event.Event(pg.KEYDOWN, key=ord(ch.lower()), unicode=ch), (0, 0))
    press(a, pg.K_RETURN)
    assert a.picker is None and a.snapshot().encode() == expected
    b = Atlas()
    click = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
    b.handle(click, (765, 708))
    assert b.picker.rows[0].name == "Vale"
    press(b, pg.K_s, pg.K_ESCAPE)
    b.handle(click, (720, 550))
    assert b.picker.mode == "Load"
    b.handle(click, (720, 550))
    assert b.snapshot().encode() == expected and b.speed == 0 and b.picker is None


def test_continue_rotation_and_recovery(tmp_path, monkeypatch):
    from carrion.campaign.desktop_save import autosave, latest, save_manual
    from carrion.ui.controls import settings_path

    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Atlas(persist=True)
    assert not a.resume_latest()
    path = settings_path().with_name("blackwater.sqlite3")
    save(path, a.snapshot())
    a.trip.gold = 90
    save_manual(path, a.snapshot(), "second", "Road")
    assert latest(path)[0].trip.gold == 90
    for gold in range(4):
        a.trip.gold = gold
        autosave(path, a.snapshot(), "first")
    autosave(path, a.snapshot(), "second")
    with closing(sqlite3.connect(path)) as db, db:
        assert db.execute(
            "SELECT campaign,count(*) FROM autosave GROUP BY campaign ORDER BY campaign"
        ).fetchall() == [("first", 3), ("second", 1)]
        db.execute("UPDATE autosave SET body='{' WHERE revision>=4")
    b = Atlas(persist=True)
    assert b.resume_latest() and b.trip.gold == 2 and "recovered" in b.notice
    assert load(path)[0].trip.gold == 120
    b.trip.gold = 83
    save(path, b.snapshot())
    assert latest(path)[0].trip.gold == 83


def test_arrive_then_work_autosaves(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Atlas(persist=True)
    press(a, pg.K_b)
    assert not list(tmp_path.rglob("*.sqlite3"))
    a.target = 1
    a.patrols.defeated.update(GANGS)
    a.company.bounty.close("unavailable", "sashes:cleared")
    press(a, pg.K_RETURN)
    a.update(20)
    b = Atlas(persist=True)
    assert b.resume_latest() and b.trip.town == 1 and b.speed == 0
    assert b.snapshot().encode() == a.snapshot().encode()
    b.trip.gold = 0
    press(b, pg.K_b)
    c = Atlas()
    assert c.resume_latest() and c.trip.hour == a.trip.hour + 12
    assert c.snapshot().encode() == b.snapshot().encode()


def test_auto_picker_and_empty_continue(tmp_path, monkeypatch):
    from carrion.ui.title import Title

    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    menu = Title()
    menu.refresh_saves()
    assert not menu.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_r), (0, 0))
    a = Atlas(persist=True)
    a.trip.food = 1
    press(a, pg.K_b, pg.K_b)
    menu.refresh_saves()
    assert menu.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_r), (0, 0)) == "resume"
    press(a, pg.K_F6, pg.K_RIGHT, pg.K_s)
    assert a.picker.mode == ""
    press(a, pg.K_RETURN, pg.K_y)
    assert a.trip.food == 19 and a.trip.gold == 110


def test_portable_campaign(tmp_path):
    from pathlib import Path

    from carrion.campaign.desktop_save import latest
    from tools.campaign_transfer import export_latest, import_slot

    old, new = tmp_path / "old.db", tmp_path / "new.db"
    portable = tmp_path / "vale.json"
    fixture = Path(__file__).parent / "fixtures/blackwater-v1.json"
    import_slot(old, fixture, "Dunmere")
    assert not export_latest(old, portable)
    import_slot(new, portable, "Greyford")
    expected = decode(fixture.read_text(encoding="utf8"))
    assert latest(new) == (expected, False)
    with pytest.raises(FileExistsError):
        export_latest(old, portable)
    with pytest.raises(FileExistsError):
        import_slot(new, portable, "Greyford")
    portable.write_text('{"schema":999}', encoding="utf8")
    with pytest.raises(Incompatible):
        import_slot(new, portable, "Future")
    assert latest(new) == (expected, False)


def exercise_repeated_journey(roundtrip):
    from carrion.campaign.encounter import deploy

    state = Snapshot(Journey(), None, Company(), Patrols(), 1, False, None)
    c, t = state.company, state.trip
    c.hire(t, "ines")
    c.equip("ines", "founder-1:0")
    c.assign("founder-2", None)
    owners = c.owners.copy()

    def resume(original):
        for _ in range(2):
            restored = roundtrip(original)
            assert restored == original
            assert restored.company.owners == owners
            assert restored.company.reserves == ("founder-2",)
            original = restored
        return original

    c.parcel(t)
    assert t.depart(1)
    for _ in range(6):
        t.tick()
    c.parcel(t)
    state = resume(state)
    state.company.parcel(state.trip)
    assert state.trip.gold == 114
    state.company.rest(state.trip)
    state = resume(state)
    state.company.settle(state.trip)
    assert state.trip.gold == 110 and state.company.next_pay == 54
    state.target = 3
    assert state.trip.depart(3)
    state = resume(state)
    state.trip.tick()
    assert state.trip.gold == 98
    state = resume(state)
    while state.trip.stops:
        state.trip.tick()
    assert (state.trip.gold, state.trip.hour, state.trip.town) == (98, 36, 3)
    state.patrols.contact = GANGS[0]
    encounter, battle = deploy(state)
    for unit, side in zip(battle.units, battle.side, strict=True):
        if side:
            unit.hp = 0
    report = battle.results()
    encounter.apply(state, report)
    state = resume(state)
    assert not encounter.apply(state, report)
    assert state.trip.gold == 98 + GANGS[0].reward
    state.free = True
    state.march = March(XY[3], [])
    assert state.march.order(XY[0], 0)
    for _ in range(13):
        state.march.tick(state.trip)
    path = state.march.path.copy()
    state.march.path.clear()
    state.march.town = None
    restored = resume(state)
    for s in (state, restored):
        assert s.march.order(XY[0], 0) and path
        while s.march.path:
            s.march.tick(s.trip)
    assert state == restored


def test_repeated_desktop_journey(tmp_path):
    path = tmp_path / "repeat.db"

    def roundtrip(state):
        save(path, state)
        return load(path)[0]

    exercise_repeated_journey(roundtrip)


def test_market_revision_and_legacy_load(tmp_path):
    state = Snapshot(Journey(), None, Company(), Patrols(), 1, False, None)
    legacy = json.loads(state.encode())
    legacy["schema"] = 4
    legacy["company"].pop("trade_revision")
    legacy["company"].pop("contracts")
    legacy["company"].pop("camp")
    legacy["company"].pop("duties")
    legacy["company"].pop("supply")
    for key in ("standing", "heat", "reputation", "care", "rescues", "missed_pay", "control", "rival_start", "rival_phase", "passage", "residents", "relief_stock", "ration_lots"):
        legacy["company"].pop(key)
    legacy["company"].update(deadline=state.company.deadline, paid=state.company.paid)
    legacy["company"]["cash"].pop()
    legacy["company"]["stalls"].pop()
    assert decode(json.dumps(legacy)) == state
    c, t = state.company, state.trip
    q = c.quote(t)
    cart = {"Iron": 2, "Linen": 3}
    c.checkout(t, cart, buy=True, quote=q)
    assert c.load == 9 and t.gold == 89 and c.trade_revision == 1
    path = tmp_path / "market.db"
    save(path, state)
    restored = load(path)[0]
    assert restored == state
    assert "expired" in restored.company.checkout(restored.trip, cart, buy=True, quote=q)
    assert restored == state
    for s in (state, restored):
        s.company.checkout(s.trip, cart, buy=False, quote=s.company.quote(s.trip))
    assert restored == state and state.company.load == 0 and t.gold == 110


@pytest.mark.parametrize("ending", ["paid", "returned", "refused", "abandoned"])
def test_journal_outcomes(tmp_path, ending):
    a = Atlas()
    t, c = a.trip, a.company
    if ending == "refused":
        press(a, pg.K_t, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN, pg.K_DOWN, pg.K_RETURN)
        assert a.visit.page == "decline" and not c.parcel_end
        press(a, pg.K_ESCAPE)
        assert not c.parcel_end and not c.load
        press(a, pg.K_DOWN, pg.K_RETURN, pg.K_RETURN, pg.K_ESCAPE, pg.K_ESCAPE)
    else:
        c.parcel(t)
        assert c.load == 1 and c.deadline == 16
        if ending == "paid":
            assert t.depart(1)
            t.tick()
            a.speed = 1
            press(a, pg.K_j)
            a.update(10)
            assert a.visit.page == "journal" and not a.speed and t.hour == 9
            press(a, pg.K_ESCAPE)
            while t.stops:
                t.tick()
            t.hour = 16
            c.parcel(t)
        elif ending == "abandoned":
            press(a, pg.K_t, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN, pg.K_RETURN, pg.K_RETURN)
        else:
            t.hour = 17
            expired = decode(a.snapshot().encode())
            assert expired.company.journal(expired.trip).startswith("Expired")
            assert expired.company.load == 1
            c.parcel(t)
    assert c.parcel_end == ending and c.load == 0
    assert t.gold == (144 if ending == "paid" else 120)
    path = tmp_path / "journal.db"
    save(path, a.snapshot())
    for _ in range(2):
        restored = load(path)[0]
        assert restored.company.journal(restored.trip) == c.journal(t)
        restored.company.parcel(restored.trip)
        restored.company.decline(restored.trip)
        assert restored == a.snapshot()
    if ending == "paid":
        old = json.loads(a.snapshot().encode())
        old["schema"] = 6
        old["company"].pop("contracts")
        old["company"].pop("camp")
        old["company"].pop("duties")
        old["company"].pop("supply")
        for key in ("standing", "heat", "reputation", "care", "rescues", "missed_pay", "control", "rival_start", "rival_phase", "passage", "residents", "relief_stock", "ration_lots"):
            old["company"].pop(key)
        old["company"].update(deadline=c.deadline, paid=c.paid)
        assert decode(json.dumps(old)).company.parcel_end == "paid"
        old["schema"] = 7
        old["company"]["parcel_end"] = "refused"
        with pytest.raises(ValueError):
            decode(json.dumps(old))


@pytest.mark.parametrize("leave", [False, True])
def test_interrupted_second_watch(tmp_path, monkeypatch, leave):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Atlas(persist=True)
    a.company.hire(a.trip, "ines")
    a.company.recovering.append("ines")
    press(a, pg.K_t, *([pg.K_DOWN] * 4), pg.K_RETURN, pg.K_DOWN, pg.K_RETURN)
    assert not a.visit and a.company.camp and a.trip.hour == 20 and a.trip.food == 35
    before = a.snapshot().encode()
    press(a, pg.K_RETURN, pg.K_b)
    a.update(60)
    assert a.snapshot().encode() == before
    b = Atlas(persist=True)
    assert b.resume_latest() and b.snapshot().encode() == before
    press(b, pg.K_t)
    assert b.visit.page == "watch"
    if leave:
        press(b, pg.K_DOWN)
    press(b, pg.K_RETURN)
    assert b.company.camp is None and not b.visit
    assert (b.trip.hour, b.trip.food, b.trip.gold) == ((20, 35, 90) if leave else (30, 34, 86))
    assert b.company.recovering == (["ines"] if leave else [])
    for _ in range(2):
        restored = Atlas(persist=True)
        assert restored.resume_latest()
        restored.company.end_watch(restored.trip, leave=False)
        restored.update(0)
        assert restored.snapshot() == b.snapshot()
    invalid = json.loads(before)
    invalid["company"]["camp"]["dawn"] += 1
    with pytest.raises(ValueError):
        decode(json.dumps(invalid))


def test_short_or_hungry_watch_cannot_start():
    for t in (Journey(hour=5), Journey(food=1)):
        c = Company()
        before = (t.hour, t.food, t.gold)
        c.start_watch(t)
        assert c.camp is None and (t.hour, t.food, t.gold) == before


@pytest.mark.parametrize("leave", [True, False])
def test_duties_applied_once_per_completed_watch(tmp_path, leave):
    a = Atlas()
    t, c = a.trip, a.company
    c.hire(t, "ines")
    c.recovering.extend(["ines", "founder-3"])
    c.cargo.update(Linen=2, Herbs=2, Bandages=1)
    c.plan_watch(0, "Craft", "founder-1")
    c.plan_watch(0, "Medic", "founder-2")
    c.plan_watch(1, "Cook", "founder-1")
    c.plan_watch(1, "Craft", "founder-2")
    for key in ("ines", "unknown", "founder-1"):
        with pytest.raises(ValueError):
            c.plan_watch(0, "Watch", key)
    path = tmp_path / "duties.db"
    save(path, a.snapshot())
    before = load(path)[0]
    assert before.company.duties == c.duties
    c.start_watch(t)
    assert c.recovering == ["founder-3"]
    assert (c.cargo["Linen"], c.cargo["Bandages"], c.cargo["Herbs"], t.food) == (1, 1, 2, 35)
    with pytest.raises(ValueError):
        c.plan_watch(1, "Cook", None)
    save(path, a.snapshot())
    for _ in range(2):
        restored = load(path)[0]
        assert restored == a.snapshot()
    party, trip = restored.company, restored.trip
    party.end_watch(trip, leave=leave)
    assert party.duties == [{}, {}]
    assert (party.cargo["Linen"], party.cargo["Bandages"], party.cargo["Herbs"]) == (
        (1, 1, 2) if leave else (0, 2, 1)
    )
    assert (trip.gold, trip.hour, trip.food) == ((90, 20, 35) if leave else (86, 30, 35))
    assert party.recovering == (["founder-3"] if leave else [])
    save(path, restored)
    for _ in range(2):
        final = load(path)[0]
        final.company.end_watch(final.trip, leave=False)
        final.company.settle(final.trip)
        assert final == restored
    if not leave:
        before.company.rest(before.trip)
        assert before == restored


def test_watch_picker_validation_and_migration():
    a = Atlas()
    press(a, pg.K_t, *([pg.K_DOWN] * 4), pg.K_RETURN, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN)
    press(a, pg.K_DOWN, pg.K_RETURN, pg.K_RETURN)
    assert a.company.duties == [{"Cook": "founder-1"}, {}]
    press(a, pg.K_UP, pg.K_RETURN, pg.K_RETURN)
    assert "Already assigned" in a.visit.notice
    data = json.loads(a.snapshot().encode())
    data["company"]["duties"][0]["Watch"] = "founder-1"
    with pytest.raises(ValueError):
        decode(json.dumps(data))
    data["schema"] = 9
    data["company"]["contracts"].pop("charcoal")
    data["company"].pop("duties")
    data["company"].pop("supply")
    for key in ("standing", "heat", "reputation", "care", "rescues", "missed_pay", "control", "rival_start", "rival_phase", "passage", "residents", "relief_stock", "ration_lots"):
        data["company"].pop(key)
    assert decode(json.dumps(data)).company.duties == [{}, {}]
    press(a, pg.K_ESCAPE, pg.K_DOWN, pg.K_RETURN, pg.K_RETURN)
    assert a.company.duties == [{}, {}]


@pytest.mark.parametrize("leave", [False, True])
def test_wage_dispute_survives_reload_without_double_collection(tmp_path, monkeypatch, leave):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Atlas(persist=True)
    c, t = a.company, a.trip
    c.hire(t, "ines")
    c.recovering.append("ines")
    t.gold = 2
    c.cargo["Linen"] = 1
    c.plan_watch(1, "Craft", "founder-1")
    assert c.shortfall(t) == 2
    press(a, pg.K_t, *([pg.K_DOWN] * 4), pg.K_RETURN, pg.K_RETURN)
    assert c.camp and not a.visit
    assert (t.hour, t.food, t.gold, c.arrears, c.next_pay) == (20, 35, 2, 0, 30)
    b = Atlas(persist=True)
    assert b.resume_latest()
    press(b, pg.K_t)
    assert b.visit.page == "watch" and b.company.shortfall(b.trip) == 2
    if leave:
        press(b, pg.K_DOWN)
    press(b, pg.K_RETURN)
    for _ in range(2):
        r = Atlas(persist=True)
        assert r.resume_latest()
        r.update(0)
        assert r.snapshot() == b.snapshot()
    c, t = r.company, r.trip
    if leave:
        assert (t.gold, c.arrears, t.food, c.next_pay) == (2, 0, 35, 30)
        assert c.recovering == ["ines"] and c.cargo["Linen"] == 1
    else:
        assert (t.gold, c.arrears, t.food, c.next_pay) == (0, 2, 34, 54)
        assert not c.recovering and c.cargo["Bandages"] == 1
        t.gold = 5
        c.settle(t)
        c.settle(t)
        assert t.gold == 3 and not c.arrears


@pytest.mark.parametrize("shifts,herbs,food", [([1], 1, 1), ([0, 1], 2, 0), ([0, 1], 1, 1)])
def test_camp_meals_match_preview_on_reload(shifts, herbs, food):
    a = Atlas()
    t, c = a.trip, a.company
    t.food = food
    c.cargo["Herbs"] = herbs
    for i in shifts:
        c.plan_watch(i, "Cook", "founder-1")
    assert c.meals() == (food, herbs)
    c.start_watch(t)
    assert c.camp is not None
    state = decode(a.snapshot().encode())
    assert state.company.meals() == (t.food, c.cargo["Herbs"])
    if not t.food:
        broken = json.loads(state.encode())
        broken["company"]["cargo"]["Herbs"] = 0
        with pytest.raises(ValueError):
            decode(json.dumps(broken))
    state.company.end_watch(state.trip, leave=False)
    assert state.trip.food == state.company.cargo["Herbs"] == 0
    assert state.trip.hour == 30
    c.end_watch(t, leave=True)
    assert t.food + c.cargo["Herbs"] == 1


def test_week_closure_and_monthly_supply_ledger(tmp_path):
    a = Atlas()
    c, t = a.company, a.trip
    lane = c.supply["Linen"]
    lane.closed_until = 30 + 7 * 24 + 6
    t.hour = 30
    c.settle(t)
    assert lane.cargo == 2 and c.stalls[1]["Linen"] == 6
    t.hour = lane.closed_until - 1
    c.settle(t)
    assert c.stalls[1]["Linen"] == 0 and c.shortage("Linen", 1) == 4
    costly = c.price("Linen", 1)
    assert costly[0] > 9
    path = tmp_path / "road.db"
    save(path, a.snapshot())
    restored = load(path)[0]
    assert restored == a.snapshot()
    restored.trip.hour += 1
    market = restored.company
    market.settle(restored.trip)
    assert market.stalls[1]["Linen"] == 2 and market.shortage("Linen", 1) == 2
    assert market.price("Linen", 1)[0] < costly[0]
    market.settle(restored.trip)
    assert market.supply["Linen"].delivered == 2
    for hour in range(restored.trip.hour, 30 * 24 + 9):
        restored.trip.hour = hour
        market.settle(restored.trip)
    t.hour = restored.trip.hour
    c.settle(t)
    assert restored == a.snapshot()
    assert market.cash == [100, 100, 45] and t.gold == 120
    for item, ledger in c.supply.items():
        assert ledger.dispatched == ledger.delivered + ledger.lost + ledger.cargo
        assert (
            16 + ledger.produced - ledger.consumed - ledger.lost
            == sum(stall[item] for stall in c.stalls[:2]) + ledger.cargo
        )
        assert all(stall[item] >= 0 for stall in c.stalls)
    data = json.loads(restored.encode())
    data["company"]["supply"]["Tools"]["cargo"] += 1
    with pytest.raises(ValueError):
        decode(json.dumps(data))


def test_supply_migration_and_no_same_stall_profit():
    a = Atlas()
    a.trip.hour = 130
    data = json.loads(a.snapshot().encode())
    data["schema"] = 10
    data["company"]["contracts"].pop("charcoal")
    data["company"].pop("supply")
    for key in ("standing", "heat", "reputation", "care", "rescues", "missed_pay", "control", "rival_start", "rival_phase", "passage", "residents", "relief_stock", "ration_lots"):
        data["company"].pop(key)
    restored = decode(json.dumps(data))
    t, c = restored.trip, restored.company
    c.settle(t)
    assert c.stalls == a.company.stalls
    assert c.supply["Tools"].next_dawn == 150
    c.trade(t, "Tools", 8, buy=True)
    assert c.shortage("Tools", 0) == 4
    c.trade(t, "Tools", 8, buy=False)
    assert t.gold < 120


def test_trading_only_route_and_lost_manifest():
    a = Atlas()
    c, t = a.company, a.trip
    for dest, item in [(1, "Linen"), (0, "Tools")] * 2:
        if t.food < 6:
            assert t.provision()
        assert "complete" in c.trade(t, item, 3, buy=True)
        assert t.depart(dest)
        while t.stops:
            t.tick()
            c.settle(t)
        assert "complete" in c.trade(t, item, 3, buy=False)
    assert t.gold > 120 and t.gold + sum(c.cash) == 365 and not c.load
    for item, lane in c.supply.items():
        assert lane.bought_from_company == lane.sold_to_company == 6
        assert (
            sum(row[item] for row in c.stalls[:2]) + lane.cargo
            == 16 + lane.produced - lane.consumed
        )
    # A delayed duplicate event cannot destroy a later dispatch.
    b = Atlas()
    b.trip.hour = 30
    b.company.settle(b.trip)
    lane = b.company.supply["Tools"]
    assert lane.intercept(30, 36) == 2
    replay = decode(b.snapshot().encode())
    lane = replay.company.supply["Tools"]
    assert lane.intercept(30, 36) == 0 and lane.lost == 2
    replay.trip.hour = 54
    replay.company.settle(replay.trip)
    assert lane.cargo == 3 and lane.intercept(54, 36) == 0
    replay.trip.hour = 60
    replay.company.settle(replay.trip)
    assert lane.delivered == 3 and lane.lost == 2 and lane.cargo == 0


def test_patrolled_trade_with_bridge_costs_and_reloads():
    def journey(reload):
        a = Atlas()
        t, c = a.trip, a.company
        c.hire(t, "ines")
        start = t.gold
        encounters = 0
        for dest, item, count in [
            (1, "Linen", 8), (3, "", 0), (1, "", 0), (0, "Tools", 8),
            (1, "Linen", 3), (0, "Tools", 1),
        ]:
            if item:
                assert "complete" in c.trade(t, item, count, buy=True)
            assert t.depart(dest)
            while t.stops:
                a.speed = 1
                a.update(1)
                if reload:
                    a.restore(decode(a.snapshot().encode()), False)
                    t, c = a.trip, a.company
                if a.patrols.contact:
                    encounters += 1
                    assert a.patrols.contact == GANGS[0]
                    deadline = c.supply["Linen"].closed_until
                    assert deadline == t.hour + 72
                    a.update(0)
                    press(a, pg.K_e)
                    assert c.supply["Linen"].closed_until == deadline
            if item:
                assert "complete" in c.trade(t, item, count, buy=False)
        assert encounters == 2 and not a.patrols.defeated
        assert t.food == 0 and t.provision()
        assert t.gold == start + 40 - 24 - 4 - 10 and not c.arrears
        assert t.gold > start and not c.load
        assert t.provision() and t.food == 36
        assert t.gold == start - 8
        lane = c.supply["Linen"]
        assert lane.closed_until > t.hour and not c.supply["Tools"].closed_until
        return a.snapshot().encode()

    assert journey(True) == journey(False)


def test_bridge_contact_delays_imports_until_one_recovery():
    a = Atlas()
    t, c = a.trip, a.company
    t.town, t.hour = 1, 30
    c.settle(t)
    assert t.depart(3)
    a.speed = 1
    a.update(6)
    assert a.patrols.contact == GANGS[0]
    press(a, pg.K_e)
    lane = c.supply["Linen"]
    assert lane.cargo == 2 and lane.delivered == 0
    t.hour = lane.closed_until - 1
    c.settle(t)
    assert c.shortage("Linen", 1) == 4
    t.hour += 1
    c.settle(t)
    c.settle(t)
    assert lane.delivered == 2 and c.shortage("Linen", 1) == 2


def test_direct_trade_pays_wages_and_restores_full_provisions():
    a = Atlas()
    t, c = a.trip, a.company
    c.hire(t, "ines")
    start = t.gold
    for dest, item in [(1, "Linen"), (0, "Tools")] * 2:
        assert "complete" in c.trade(t, item, 4, buy=True)
        assert t.depart(dest)
        a.speed = 1
        a.update(6)
        assert not a.patrols.contact and t.town == dest
        assert "complete" in c.trade(t, item, 4, buy=False)
    assert t.provision() and t.provision() and t.food == 36
    assert t.gold == start + 32 - 4 - 20 and not c.arrears and not c.load


def test_local_warrant_survives_sale_and_restitution_is_final():
    a = Atlas()
    t, c = a.trip, a.company
    c.reputation["fixture"] = 5
    assert not c.report_theft(t, None)
    assert c.report_theft(t, "merchant")
    assert "complete" in c.trade(t, "Linen", 1, buy=True)
    assert "complete" in c.trade(t, "Linen", 1, buy=False)
    a.restore(decode(a.snapshot().encode()), False)
    t, c = a.trip, a.company
    due = c.restitution(t)
    assert due == 10 and c.heat[0] == 1
    t.town = 1
    assert not c.pay_restitution(t, due) and c.standing[1] == 0
    t.town = 0
    t.gold = due - 1
    assert not c.pay_restitution(t, due) and c.heat[0] == 1
    t.gold = 30
    assert not c.pay_restitution(t, due + 1)
    assert c.pay_restitution(t, due)
    saved = decode(a.snapshot().encode())
    assert not saved.company.pay_restitution(saved.trip, due)
    assert saved.trip.gold == 20 and saved.company.standing[0] == -1
    assert saved.company.reputation == {"fixture": 5}
    data = json.loads(saved.encode())
    data["company"]["heat"][0] = -1
    with pytest.raises(ValueError):
        decode(json.dumps(data))


def test_witnessed_theft_preview_and_replay():
    a = Atlas()
    t, c = a.trip, a.company
    before = a.snapshot().encode()
    press(a, pg.K_t, pg.K_UP, pg.K_RETURN)
    assert a.visit.page == "theft" and before == a.snapshot().encode()
    quote = a.visit.quote
    press(a, pg.K_DOWN, pg.K_RETURN)
    assert c.cargo["Herbs"] == 1 and c.stalls[0]["Herbs"] == 7
    assert c.heat[:2] == [1, 0] and c.standing[:2] == [-1, 0]
    assert "complete" in c.trade(t, "Herbs", 1, buy=False)
    a.restore(decode(a.snapshot().encode()), False)
    t, c = a.trip, a.company
    assert c.restitution(t) == 10 and c.reputation["guild"] == -1
    assert c.pay_restitution(t, 10)
    paid = a.snapshot().encode()
    assert c.take_herbs(t, quote) == "Offer expired"
    assert paid == a.snapshot().encode()


def test_medic_memory_and_personal_favor_only_once():
    a = Atlas()
    c, t = a.company, a.trip
    c.recovering.append("founder-3")
    c.cargo["Bandages"] = 3
    c.plan_watch(0, "Medic", "founder-1")
    c.rest(t)
    key = "founder-3:founder-1"
    assert c.pending_favor("founder-3") == key
    a.restore(decode(a.snapshot().encode()), False)
    c, t = a.company, a.trip
    c.end_watch(t, leave=True)
    assert c.repay_care(key)
    saved = decode(a.snapshot().encode())
    assert not saved.company.repay_care(key)
    assert saved.company.cargo["Bandages"] == 1
    assert saved.company.loyalty("founder-3") == 1
    assert saved.company.loyalty("founder-1") == 0
    assert saved.company.undo_favor(key)
    saved = decode(saved.encode())
    assert not saved.company.undo_favor(key)
    assert saved.company.cargo["Bandages"] == 2
    assert saved.company.loyalty("founder-3") == 0
    assert saved.company.pending_favor("founder-3") == key


def test_missed_pay_is_one_reversible_grievance_per_hire():
    a = Atlas()
    a.company.hire(a.trip, "ines")
    a.trip.hour, a.trip.gold = 30, 1
    for _ in range(3):
        a.company.settle(a.trip)
        a.restore(decode(a.snapshot().encode()), False)
        assert a.company.arrears == 3 and a.company.loyalty("ines") == -1
        assert a.company.missed_pay == {"ines": 30}
    a.trip.gold = 8
    for _ in range(3):
        a.company.settle(a.trip)
        a.restore(decode(a.snapshot().encode()), False)
        assert a.trip.gold == 5 and a.company.loyalty("ines") == 0
        assert a.company.missed_pay == {"ines": 30}


def test_greyford_changes_hands_during_delivery():
    a = Atlas()
    c, t = a.company, a.trip
    c.hire(t, "ines")
    c.parcel(t)
    assert t.depart(1)
    t.tick()
    before = a.snapshot().encode()
    assert c.transfer_control("greyford", "rival", 1)
    assert not c.transfer_control("greyford", "rival", 1)
    old = decode(before).company
    assert (c.stalls, c.cash, c.hired, c.owners) == (old.stalls, old.cash, old.hired, old.owners)
    a.restore(decode(a.snapshot().encode()), False)
    t, c = a.trip, a.company
    while t.stops:
        a.patrols.tick(t)
    assert t.town == 1 and c.ruler(1) == "rival" and c.ruler(0) == "local"
    gold = t.gold
    assert "Rival company" in c.parcel(t) and t.gold == gold + 24
    assert "complete" in c.trade(t, "Tools", 1, buy=True)
    assert t.provision()
    saved = decode(a.snapshot().encode())
    gold = saved.trip.gold
    saved.company.parcel(saved.trip)
    assert saved.trip.gold == gold
    assert saved.company.transfer_control("greyford", "local", 2)
    assert not saved.company.transfer_control("greyford", "rival", 1)
    assert saved.company.ruler(1) == "local"


def test_autonomous_siege_mid_contract_and_relief():
    a = Atlas()
    t, c = a.trip, a.company
    t.hour = 243
    c.settle(t)
    assert c.rival_phase == 1 and c.supply["Linen"].cargo
    c.parcel(t)
    assert t.depart(1)
    for _ in range(6):
        a.speed = 1
        a.update(1)
        a.restore(decode(a.snapshot().encode()), False)
    t, c = a.trip, a.company
    assert c.control["greyford"] == [1, "rival"] and c.rival_phase == 2
    assert "Rival company" in c.parcel(t)
    assert t.gold == 144 and t.provision()
    assert t.depart(0)
    while t.stops:
        a.patrols.tick(t)
    assert "complete" in c.trade(t, "Linen", 1, buy=True)
    t.hour = 293
    c.settle(t)
    lane = c.supply["Linen"]
    assert c.shortage("Linen", 1) > 0
    delivered = lane.delivered
    t.hour = 294
    c.settle(t)
    assert lane.delivered == delivered + 2
    assert c.control["greyford"] == [2, "local"] and c.rival_phase == 3
    for _ in range(3):
        saved = decode(a.snapshot().encode())
        saved.company.settle(saved.trip)
        saved.company.parcel(saved.trip)
        assert saved == a.snapshot()


@pytest.mark.parametrize("permit", [True, False])
def test_local_pass_or_single_pursuit(permit):
    a = Atlas()
    t, c = a.trip, a.company
    c.report_theft(t, "merchant")
    if permit:
        assert c.buy_pass(t) and not c.buy_pass(t)
    assert t.depart(1)
    for _ in range(6):
        a.speed = 1
        a.update(1)
        a.restore(decode(a.snapshot().encode()), False)
    t, c = a.trip, a.company
    assert t.hour == (14 if permit else 16)
    assert t.gold == (117 if permit else 120) and c.heat[:2] == [1, 0]
    assert not c.buy_pass(t) and not c.pursue(t)
    assert t.depart(0)
    a.speed = 1
    a.update(6)
    assert not c.pursue(t) and c.pay_restitution(t, 10)
    assert not c.passage and not c.heat[0]


def test_cross_country_guard_delay_survives_resume():
    from carrion.campaign.overland import TICKS

    a = Atlas()
    a.company.report_theft(a.trip, "merchant")
    a.march = March(XY[0], [])
    assert a.march.order(XY[3], 3)
    for _ in range(2):
        a.speed = 1
        a.update(1 / TICKS)
        a.restore(decode(a.snapshot().encode()), False)
        assert a.trip.hour == 10
        assert a.company.passage == {"dunmere": "pursued"}


@pytest.mark.parametrize("buy_back", [True, False])
def test_relief_or_occupation_preserves_merchants(buy_back):
    a = Atlas()
    t, c = a.trip, a.company
    t.hour = 222
    c.settle(t)
    assert "complete" in c.trade(t, "Linen", 2, buy=True)
    assert t.depart(1)
    while t.stops:
        a.patrols.tick(t)
    c.settle(t)
    assert "complete" in c.trade(t, "Linen", 2, buy=False)
    if buy_back:
        assert "complete" in c.trade(t, "Linen", 1, buy=True)
    residents = {"dunmere-merchant": 1, "greyford-merchant": 1 + int(buy_back)}
    for _ in range(3):
        a.restore(decode(a.snapshot().encode()), False)
        t, c = a.trip, a.company
        t.hour = 246
        c.settle(t)
        assert c.residents == residents
        assert c.rival_phase == (2 if buy_back else 4)
        assert c.ruler(1) == ("rival" if buy_back else "local")
        assert c.standing[1] == c.reputation.get("guild", 0) == int(not buy_back)
    t.hour = 294
    c.settle(t)
    assert c.residents == residents and c.ruler(1) == "local"


def test_local_relief_discount_invalidates_quotes_and_cannot_mint_gold():
    a = Atlas()
    t, c = a.trip, a.company
    t.town = 1
    old = c.quote(t)
    c.standing[1] = 1
    assert c.discount(1) == 0
    c.reputation["guild"] = 1
    assert c.discount(0) == c.discount(2) == 0
    assert c.price("Linen", 1) == (8, 7)
    before = a.snapshot().encode()
    c.trade(t, "Linen", 1, buy=True, quote=old)
    assert a.snapshot().encode() == before
    assert "complete" in c.trade(t, "Linen", 8, buy=True)
    assert "complete" in c.trade(t, "Linen", 8, buy=False)
    assert t.gold == 112
    assert decode(a.snapshot().encode()).company.discount(1) == 1
    c.report_theft(t, "merchant")
    assert c.discount(1) == 0


def test_same_orders_at_normal_and_fast_speed():
    def travel(speed):
        a = Atlas()
        assert a.trip.depart(3)
        a.speed = speed
        contacts = []
        for _ in range(80):
            a.update(0.25)
            if a.patrols.contact:
                contacts.append((a.patrols.contact.name, a.trip.hour))
                press(a, pg.K_e)
                a.speed = speed
            if not a.trip.stops:
                break
        assert contacts == [("Bridge Wolves", 17)] and a.trip.town == 3
        return a.snapshot().encode()

    assert travel(1) == travel(4)


def test_watch_forecast_matches_pause_without_committing_care():
    a = Atlas()
    c, t = a.company, a.trip
    c.hire(t, "ines")
    c.recovering.append("ines")
    c.cargo.update(Herbs=1, Linen=2, Bandages=0)
    for i, role in enumerate(("Cook", "Medic", "Craft"), 1):
        c.plan_watch(0, role, f"founder-{i}")
    c.plan_watch(1, "Medic", "founder-2")
    initial = a.snapshot().encode()
    assert c.watch_stock(t, 0) == (1, 2, 0)
    assert c.watch_stock(t, 1) == (0, 1, 1)
    assert a.snapshot().encode() == initial
    c.start_watch(t)
    saved = decode(a.snapshot().encode())
    assert saved.company.watch_stock(saved.trip, 1) == (0, 1, 1)
    assert saved.company.recovering == ["ines"] and not saved.company.care
    saved.company.end_watch(saved.trip, leave=False)
    assert saved.company.cargo["Bandages"] == 0
    assert saved.company.pending_favor("ines") == "ines:founder-2"


@pytest.mark.parametrize("guard", [True, False])
def test_field_camp_interruption_or_guard_with_repeat_loads(guard):
    from carrion.campaign.encounter import deploy

    a = Atlas()
    c, t = a.company, a.trip
    c.hire(t, "ines")
    c.recovering.extend(["ines", "founder-3"])
    c.cargo.update(Bandages=1, Linen=1)
    c.plan_watch(0, "Medic", "founder-1")
    c.plan_watch(1, "Craft", "founder-1")
    if guard:
        c.plan_watch(1, "Watch", "founder-2")
    t.hour = 24
    a.march = March(GANGS[0].location(29), [])
    before = a.snapshot().encode()
    press(a, pg.K_t, pg.K_ESCAPE)
    assert a.visit is None and before == a.snapshot().encode()
    press(a, pg.K_t, pg.K_RETURN)
    assert not a.fight and a.visit is None
    for _ in range(3):
        a.restore(decode(a.snapshot().encode()), False)
        a.update(0)
        c, t = a.company, a.trip
        assert c.recovering == ["founder-3"] and len(c.care) == 1
        assert t.food == (34 if guard else 35)
        assert c.cargo["Linen"] == int(not guard)
        assert c.cargo["Bandages"] == int(guard)
        assert (t.hour, t.gold) == ((30, 86) if guard else (29, 90))
    if guard:
        assert a.patrols.contact is None
        return
    assert a.patrols.contact == GANGS[0]
    press(a, pg.K_f)
    assert a.fight
    state = a.snapshot()
    encounter, battle = deploy(state)
    for unit, side in zip(battle.units, battle.side, strict=True):
        if side == 1:
            unit.hp = 0
    report = battle.results()
    encounter.apply(state, report)
    for _ in range(3):
        state = decode(state.encode())
        assert not encounter.apply(state, report)
        assert state.trip.gold == 120 and state.company.battles == 1
        assert state.company.recovering == ["founder-3"]


def test_first_watch_raid_costs_no_materials_and_town_is_safe():
    a = Atlas()
    t, c = a.trip, a.company
    t.hour = 24
    c.cargo["Linen"] = 1
    c.plan_watch(0, "Craft", "founder-1")
    a.march = March(GANGS[0].location(25), [])
    press(a, pg.K_t, pg.K_RETURN)
    assert a.patrols.contact == GANGS[0] and not a.fight
    assert t.hour == 25 and t.food == 36 and c.cargo["Linen"] == 1
    assert not c.cargo["Bandages"]
    press(a, pg.K_e)
    assert not a.patrols.contact and t.hour == 28
    b = Atlas()
    b.trip.hour = 24
    b.company.rest(b.trip)
    assert b.trip.hour == 30 and b.trip.food == 34 and not b.patrols.contact


def test_continue_after_field_evasion_preserves_payroll_and_halt(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Atlas(persist=True)
    a.company.hire(a.trip, "ines")
    a.trip.hour = 24
    a.march = March(GANGS[0].location(29), [], ticks=11)
    press(a, pg.K_t, pg.K_RETURN)
    b = Atlas(persist=True)
    assert b.resume_latest() and b.patrols.contact == GANGS[0]
    press(b, pg.K_e)
    b.update(0)
    assert (b.trip.hour, b.trip.gold, b.trip.food) == (32, 86, 35)
    for _ in range(2):
        resumed = Atlas(persist=True)
        assert resumed.resume_latest()
        resumed.update(0)
        assert not resumed.patrols.contact
        assert resumed.snapshot().encode() == b.snapshot().encode()
        assert resumed.march.ticks == 11 and not resumed.march.path


@pytest.mark.parametrize("late", [False, True])
def test_overnight_journal_cutoff_and_repeated_turn_in(late):
    a = Atlas()
    t, c = a.trip, a.company
    t.hour = 21
    c.settle(t)
    press(a, pg.K_t, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN, pg.K_RETURN)
    assert c.deadline == 29 and "day 2 at 05:00" in c.journal(t)
    press(a, pg.K_ESCAPE, pg.K_ESCAPE)
    assert t.depart(1)
    while t.stops:
        t.tick()
    t.hour = 29 + int(late)
    c.settle(t)
    a.restore(decode(a.snapshot().encode()), False)
    t, c = a.trip, a.company
    before = t.gold
    assert c.journal(t).startswith("Expired" if late else "Final hour")
    press(a, pg.K_t, pg.K_DOWN, pg.K_RETURN)
    assert a.visit.page == "job"
    assert bool(a.visit.options()) == (not late)
    press(a, pg.K_RETURN, pg.K_RETURN)
    assert c.load == int(late)
    assert t.gold == before + (0 if late else 24)
    for _ in range(2):
        state = decode(a.snapshot().encode())
        state.company.parcel(state.trip)
        assert state == a.snapshot()


@pytest.mark.parametrize("guard", [False, True])
def test_field_camp_cost_preview_matches_actual_stop(monkeypatch, guard):
    from carrion.ui import town

    pg.font.init()
    a = Atlas()
    t, c = a.trip, a.company
    c.hire(t, "ines")
    t.hour = 24
    c.cargo["Herbs"] = 1
    c.plan_watch(0, "Cook", "founder-1")
    if guard:
        c.plan_watch(1, "Watch", "founder-2")
    a.march = March(GANGS[0].location(29), [])
    press(a, pg.K_t)
    before = a.snapshot().encode()
    labels = []
    monkeypatch.setattr(town, "text", lambda surface, value, *args: labels.append(value))
    a.visit.draw(pg.Surface((1280, 720)), pg.Surface((754, 648)))
    assert before == a.snapshot().encode()
    assert ("Wake at 06:00" if guard else "Raid at 05:00") in labels
    gold, food = t.gold, t.food
    press(a, pg.K_RETURN)
    assert f"Rest {t.hour - 24} hours   /   Wages due  {gold - t.gold}" in labels
    assert f"Used by {t.hour % 24:02}:00 / Rations {food - t.food} / Herbs 1" in labels
    assert not c.cargo["Herbs"]


@pytest.mark.parametrize("seed", [3, 17, 41])
def test_monthly_active_market_conservation(seed):
    from random import Random

    def simulate(reload):
        rng = Random(seed)
        state = Atlas().snapshot()
        purchases = 0
        losses = 0
        for day in range(30):
            c, t = state.company, state.trip
            t.hour = 30 + day * 24
            c.settle(t)
            if day in (2, 13):
                c.disrupt_imports(t.hour, (0, 1))
            for lane in c.supply.values():
                if lane.cargo and day in (0, 7, 19):
                    ticket = lane.arrival
                    losses += lane.intercept(t.hour, ticket)
                    assert not lane.intercept(t.hour, ticket)
            for item in ("Linen", "Tools"):
                if c.cargo[item]:
                    c.trade(t, item, c.cargo[item], buy=False)
            product = "Tools" if t.town else "Linen"
            c.trade(t, product, rng.randint(1, 4), buy=True)
            if t.food < 6:
                gold = t.gold
                assert t.provision()
                purchases += gold - t.gold
                c.settle(t)
            assert t.depart(1 - t.town)
            while t.stops:
                t.tick()
                c.settle(t)
            assert t.gold + sum(c.cash) + purchases == 365
            assert min(t.gold, t.food, *c.cash) >= 0
            for item, lane in c.supply.items():
                lane.validate(t.hour)
                assert min(stall[item] for stall in c.stalls) >= 0
                assert 16 + lane.produced == (
                    sum(stall[item] for stall in c.stalls[:2])
                    + c.cargo[item] + lane.consumed + lane.cargo + lane.lost
                )
                assert lane.sold_to_company - lane.bought_from_company == c.cargo[item]
            if reload:
                state = decode(state.encode())
        assert losses and purchases and state.company.trade_revision > 20
        # Let both import routes replenish without further purchases.
        state.trip.hour += 8 * 24
        state.company.settle(state.trip)
        assert not state.company.shortage("Linen", 1)
        assert not state.company.shortage("Tools", 0)
        return state

    assert simulate(False) == simulate(True)


@pytest.mark.parametrize("permit", [True, False])
def test_warrant_under_occupation_and_restored_council(tmp_path, permit):
    from carrion.campaign.company import OCCUPATION_HOURS, SIEGE_HOURS

    a = Atlas()
    t, c = a.trip, a.company
    c.report_theft(t, "Dunmere merchant")
    t.town = 1
    c.standing[1] = 2
    c.reputation["guild"] = 2
    assert c.discount(1)
    press(a, pg.K_t, pg.K_UP, pg.K_RETURN, pg.K_DOWN, pg.K_RETURN)
    assert c.heat[:2] == [1, 1] and not c.discount(1)
    assert c.standing[:2] == [-1, 1] and c.reputation["guild"] == 1
    press(a, pg.K_ESCAPE)
    if permit:
        press(a, pg.K_t, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN, pg.K_UP, pg.K_RETURN, pg.K_ESCAPE)
        assert t.gold == 117
    else:
        assert c.pursue(t)
    before = t.gold
    capture = c.rival_start + SIEGE_HOURS
    path = tmp_path / "jurisdiction.db"
    for hour, ruler in [(capture, "rival"), (capture + OCCUPATION_HOURS, "local")]:
        a.trip.hour = hour
        a.company.settle(a.trip)
        save(path, a.snapshot())
        a.restore(load(path)[0], False)
        t, c = a.trip, a.company
        assert c.ruler(1) == ruler and c.restitution(t) == 10
        assert c.passage == {"greyford": "permit" if permit else "pursued"}
        assert not c.pursue(t) and not c.buy_pass(t)
        assert (t.gold, t.hour) == (before, hour)
        assert not c.discount(1) and c.standing[:2] == [-1, 1]
    press(a, pg.K_t, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN, pg.K_DOWN, pg.K_RETURN)
    state = decode(a.snapshot().encode())
    assert not state.company.pay_restitution(state.trip, 10)
    assert state.trip.gold == before - 10 and state.company.heat[:2] == [1, 0]
    assert state.company.discount(1) and not state.company.passage
    assert state.company.standing[:2] == [-1, 1] and state.company.reputation["guild"] == 1


def test_multiple_medic_favors_follow_reserve_id():
    a = Atlas()
    c, t = a.company, a.trip
    c.hire(t, "ines")
    c.cargo["Bandages"] = 5
    for helper in ("founder-1", "founder-2", "founder-1"):
        c.recovering.append("ines")
        c.plan_watch(0, "Medic", helper)
        c.rest(t)
    c.assign("ines", None)
    assert len(c.care) == 2 and c.cargo["Bandages"] == 2

    def history():
        a.restore(decode(a.snapshot().encode()), False)
        assert a.visit is None and 'ines' in a.company.reserves
        press(a, pg.K_t, pg.K_DOWN, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN)
        press(a, pg.K_UP, pg.K_RETURN, pg.K_UP, pg.K_RETURN)
        assert a.visit.page == "history" and a.visit.selected == "ines"
        assert a.visit.memories() == ["ines:founder-1", "ines:founder-2"]
        return a.company

    c = history()
    assert c.care["ines:founder-1"][0] == 19
    press(a, pg.K_DOWN, pg.K_RETURN)
    assert c.loyalty("ines") == 1 and c.cargo["Bandages"] == 1
    assert not c.repay_care("ines:founder-2")
    c = history()
    press(a, pg.K_RETURN)
    assert c.loyalty("ines") == 2 and c.cargo["Bandages"] == 0
    c = history()
    press(a, pg.K_DOWN, pg.K_RETURN)
    assert c.loyalty("ines") == 1 and c.cargo["Bandages"] == 1
    assert c.pending_favor("ines") == "ines:founder-2"
    c = history()
    press(a, pg.K_ESCAPE)
    assert a.visit.page == "kit" and c.loyalty("ines") == 1


def test_road_report_tracks_siege_and_extended_shipping_delay():
    from carrion.ui.town import regional_report

    a = Atlas()
    assert "No siege reported." in regional_report(a.company)
    for hour, expected, delivery, delivered, cargo in [
        (222, "Sell 2 more linen", "day 11, 06:00", 16, 2),
        (246, "Rivals hold Greyford", "day 13, 06:00", 16, 2),
        (294, "council restored", "day 13, 12:00", 18, 3),
        (300, "council restored", "No shipment in transit", 21, 0),
    ]:
        a.trip.hour = hour
        a.company.settle(a.trip)
        a.restore(decode(a.snapshot().encode()), False)
        before = a.snapshot().encode()
        press(a, pg.K_j, pg.K_DOWN, pg.K_RETURN)
        assert a.visit.page == "region"
        report = regional_report(a.company)
        assert expected in " ".join(report)
        assert delivery in report[-2]
        lane = a.company.supply["Linen"]
        assert (lane.delivered, lane.cargo) == (delivered, cargo)
        a.update(60)
        press(a, pg.K_ESCAPE)
        assert a.visit is None and before == a.snapshot().encode()


def test_ration_migration_browser_and_desktop(tmp_path):
    from pathlib import Path

    from carrion.campaign.browser_save import recover, validate
    from carrion.campaign.desktop_save import latest
    from tools.campaign_transfer import export_latest, import_slot

    source = Path(__file__).parent / "fixtures/blackwater-v18.json"
    old = source.read_text(encoding="utf8")
    a = Atlas()
    a.restore(decode(old), False)
    c, t = a.company, a.trip
    assert c.ration_lots == [6, 6, 3] and (t.food, t.gold) == (12, 85)
    assert c.owners == json.loads(old)["company"]["owners"]
    press(a, pg.K_t, pg.K_2, pg.K_UP, pg.K_RETURN, pg.K_UP, pg.K_RETURN)
    assert a.visit.page == "food"
    press(a, pg.K_RETURN)
    assert (t.food, t.gold, c.ration_lots[0]) == (18, 81, 5)
    assert c.load == 1 and "Rations" not in c.cargo
    path = tmp_path / "food.db"
    save(path, a.snapshot())
    portable = tmp_path / "food.json"
    export_latest(path, portable)
    body = portable.read_text(encoding="utf8")
    assert validate(body)
    result = recover([{"kind": "quick", "slot": "", "revision": 1, "body": body}], "quick")
    assert result.snapshot == a.snapshot()
    portable.write_text(result.snapshot.encode(), encoding="utf8")
    restored = tmp_path / "restored.db"
    import_slot(restored, portable, "Food")
    assert latest(restored) == (a.snapshot(), False)
    assert old == source.read_text(encoding="utf8")
    for invalid in ([1, 2], [True, 2, 3], [-1, 2, 3], [13, 2, 3]):
        data = json.loads(body)
        data["company"]["ration_lots"] = invalid
        with pytest.raises(ValueError):
            decode(json.dumps(data))


@pytest.mark.parametrize("market", [0, 1, 2])
def test_finite_ration_trade_and_no_provision_loop(market):
    a = Atlas()
    c, t = a.company, a.trip
    if market == 2:
        assert t.depart(1)
        for _ in range(3):
            t.tick()
    else:
        t.town = market
    t.food = 18
    start = t.gold + sum(c.cash)
    stale = c.quote(t)
    assert "complete" in c.ration_trade(t, buy=True, quote=stale)
    assert "complete" in c.ration_trade(t, buy=False, quote=c.quote(t))
    assert t.food == 18 and t.gold == 118 and t.gold + sum(c.cash) == start
    if market != 2:
        assert t.provision()
        for _ in range(3):
            assert "complete" in c.ration_trade(t, buy=False, quote=c.quote(t))
        assert (t.food, t.gold) == (18, 114)

    def reject(buy, reason, quote=None):
        before = a.snapshot().encode()
        assert reason in c.ration_trade(t, buy=buy, quote=quote or c.quote(t))
        assert before == a.snapshot().encode()

    reject(True, "expired", stale)
    stale = c.quote(t)
    t.food = 36
    reject(True, "expired", stale)
    reject(True, "storage")
    t.food = 0
    reject(False, "rations")
    t.food = 12
    c.ration_lots[market] = 0
    reject(True, "bundles")
    c.ration_lots[market] = 12
    reject(False, "full")
    c.ration_lots[market] = 3
    c.cash[market] = t.gold = 0
    reject(False, "Merchant")
    reject(True, "crowns")


def test_town_ration_dawns_skip_trader_and_preserve_surplus():
    a = Atlas()
    c, t = a.company, a.trip
    t.food = 0
    for _ in range(6):
        assert "complete" in c.ration_trade(t, buy=True, quote=c.quote(t))
    assert t.food == 36 and c.ration_lots[0] == 0
    c.ration_lots[1:] = [9, 1]
    before = a.snapshot().encode()
    t.hour = 29
    c.settle(t)
    assert c.ration_lots == [0, 9, 1]
    t.hour = 30
    c.settle(t)
    assert c.ration_lots == [1, 9, 1]
    for _ in range(3):
        a.restore(decode(a.snapshot().encode()), False)
        a.company.settle(a.trip)
        assert a.company.ration_lots == [1, 9, 1]
    for hour in range(31, 729):
        a.trip.hour = hour
        a.company.settle(a.trip)
    elapsed = decode(before)
    elapsed.trip.hour = 728
    elapsed.company.settle(elapsed.trip)
    assert a.snapshot() == elapsed
    assert elapsed.company.ration_lots == [6, 9, 1]
    assert elapsed.trip.food == 36 and elapsed.trip.gold == 96
    assert elapsed.company.cash == [124, 100, 45]


@pytest.mark.parametrize("outcome", ["Victory", "Evade", "Withdrawal", "Defeat", "Draw"])
def test_wagon_escort_from_old_save_to_one_receipt(tmp_path, outcome):
    from pathlib import Path

    from carrion.campaign.browser_save import recover
    from carrion.campaign.encounter import deploy

    fixture = Path(__file__).parent / "fixtures/blackwater-v19.json"
    a = Atlas()
    a.restore(decode(fixture.read_text(encoding="utf8")), False)
    press(a, pg.K_t, pg.K_5, pg.K_RETURN, pg.K_ESCAPE, pg.K_ESCAPE)
    assert a.company.escort.accepted == 8
    press(a, pg.K_j, pg.K_UP, pg.K_RETURN)
    assert a.visit.page == "wagon_log"
    press(a, pg.K_ESCAPE, pg.K_x, pg.K_RIGHT, pg.K_RETURN)
    a.update(5)
    assert a.patrols.contact == GANGS[3] and not a.fight
    path = tmp_path / "wagon.db"
    save(path, a.snapshot())
    a.restore(load(path)[0], False)
    if outcome == "Evade":
        press(a, pg.K_e)
    else:
        press(a, pg.K_f)
        assert a.fight
        state = a.snapshot()
        encounter, battle = deploy(state)
        report = None
        if outcome != "Withdrawal":
            for unit, side in zip(battle.units, battle.side, strict=True):
                if outcome == "Draw" or side == int(outcome == "Victory"):
                    unit.hp = 0
            report = battle.results()
            assert report.outcome == outcome
        encounter.apply(state, report)
        assert not encounter.apply(state, report)
    a.restore(decode(a.snapshot().encode()), False)
    assert a.company.escort.events.count("raided") == int(outcome != "Victory")
    press(a, pg.K_SPACE)
    a.update(1)
    assert a.trip.town == 2 and "arrived" in a.company.escort.events
    before = a.trip.gold
    press(a, pg.K_t, pg.K_3, pg.K_RETURN, pg.K_RETURN)
    assert a.trip.gold == before + (30 if outcome == "Victory" else 15)
    body = a.snapshot().encode()
    for _ in range(2):
        saved = recover([{"kind": "auto", "slot": "", "revision": 1, "body": body}], "auto")
        state = saved.snapshot
        assert state.company.escort.receipt == "charcoal:1:paid"
        assert state.company.escort_action(state.trip, "deliver") == "Unavailable"
        assert state.encode() == body
    broken = json.loads(body)
    broken["company"]["contracts"]["charcoal"]["events"].remove("arrived")
    with pytest.raises(ValueError):
        decode(json.dumps(broken))


@pytest.mark.parametrize("accept", [False, True])
def test_escort_cancellation_and_no_shortcut(accept):
    a = Atlas()
    a.trip.town = 1
    press(a, pg.K_t, pg.K_5)
    if accept:
        press(a, pg.K_RETURN)
        a.trip.town = 2
        assert a.company.escort_action(a.trip, "deliver") == "Unavailable"
        a.trip.town = 1
    else:
        press(a, pg.K_DOWN)
    press(a, pg.K_RETURN, pg.K_ESCAPE)
    assert not a.company.escort.branch
    if not accept:
        press(a, pg.K_DOWN)
    press(a, pg.K_RETURN, pg.K_RETURN)
    saved = decode(a.snapshot().encode())
    assert saved.company.escort.branch == ("abandoned" if accept else "refused")
    assert saved.company.escort_action(saved.trip, "accept") == "Unavailable"
    assert saved.trip.gold == 120


def test_resume_town_changes_without_rotating_for_browsing(tmp_path, monkeypatch):
    from carrion.campaign import desktop_save

    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Atlas(persist=True)
    saved = []
    original = desktop_save.autosave

    def record(path, snapshot, campaign):
        saved.append(snapshot.encode())
        original(path, snapshot, campaign)

    monkeypatch.setattr(desktop_save, "autosave", record)

    def confirm(count):
        other = Atlas(persist=True)
        assert other.resume_latest() and other.visit is None
        assert other.snapshot() == a.snapshot()
        assert len(saved) == count

    press(a, pg.K_t, pg.K_1, pg.K_RETURN, pg.K_RIGHT, pg.K_LEFT)
    assert not saved
    press(a, pg.K_RETURN, pg.K_RETURN)
    confirm(1)
    press(a, pg.K_ESCAPE, pg.K_ESCAPE, pg.K_2, pg.K_RETURN, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN)
    assert a.company.cargo["Linen"] == 1
    confirm(2)
    press(a, pg.K_ESCAPE, pg.K_ESCAPE, pg.K_4, pg.K_RETURN, pg.K_RETURN, pg.K_UP, pg.K_RETURN)
    assert a.company.owners["ines:2"] == "stash"
    confirm(3)
    press(a, pg.K_ESCAPE, pg.K_ESCAPE, pg.K_5, pg.K_RETURN)
    assert a.trip.hour == 30 and a.trip.gold == 81
    confirm(4)
    press(a, pg.K_ESCAPE, pg.K_t, pg.K_1, pg.K_ESCAPE, pg.K_ESCAPE)
    confirm(4)


def test_desktop_exit_menu_dirty_route_and_failed_storage(monkeypatch, tmp_path):
    from carrion.campaign import desktop_save
    from carrion.ui.atlas import BUTTONS, menu_button

    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    a = Atlas(persist=True)
    press(a, pg.K_F5, pg.K_y)
    original = a.snapshot().encode()
    press(a, pg.K_x, pg.K_RIGHT, pg.K_RETURN)
    a.update(2)
    assert a.trip.progress == 2
    before = a.snapshot().encode()
    press(a, pg.K_ESCAPE)
    assert a.menu_open and not a.speed
    press(a, pg.K_b, pg.K_3)
    a.update(60)
    assert before == a.snapshot().encode()
    press(a, pg.K_ESCAPE)
    assert not a.menu_open
    click = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
    assert not a.handle(click, pg.Rect(BUTTONS[4]).center)
    assert a.menu_open
    with monkeypatch.context() as patch:
        def full(*args):
            raise OSError("Disk full")

        patch.setattr(desktop_save, "autosave", full)
        assert not a.handle(click, menu_button(2).center)
        assert a.menu_open and a.menu_error and a.snapshot().encode() == before
    assert a.handle(click, menu_button(2).center)
    assert not a.menu_open
    b = Atlas(persist=True)
    assert b.resume_latest() and b.snapshot().encode() == before and not b.speed
    press(b, pg.K_F9, pg.K_y)
    assert b.snapshot().encode() == original
    press(b, pg.K_m, pg.K_F6)
    assert b.picker and not b.menu_open
    press(b, pg.K_ESCAPE, pg.K_m)
    assert b.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_l), (0, 0))
    assert not b.menu_open
    assert b.resume_latest() and b.snapshot().encode() == before


def test_title_load_only_mouse_and_keys(tmp_path):
    from carrion.campaign.desktop_save import save_manual, slots
    from carrion.ui.save_picker import ACTIONS, CAMPAIGN, Picker
    from carrion.ui.title import Title

    title = Title()
    title.can_resume = True
    click = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
    y = title.boxes()[4].centery
    assert title.handle(click, (125, y)) == "resume"
    assert title.handle(click, (300, y)) == "browse"
    path = tmp_path / "campaign.sqlite3"
    save_manual(path, Atlas().snapshot(), CAMPAIGN, "Before crossing")
    picker = Picker(path, load_only=True)
    head = picker.rows[0].head
    for i, key in enumerate((pg.K_n, pg.K_s)):
        picker.handle(pg.event.Event(pg.KEYDOWN, key=key), (0, 0), None)
        picker.handle(click, ACTIONS[i].center, None)
        assert not picker.mode
    assert picker.handle(click, ACTIONS[2].center, None) is None
    assert picker.handle(click, ACTIONS[2].center, None).head == head
    assert [row.head for row in slots(path, CAMPAIGN)] == [head]


def test_picker_quick_recovery_collision_and_stale_confirmation(tmp_path):
    from carrion.campaign.desktop_save import save_manual, slots
    from carrion.ui.save_picker import CAMPAIGN, Picker

    path = tmp_path / "campaign.sqlite3"
    a = Atlas()
    save(path, a.snapshot())
    assert slots(path, CAMPAIGN)[0].quick
    a.trip.gold += 5
    save(path, a.snapshot())
    save_manual(path, a.snapshot(), CAMPAIGN, "Quicksave")
    picker = Picker(path)

    def key(k):
        return picker.handle(pg.event.Event(pg.KEYDOWN, key=k), (0, 0), a.snapshot())

    key(pg.K_RIGHT)
    assert picker.rows[picker.index].quick
    key(pg.K_s)
    assert not picker.mode
    key(pg.K_RETURN)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("UPDATE quicksave SET body='broken' WHERE revision=2")
    assert key(pg.K_y) is None and not picker.closed
    key(pg.K_RIGHT)
    key(pg.K_RETURN)
    restored = key(pg.K_y)
    assert restored.quick and restored.recovered
    assert restored.state.trip.gold == a.trip.gold - 5
    assert slots(path, CAMPAIGN)[0].manual


def test_last_seen_markers_migration_visibility_and_storage(tmp_path, monkeypatch):
    from pathlib import Path
    from unittest.mock import Mock

    from carrion.campaign.browser_save import recover, validate
    from carrion.campaign.overland import TICKS
    from carrion.ui import atlas

    fixture = Path(__file__).parent / "fixtures/blackwater-v20.json"
    old = fixture.read_text(encoding="utf8")
    assert json.loads(old)["schema"] == 20
    a = Atlas()
    a.restore(decode(old), False)
    assert not a.patrols.sightings
    press(a, pg.K_x, pg.K_RIGHT, pg.K_RETURN)
    a.update(6)
    rats = GANGS[2]
    assert a.patrols.sightings[rats] == 8 * TICKS
    assert rats not in a.patrols.visible(XY[a.trip.town], a.trip.hour)
    body = a.snapshot().encode()
    db = tmp_path / "seen.db"
    save(db, a.snapshot())
    assert load(db)[0].encode() == body
    record = {"kind": "quick", "slot": "", "revision": 1, "body": body}
    a.restore(recover([record], "quick").snapshot, False)
    for bad in ({"rats": 14 * TICKS + 1}, {"rats": False}, {"unknown": 1}, []):
        raw = json.loads(body)
        raw["patrols"]["sightings"] = bad
        assert not validate(json.dumps(raw))
    pg.font.init()
    label = Mock(wraps=atlas.label)
    monkeypatch.setattr(atlas, "label", label)
    screen = pg.Surface((1280, 720))

    def notes():
        label.reset_mock()
        a.draw(screen)
        return [c.args[1] for c in label.call_args_list if "ago" in str(c.args[1])]

    assert "Mill Rats / 6h ago" in notes()
    assert a.snapshot().encode() == body and not a.patrols.contact
    a.zoom = 1.25
    assert not notes()
    a.zoom = 1.0
    a.trip.hour = 32
    assert not any("Mill Rats" in note for note in notes())
    patrols = Patrols()
    patrols.observe((745, 310), 7 * TICKS)
    patrols.observe((695, 378), 7 * TICKS + 1)
    assert patrols.sightings[GANGS[0]] == 7 * TICKS
    patrols.contact = GANGS[0]
    patrols.resolve(a.trip, "Victory")
    assert GANGS[0] not in patrols.sightings


def test_overview_memory_parity_and_concealment(tmp_path):
    from pathlib import Path

    from carrion.campaign.bandits import MAP_CELLS
    from carrion.campaign.browser_save import recover, validate

    old = (Path(__file__).parent / "fixtures/blackwater-v21.json").read_text(encoding="utf8")
    assert json.loads(old)["schema"] == 21

    def journey(speed):
        a = Atlas()
        a.restore(decode(old), False)
        assert not a.patrols.explored and GANGS[2] in a.patrols.sightings
        press(a, pg.K_x, pg.K_RIGHT, pg.K_RETURN)
        a.speed = speed
        for _ in range(24 // speed):
            a.update(0.25)
        assert len(a.patrols.explored) > 1
        return a.snapshot().encode()

    body = journey(1)
    assert body == journey(4)
    state = decode(body)
    path = tmp_path / "region.db"
    save(path, state)
    assert load(path)[0].encode() == body
    record = {"kind": "quick", "slot": "", "revision": 1, "body": body}
    assert recover([record], "quick").snapshot.encode() == body
    for invalid in ([True], [-1], [MAP_CELLS], [1, 1], {}):
        data = json.loads(body)
        data["patrols"]["explored"] = invalid
        assert not validate(json.dumps(data))
    state.patrols.explored = set(range(MAP_CELLS))
    assert GANGS[0] not in state.patrols.visible((695, 378), 7)
    state.patrols.scout((695, 378), 7)
    assert state.patrols.contact is None


@pytest.mark.parametrize("clear", [True, False])
def test_empty_ferry_service_and_payroll(tmp_path, clear):
    from pathlib import Path

    from carrion.campaign.browser_save import recover
    from carrion.campaign.contracts import FERRY, FERRY_FARE, FERRY_HOURS, RANSOM

    a = Atlas()
    fixture = Path(__file__).parent / "fixtures/blackwater-v23.json"
    old = fixture.read_text(encoding="utf8")
    assert json.loads(old)["schema"] == 23
    a.restore(decode(old), False)
    a.company.hire(a.trip, "ines")
    a.trip.town = 3
    assert not a.company.cross_river(a.trip)
    press(a, pg.K_t, pg.K_4, pg.K_RETURN, pg.K_ESCAPE, pg.K_ESCAPE)
    assert a.company.ferry.accepted == 8
    a.restore(decode(a.snapshot().encode()), False)
    a.trip.town = 4
    if clear:
        a.patrols.defeated.add(GANGS[4])
        a.company.bounty.close("unavailable", "sashes:cleared")
    press(a, pg.K_t, pg.K_3, pg.K_RETURN)
    if not clear:
        press(a, pg.K_ESCAPE)
        assert a.trip.gold == 90 and not a.company.ferry.rescue
        press(a, pg.K_RETURN, pg.K_RETURN)
    press(a, pg.K_RETURN)
    assert a.company.ferry.rescue == ("extracted" if clear else "ransomed")
    expected = 90 if clear else 90 - RANSOM
    assert a.trip.gold == expected
    body = a.snapshot().encode()
    record = {"kind": "quick", "slot": "", "revision": 1, "body": body}
    a.restore(recover([record], "quick").snapshot, False)
    a.trip.town = 3
    press(a, pg.K_t, pg.K_4, pg.K_RETURN)
    assert a.trip.gold == expected + FERRY.reward
    assert a.company.ferry.receipt and not a.company.ferry_block(a.trip)
    for town in (1, 3):
        a.company.heat[town] = 1
        blocked = a.snapshot().encode()
        assert not a.company.cross_river(a.trip)
        assert a.snapshot().encode() == blocked
        a.company.heat[town] = 0
    for field, minimum in (("gold", FERRY_FARE), ("food", FERRY_HOURS)):
        original = getattr(a.trip, field)
        setattr(a.trip, field, minimum - 1)
        blocked = a.snapshot().encode()
        assert not a.company.cross_river(a.trip)
        assert a.snapshot().encode() == blocked
        setattr(a.trip, field, original)
    a.trip.hour = 25
    a.restore(decode(a.snapshot().encode()), False)
    before = a.snapshot().encode()
    press(a, pg.K_t, pg.K_4, pg.K_RETURN, pg.K_ESCAPE)
    assert a.snapshot().encode() == before
    press(a, pg.K_RETURN, pg.K_RETURN)
    assert a.visit is None and not a.speed
    assert (a.trip.town, a.trip.hour, a.trip.food) == (1, 25 + FERRY_HOURS, 36 - FERRY_HOURS)
    assert a.trip.gold == expected + FERRY.reward - FERRY_FARE - 4
    saved = a.snapshot().encode()
    path = tmp_path / "ferry.db"
    save(path, a.snapshot())
    for _ in range(2):
        state = load(path)[0]
        assert not state.company.cross_river(state.trip)
        assert state.company.rescue_action(state.trip, "return", cleared=clear) == "Unavailable"
        state.company.settle(state.trip)
        assert state.encode() == saved
    corrupt = json.loads(saved)
    corrupt["company"]["contracts"][FERRY.key]["events"].insert(1, "ransomed")
    with pytest.raises(ValueError):
        decode(json.dumps(corrupt))


def test_empty_ferry_closed_branches_and_insufficient_ransom():
    for accept in (False, True):
        a = Atlas()
        a.trip.town = 3
        press(a, pg.K_t, pg.K_4)
        if accept:
            press(a, pg.K_RETURN)
        else:
            press(a, pg.K_DOWN)
        press(a, pg.K_RETURN, pg.K_RETURN)
        restored = decode(a.snapshot().encode())
        assert restored.company.ferry.branch == ("abandoned" if accept else "refused")
        assert not restored.company.cross_river(restored.trip)
        assert restored.trip.gold == 120
    a = Atlas()
    a.trip.town = 3
    a.company.rescue_action(a.trip, "accept", cleared=False)
    a.trip.town, a.trip.gold = 4, 0
    before = a.snapshot().encode()
    for action in ("ransom", "extract", "return"):
        a.company.rescue_action(a.trip, action, cleared=False)
        assert a.snapshot().encode() == before


@pytest.mark.parametrize("bribe", [False, True])
@pytest.mark.parametrize("receipt", [False, True])
def test_false_weights_ledgers_and_outcome(tmp_path, receipt, bribe):
    from pathlib import Path

    from carrion.campaign.contracts import WEIGHTS

    a = Atlas()
    if receipt:
        fixture = Path(__file__).with_name("fixtures") / "blackwater-v24.json"
        a.restore(decode(fixture.read_text(encoding="utf8")), False)
    else:
        a.company.parcel(a.trip)
        a.trip.hour = 17
        a.company.parcel(a.trip)
        assert a.company.parcel_end == "returned"
        a.trip.town = 1
        a.trip.hour = 31
        assert not a.company.investigate(a.trip, "start")
        a.trip.hour += 1
        a.company.settle(a.trip)
    before = a.trip.gold
    press(a, pg.K_t, pg.K_2, pg.K_RETURN, pg.K_RETURN)
    assert a.company.investigation.events[1:] == ["receipt" if receipt else "rumour", "supplier"]
    assert not a.company.investigate(a.trip, "bribe")
    a.restore(decode(a.snapshot().encode()), False)
    press(a, pg.K_t, pg.K_2, pg.K_RETURN)
    assert a.company.investigation.events[-1] == "buyer"
    press(a, pg.K_RETURN, pg.K_ESCAPE)
    assert not a.company.investigation.branch
    if bribe:
        press(a, pg.K_DOWN)
    press(a, pg.K_RETURN, pg.K_RETURN, pg.K_RETURN)
    assert a.company.investigation.events[-2] == ("bribe" if bribe else "expose")
    assert a.company.contact_job.template == ("silk" if bribe else "ford")
    assert a.trip.gold == before + (WEIGHTS.reward if bribe else 0)
    assert a.company.standing[1] == -int(bribe)
    path = tmp_path / "case.db"
    save(path, a.snapshot())
    for _ in range(2):
        state = load(path)[0]
        for action in ("start", "supplier", "buyer", "expose", "bribe"):
            assert not state.company.investigate(state.trip, action)
        assert state.encode() == a.snapshot().encode()
    bad = json.loads(a.snapshot().encode())
    bad["company"]["contracts"][WEIGHTS.key]["events"].remove("supplier")
    with pytest.raises(ValueError):
        decode(json.dumps(bad))


@pytest.mark.parametrize("choice", ["guild", "truce", "confess", "smuggle"])
def test_greyford_followups_from_same_save(tmp_path, choice):
    from pathlib import Path

    from carrion.campaign.contracts import FORD, SILK, TRUCE_COST, TRUCE_HOURS

    a = Atlas()
    original = Path(__file__).with_name("fixtures") / "blackwater-v25.json"
    a.restore(decode(original.read_text(encoding="utf8")), False)
    ford = choice in ("guild", "truce")
    assert a.company.contact_job is None
    press(a, pg.K_t, pg.K_2)
    if not ford:
        press(a, pg.K_DOWN)
    press(a, pg.K_RETURN, pg.K_RETURN)
    before = a.trip.gold
    a.restore(decode(a.snapshot().encode()), False)
    press(a, pg.K_t, pg.K_2, pg.K_RETURN, pg.K_RETURN)
    expected, other = (FORD, SILK) if ford else (SILK, FORD)
    assert a.company.contact_job.template == expected.key
    assert a.company.contact_job.accepted == a.trip.hour
    assert a.company.contracts[other.key].accepted is None
    assert not a.company.contact_action(a.trip, "accept")
    assert not a.company.contact_action(a.trip, "smuggle" if ford else "guild")
    assert a.company.load == int(not ford)
    a.restore(decode(a.snapshot().encode()), False)
    if ford:
        press(a, pg.K_t, pg.K_2, pg.K_RETURN)
    else:
        press(a, pg.K_x, pg.K_RIGHT, pg.K_RIGHT, pg.K_RETURN)
        a.update(6)
        assert a.patrols.contact == GANGS[0]
        press(a, pg.K_e, pg.K_SPACE)
        a.update(6)
        assert a.trip.town == 3 and a.trip.gold == before - 12
        before = a.trip.gold
        a.company.heat[3] = 1
        press(a, pg.K_t, pg.K_6)
    if choice in ("smuggle", "truce"):
        press(a, pg.K_DOWN)
    press(a, pg.K_RETURN, pg.K_RETURN, pg.K_RETURN)
    assert a.company.contact_job.branch == choice
    assert a.trip.gold == before + {"truce": -TRUCE_COST, "smuggle": SILK.reward}.get(choice, 0)
    assert a.company.load == 0
    assert a.company.heat[3] == (0 if ford else 1 + int(choice == "smuggle"))
    assert a.company.reputation.get("guild", 0) == int(choice == "guild")
    path = tmp_path / "lead.db"
    save(path, a.snapshot())
    for _ in range(2):
        state = load(path)[0]
        for action in ("accept", "guild", "truce", "confess", "smuggle"):
            assert not state.company.contact_action(state.trip, action)
        assert state.encode() == a.snapshot().encode()
    bad = json.loads(a.snapshot().encode())
    bad["company"]["contracts"][other.key]["accepted"] = 8
    with pytest.raises(ValueError):
        decode(json.dumps(bad))
    if ford:
        a.restore(state, False)
        assert a.trip.depart(3)
        gold = a.trip.gold
        a.speed = 1
        a.update(1)
        assert a.trip.gold == gold - (6 if choice == "guild" else 0)
        a.restore(decode(a.snapshot().encode()), False)
        assert not a.company.bridge_rebate(a.trip)
        if choice == "truce":
            later = Journey(town=1, hour=8 + TRUCE_HOURS)
            assert later.depart(3)
            assert not a.company.bridge_rebate(later)


def test_followup_capacity_and_truce_rejection():
    from carrion.campaign.company import CAPACITY
    from carrion.campaign.contracts import TRUCE_COST

    for outcome in ("bribe", "expose"):
        a = Atlas()
        c, t = a.company, a.trip
        c.parcel(t)
        t.town = 1
        c.parcel(t)
        for action in ("start", "supplier", "buyer", outcome):
            assert c.investigate(t, action)
        if outcome == "bribe":
            c.cargo["Linen"] = CAPACITY
            before = a.snapshot().encode()
            assert not c.contact_action(t, "accept")
            assert a.snapshot().encode() == before
            c.cargo["Linen"] -= 1
            assert c.contact_action(t, "accept") and c.load == CAPACITY
        else:
            assert c.contact_action(t, "accept")
            t.gold = TRUCE_COST - 1
            before = a.snapshot().encode()
            assert not c.contact_action(t, "truce")
            assert a.snapshot().encode() == before


@pytest.mark.parametrize("silk", [True, False])
def test_leave_greyford_job_without_replaying_case(silk):
    from pathlib import Path

    from carrion.ui.town import contact_report

    a = Atlas()
    fixture = Path(__file__).with_name("fixtures") / f"blackwater-v{26 if silk else 25}.json"
    a.restore(decode(fixture.read_text(encoding="utf8")), False)
    c, t = a.company, a.trip
    if not silk:
        assert c.investigate(t, "expose")
        assert c.contact_action(t, "accept")
    assert c.load == int(silk)
    assert "No deadline" in contact_report(c, t.hour)[1]
    assert not c.contact_action(Journey(town=3), "abandon")
    before = a.snapshot().encode()
    press(a, pg.K_t, pg.K_2, pg.K_RETURN)
    if not silk:
        press(a, pg.K_UP)
    press(a, pg.K_RETURN, pg.K_ESCAPE)
    assert a.snapshot().encode() == before
    press(a, pg.K_RETURN, pg.K_RETURN, pg.K_RETURN)
    assert c.contact_job.branch == "abandoned"
    assert c.load == 0 and t.gold == (160 if silk else 144)
    assert c.standing[1] == -int(silk)
    saved = a.snapshot().encode()
    for _ in range(2):
        state = decode(saved)
        assert "Abandoned" in contact_report(state.company, t.hour)[-1]
        assert not state.company.contact_action(state.trip, "accept")
        assert not state.company.contact_action(state.trip, "abandon")
        assert state.encode() == saved
    downgraded = json.loads(saved)
    downgraded["schema"] = 26
    with pytest.raises(ValueError):
        decode(json.dumps(downgraded))


@pytest.mark.parametrize("share", [False, True])
@pytest.mark.parametrize("speed", [1, 4])
def test_pine_survey_cross_country_and_return(tmp_path, monkeypatch, share, speed):
    from pathlib import Path

    from carrion.campaign.contracts import PINES, TOWER
    from carrion.campaign.desktop_save import latest
    from carrion.ui.controls import settings_path

    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setenv("APPDATA", str(tmp_path))
    path = settings_path().with_name("blackwater.sqlite3")
    assert path.is_relative_to(tmp_path)
    a = Atlas(persist=True)
    fixture = Path(__file__).with_name("fixtures") / "blackwater-v27.json"
    a.restore(decode(fixture.read_text(encoding="utf8")), False)
    press(a, pg.K_t, pg.K_3, pg.K_RETURN, pg.K_ESCAPE, pg.K_ESCAPE)
    assert not a.company.survey_action(a.trip, "sell")
    a.steer(tuple(a.screen_point(TOWER)))
    a.speed = speed
    a.update(8 / speed)
    assert a.patrols.contact == GANGS[5]
    press(a, pg.K_e, pg.K_SPACE)
    a.speed = speed
    a.update(8 / speed)
    assert a.march.pos == TOWER
    assert a.company.survey.events.count("surveyed") == 1
    expected = a.snapshot().encode()
    state, recovered = latest(path)
    assert state.march.path and not recovered
    a.restore(state, False)
    a.speed = speed
    a.update(8 / speed)
    assert a.snapshot().encode() == expected
    a.steer(tuple(a.screen_point(XY[5])))
    a.update(8)
    assert not a.march and (a.trip.town, a.trip.hour, a.trip.food) == (5, 19, 28)
    press(a, pg.K_t, pg.K_3)
    if share:
        press(a, pg.K_DOWN)
    press(a, pg.K_RETURN, pg.K_ESCAPE, pg.K_RETURN, pg.K_RETURN, pg.K_RETURN)
    assert a.trip.gold == 120 + (0 if share else PINES.reward)
    assert a.company.standing[5] == int(share)
    for _ in range(2):
        state = latest(path)[0]
        assert not state.company.survey_action(state.trip, "sell")
        assert not state.company.survey_action(state.trip, "share")
        assert state.encode() == a.snapshot().encode()
    bad = json.loads(state.encode())
    bad["company"]["contracts"][PINES.key]["events"].remove("surveyed")
    with pytest.raises(ValueError):
        decode(json.dumps(bad))


def saltwick_start():
    from pathlib import Path

    a = Atlas()
    fixture = Path(__file__).with_name("fixtures") / "blackwater-v28.json"
    a.restore(decode(fixture.read_text(encoding="utf8")), False)
    return a


@pytest.mark.parametrize("leave", [False, True])
def test_third_bell_second_watch(leave):
    a = saltwick_start()
    a.company.plan_watch(0, "Watch", "founder-1")
    before = a.snapshot().encode()
    a.company.bell_action(a.trip, "guard")
    assert a.snapshot().encode() == before
    a.company.plan_watch(1, "Watch", "founder-2")
    press(a, pg.K_t, pg.K_4, pg.K_RETURN, pg.K_RETURN)
    assert (a.trip.hour, a.trip.food, a.trip.gold) == (25, 35, 90)
    saved = a.snapshot().encode()
    corrupt = json.loads(saved)
    corrupt["company"]["camp"] = None
    with pytest.raises(ValueError):
        decode(json.dumps(corrupt))
    for _ in range(2):
        a.restore(decode(saved), False)
        press(a, pg.K_t)
        if leave:
            press(a, pg.K_DOWN)
        press(a, pg.K_RETURN)
        assert a.company.bell.branch == ("abandoned" if leave else "held")
        assert (a.trip.hour, a.trip.food, a.trip.gold) == ((25, 35, 90) if leave else (30, 34, 112))
        assert a.company.standing[4] == int(not leave)
        final = a.snapshot().encode()
        state = decode(final)
        state.company.end_watch(state.trip, leave=False)
        state.company.bell_action(state.trip, "guard")
        state.company.settle(state.trip)
        assert state.encode() == final


@pytest.mark.parametrize("start", [18, 20, 21])
def test_third_bell_escort_and_deadline(start):
    a = saltwick_start()
    a.trip.hour = start
    press(a, pg.K_t, pg.K_4, pg.K_DOWN, pg.K_RETURN, pg.K_RETURN)
    assert a.company.bell.deadline == 30 and a.trip.food == 32
    a.restore(decode(a.snapshot().encode()), False)
    a.company.bell_action(a.trip, "evacuate")
    assert a.trip.food == 32
    press(a, pg.K_x, pg.K_RIGHT, pg.K_RETURN)
    a.update(8)
    assert a.patrols.contact == GANGS[1]
    press(a, pg.K_e, pg.K_SPACE)
    a.update(8)
    assert (a.trip.town, a.trip.hour, a.trip.food) == (5, start + 10, 25)
    press(a, pg.K_t, pg.K_4, pg.K_RETURN, pg.K_RETURN)
    assert a.company.bell.branch == ("expired" if start == 21 else "escorted")
    assert a.trip.gold == {18: 116, 20: 112, 21: 86}[start]
    final = a.snapshot().encode()
    for _ in range(2):
        state = decode(final)
        state.company.bell_action(state.trip, "arrive")
        state.company.settle(state.trip)
        assert state.encode() == final


def test_third_bell_supplies_and_peaceful_rest():
    a = saltwick_start()
    a.trip.food = 10
    before = a.snapshot().encode()
    a.company.bell_action(a.trip, "evacuate")
    assert a.snapshot().encode() == before
    a.company.rest(a.trip)
    assert a.company.bell.accepted is None and a.trip.gold == 86
    assert a.trip.food == 8


def test_third_bell_expiry_is_independent_of_update_size():
    a = saltwick_start()
    a.company.bell_action(a.trip, "evacuate")
    saved = a.snapshot().encode()
    for hours in ([31, 42], [42]):
        state = decode(saved)
        for hour in hours:
            state.trip.hour = hour
            state.company.settle(state.trip)
        assert state.company.bell.progress == 31
        assert decode(state.encode()).company.bell.branch == "expired"


@pytest.mark.parametrize("evidence", [True, False])
def test_ring_recovery_both_handoffs(evidence):
    from pathlib import Path

    from carrion.campaign.contracts import RING

    a = Atlas()
    a.restore(decode(Path(__file__).with_name("fixtures").joinpath("blackwater-v29.json").read_text()), False)
    press(a, pg.K_t, pg.K_4, pg.K_RETURN)
    assert not a.company.seal_action(a.trip, "return")
    press(a, pg.K_ESCAPE, pg.K_ESCAPE, pg.K_x, pg.K_RIGHT, pg.K_RETURN)
    a.update(7)
    assert a.trip.town == 3
    press(a, pg.K_t, pg.K_5, pg.K_RETURN, pg.K_RETURN)
    assert a.company.load == 1
    a.restore(decode(a.snapshot().encode()), False)
    assert not a.company.seal_action(a.trip, "search")
    press(a, pg.K_x, pg.K_LEFT, pg.K_RETURN)
    a.update(7)
    assert a.trip.town == 2 and a.trip.food == 22
    press(a, pg.K_t, pg.K_4)
    if evidence:
        press(a, pg.K_DOWN)
    press(a, pg.K_RETURN, pg.K_ESCAPE)
    assert a.company.load == 1 and not a.company.ring.branch
    press(a, pg.K_RETURN, pg.K_RETURN, pg.K_RETURN)
    assert a.company.load == 0 and a.company.standing[2] == int(evidence)
    assert a.trip.gold == 120 + (0 if evidence else RING.reward)
    final = a.snapshot().encode()
    for _ in range(2):
        state = decode(final)
        for action in ("search", "return", "evidence", "abandoned"):
            assert not state.company.seal_action(state.trip, action)
        assert state.encode() == final
    broken = json.loads(final)
    broken["company"]["contracts"][RING.key]["events"].remove("recovered")
    with pytest.raises(ValueError):
        decode(json.dumps(broken))


def test_eastbank_seventh_service_and_full_pack():
    from pathlib import Path

    from carrion.campaign.company import CAPACITY
    from carrion.ui.town import row

    a = Atlas()
    fixture = Path(__file__).with_name("fixtures") / "blackwater-v26.json"
    a.restore(decode(fixture.read_text()), False)
    a.trip.town = 2
    assert a.company.seal_action(a.trip, "accept")
    a.trip.town = 3
    a.company.heat[3] = 1
    a.company.cargo["Linen"] = CAPACITY - 1
    press(a, pg.K_t)
    assert len(a.visit.options()) == 7
    assert row(6, 7).bottom < 580
    a.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), row(6, 7).center)
    assert a.visit.page == "ring"
    before = a.snapshot().encode()
    press(a, pg.K_RETURN)
    assert a.snapshot().encode() == before
    press(a, pg.K_ESCAPE, pg.K_7)
    assert a.visit.page == "ring"
    a.company.cargo["Linen"] -= 1
    press(a, pg.K_RETURN)
    assert decode(a.snapshot().encode()).company.load == CAPACITY


def grain_offer():
    from pathlib import Path

    a = Atlas()
    fixture = Path(__file__).with_name("fixtures") / "blackwater-v30.json"
    a.restore(decode(fixture.read_text()), False)
    press(a, pg.K_t, pg.K_7, pg.K_RETURN, pg.K_ESCAPE, pg.K_ESCAPE)
    assert a.company.grain.accepted == 243
    return a


@pytest.mark.parametrize("sell", [True, False])
def test_grain_crosses_change_of_control(sell):
    from carrion.campaign.contracts import GRAIN

    a = grain_offer()
    press(a, pg.K_x, pg.K_RIGHT, pg.K_RETURN)
    for _ in range(6):
        a.speed = 1
        a.update(1)
        a.restore(decode(a.snapshot().encode()), False)
    c, t = a.company, a.trip
    assert c.rival_phase == 2 and c.ruler(1) == "rival"
    stock, cash = c.ration_lots[1], c.cash[1] + t.gold
    press(a, pg.K_t, pg.K_7)
    if sell:
        press(a, pg.K_DOWN)
    before = a.snapshot().encode()
    press(a, pg.K_RETURN, pg.K_ESCAPE)
    assert a.snapshot().encode() == before
    press(a, pg.K_RETURN, pg.K_RETURN, pg.K_RETURN)
    assert c.grain.branch == ("occupiers" if sell else "town")
    assert t.food == 24 and c.ration_lots[1] + c.grain.escrow == stock + 1
    assert t.gold == 120 + (GRAIN.reward if sell else 0)
    assert c.cash[1] + t.gold == cash and c.relief_stock == 0
    assert c.standing[1] == (-1 if sell else 1)
    t.hour = 294
    c.settle(t)
    final = a.snapshot().encode()
    for _ in range(2):
        state = decode(final)
        for action in ("town", "occupiers"):
            state.company.grain_action(state.trip, action, state.company.quote(state.trip))
        assert state.encode() == final
    invalid = json.loads(final)
    invalid["company"]["contracts"][GRAIN.key]["escrow"] += 1
    with pytest.raises(ValueError):
        decode(json.dumps(invalid))


def test_grain_invalid_terms_or_expiry_do_not_charge():
    from carrion.campaign.company import BUNDLE_LIMIT, RELIEF_LOAD

    a = grain_offer()
    c, t = a.company, a.trip
    t.town = 1
    old = c.quote(t)
    t.hour = 246
    c.settle(t)
    before = a.snapshot().encode()
    c.grain_action(t, "town", old)
    assert a.snapshot().encode() == before
    c.ration_lots[1] = BUNDLE_LIMIT
    c.cash[1] = 0
    before = a.snapshot().encode()
    for action in ("town", "occupiers"):
        c.grain_action(t, action, c.quote(t))
        assert a.snapshot().encode() == before
    t.hour = 294
    c.settle(t)
    assert decode(a.snapshot().encode()).company.grain.branch == "expired"
    a = grain_offer()
    a.company.relief_stock = RELIEF_LOAD
    a.trip.hour = 246
    a.company.settle(a.trip)
    assert decode(a.snapshot().encode()).company.grain.progress == 246
