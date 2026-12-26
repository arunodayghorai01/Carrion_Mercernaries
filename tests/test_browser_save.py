import json
from pathlib import Path

import pytest

from carrion.campaign.browser_save import recover, validate
from carrion.campaign.snapshot import Incompatible, decode

BODY = (Path(__file__).parent / "fixtures/blackwater-v1.json").read_text(encoding="utf8")


def row(revision: int, body: str, slot: str = "road") -> dict:
    return {"kind": "manual", "slot": slot, "revision": revision, "body": body}


def test_recover_greyford_company_without_crossing_slots():
    rows = [row(4, "{"), row(3, BODY, "other"), row(2, BODY)]
    assert validate(BODY) and not validate("{")
    result = recover(rows, "manual", "road")
    assert result and (result.head_revision, result.revision) == (4, 2)
    assert result.snapshot.trip.hour == 11
    assert "ines" in result.snapshot.company.hired
    assert json.loads(result.snapshot.encode()) == json.loads(decode(BODY).encode())
    assert recover(rows, "quick") is None
    with pytest.raises(ValueError, match="No valid"):
        recover(rows[:2], "manual", "road")


def test_future_version_blocks_recovery_and_rotation():
    future = json.dumps(dict(json.loads(BODY), schema=99))
    with pytest.raises(Incompatible):
        recover([row(2, future), row(1, BODY)], "manual", "road")
    with pytest.raises(Incompatible):
        validate(future)
    with pytest.raises(ValueError, match="revision order"):
        recover([row(1, "{"), row(2, BODY)], "manual", "road")


def test_web_slot_confirmation_and_recovery(monkeypatch):
    import asyncio
    import platform
    from types import SimpleNamespace

    import pygame as pg

    from carrion.ui import atlas, web_slot

    monkeypatch.setattr(atlas, "WEB", True)
    game = atlas.Atlas()
    rows = []
    window = SimpleNamespace(eval=lambda source: None)

    def send(raw):
        data = json.loads(raw)
        result = rows
        if "body" in data:
            assert data["expected"] == 0
            assert data["body"] in data["valid"]
            rows.append(dict(row(1, data["body"], ""), kind="quick"))
            result = 1
        window.valeReply = json.dumps({"id": data["id"], "result": result})

    window.valeQuick = send
    monkeypatch.setattr(platform, "window", window, raising=False)

    def press(key):
        game.handle(pg.event.Event(pg.KEYDOWN, key=key), (0, 0))

    press(pg.K_s)
    press(pg.K_ESCAPE)
    assert not game.browser_action and not rows
    game.restore(recover([row(1, BODY)], "manual", "road").snapshot, False)
    press(pg.K_s)
    press(pg.K_y)
    assert game.browser_action == "Save"
    asyncio.run(web_slot.quickslot(game, game.browser_action))
    assert game.notice == "Campaign saved"
    rows.insert(0, dict(row(2, "{", ""), kind="quick"))
    game = atlas.Atlas()
    press(pg.K_l)
    press(pg.K_y)
    assert game.browser_action == "Load"
    asyncio.run(web_slot.quickslot(game, game.browser_action))
    assert game.notice == "Previous save recovered"
    assert game.trip.hour == 11 and game.speed == 0 and "ines" in game.company.hired


def test_portable_web_desktop_round_trip(monkeypatch, tmp_path):
    import asyncio

    import pygame as pg

    from carrion.ui import atlas, web_slot
    from tools.campaign_transfer import export_latest, import_slot

    monkeypatch.setattr(atlas, "WEB", True)
    game = atlas.Atlas()
    source = tmp_path / "road.json"
    source.write_text(BODY, encoding="utf8")
    db = tmp_path / "desktop.sqlite"
    import_slot(db, source, "road")
    exported = tmp_path / "desktop.json"
    export_latest(db, exported)
    raw = exported.read_text(encoding="utf8")
    outbound = tmp_path / "browser.json"

    async def request(transfer, body=None):
        if transfer == "import":
            return raw
        assert transfer == "export"
        outbound.write_text(body, encoding="utf8")
        return "download"

    monkeypatch.setattr(web_slot, "request", request)
    for key, action in [(pg.K_i, "Import"), (pg.K_o, "Export")]:
        for k in (key, pg.K_y):
            game.handle(pg.event.Event(pg.KEYDOWN, key=k), (0, 0))
        assert game.browser_action == action
        asyncio.run(web_slot.exchange(game, action))
    assert game.speed == 0 and game.trip.hour == 11
    assert json.loads(outbound.read_text(encoding="utf8")) == json.loads(decode(BODY).encode())
    import_slot(db, outbound, "returned")
    before = game.snapshot().encode()
    for raw in ("{", "a" * 200000, json.dumps(dict(json.loads(BODY), schema=99))):
        with pytest.raises(ValueError):
            asyncio.run(web_slot.exchange(game, "Import"))
        assert game.snapshot().encode() == before
    raw = None
    asyncio.run(web_slot.exchange(game, "Import"))
    assert game.snapshot().encode() == before


def test_repeated_browser_journey():
    from test_campaign_save import exercise_repeated_journey

    def roundtrip(state):
        return recover([row(1, state.encode())], "manual", "road").snapshot

    exercise_repeated_journey(roundtrip)


def test_browser_field_raid_and_evasion_recover_separately(monkeypatch):
    import asyncio
    import platform
    from types import SimpleNamespace

    import pygame as pg

    from carrion.campaign.bandits import GANGS
    from carrion.campaign.overland import March
    from carrion.ui import atlas, web_slot

    monkeypatch.setattr(atlas, "WEB", True)
    window = SimpleNamespace(eval=lambda source: None)
    slots = {"auto": [], "quick": []}

    def send(raw):
        data = json.loads(raw)
        kind = data["kind"]
        rows = slots[kind]
        result = rows
        if "body" in data:
            assert data["expected"] == len(rows)
            result = len(rows) + 1
            rows.insert(0, dict(row(result, data["body"], ""), kind=kind))
        window.valeReply = json.dumps({"id": data["id"], "result": result})

    window.valeQuick = send
    monkeypatch.setattr(platform, "window", window, raising=False)

    def press(game, *keys):
        for key in keys:
            game.handle(pg.event.Event(pg.KEYDOWN, key=key), (0, 0))
            asyncio.run(web_slot.flush(game))
            if game.browser_action:
                action, game.browser_action = game.browser_action, ""
                asyncio.run(web_slot.quickslot(game, action))

    game = atlas.Atlas()
    press(game, pg.K_s, pg.K_y)
    game.company.hire(game.trip, "ines")
    game.trip.hour = 24
    game.march = March(GANGS[0].location(29), [], ticks=11)
    press(game, pg.K_t, pg.K_RETURN)
    for _ in range(2):
        loaded = atlas.Atlas()
        press(loaded, pg.K_a, pg.K_y)
        assert loaded.patrols.contact == GANGS[0] and not loaded.fight
        assert loaded.snapshot() == game.snapshot()
    press(loaded, pg.K_e)
    assert len(slots["auto"]) == 2
    for _ in range(2):
        resumed = atlas.Atlas()
        press(resumed, pg.K_a, pg.K_y)
        assert resumed.snapshot() == loaded.snapshot()
        assert not resumed.patrols.contact and resumed.march.ticks == 11
        assert (resumed.trip.hour, resumed.trip.gold, resumed.trip.food) == (32, 86, 35)
    press(resumed, pg.K_l, pg.K_y)
    assert resumed.trip.gold == 120 and not resumed.company.hired

    press(resumed, pg.K_t, pg.K_3)
    assert len(slots["auto"]) == 2
    press(resumed, pg.K_RETURN, pg.K_ESCAPE, pg.K_ESCAPE)
    assert len(slots["auto"]) == 3
    resumed.trip.town = 1
    press(resumed, pg.K_t, pg.K_2, pg.K_RETURN, pg.K_RETURN)
    assert len(slots["auto"]) == 4
    for _ in range(2):
        game = atlas.Atlas()
        press(game, pg.K_a, pg.K_y)
        assert game.trip.gold == 144 and game.company.paid
        assert game.snapshot() == resumed.snapshot()
    assert len(slots["quick"]) == 1

    trade = atlas.Atlas()
    press(trade, pg.K_t, pg.K_2, pg.K_RETURN, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN)
    assert len(slots["auto"]) == 5
    game = atlas.Atlas()
    press(game, pg.K_a, pg.K_y)
    assert game.company.cargo["Linen"] == 1 and game.trip.gold == 115
    assert game.snapshot() == trade.snapshot()


@pytest.mark.parametrize("browser", [True, False])
def test_town_save_failure_reaches_visible_notice(monkeypatch, tmp_path, browser):
    import asyncio
    import platform
    from types import SimpleNamespace

    import pygame as pg

    from carrion.campaign import desktop_save
    from carrion.ui import atlas, web_slot

    def unavailable(*args, **kwargs):
        raise OSError("Storage unavailable")

    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr(atlas, "WEB", browser)
    monkeypatch.setattr(platform, "window", SimpleNamespace(eval=unavailable), raising=False)
    monkeypatch.setattr(desktop_save, "autosave", unavailable)
    game = atlas.Atlas(persist=not browser)
    for key in (pg.K_t, pg.K_1, pg.K_RETURN, pg.K_RETURN):
        game.handle(pg.event.Event(pg.KEYDOWN, key=key), (0, 0))
        if browser:
            asyncio.run(web_slot.flush(game))
    assert "Autosave failed" in game.visit.notice
    assert "Autosave failed" in game.notice
    assert game.company.hired == ["ines"] and game.trip.gold == 90
    assert not game.speed
