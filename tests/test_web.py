"""Exercise the staged game independently of an editable install."""

import os
import subprocess
import sys
from pathlib import Path

from tools.build_web import stage


def test_browser_flow(tmp_path: Path) -> None:
    stage(tmp_path)
    assert (tmp_path / "tools/campaign_store.js").is_file()
    assert len(list((tmp_path / "assets/audio/combat").glob("*.wav"))) == 68
    assert not (tmp_path / "assets/environment/concepts").exists()
    assert (tmp_path / "assets/environment/models/oak.png").is_file()
    for asset in (
        "characters/recruits.png",
        "characters/weapons.png",
        "characters/company-busts.png",
        "environment/battlefield.png",
    ):
        assert (tmp_path / "assets" / asset).is_file()
    script = """
import sys, platform, pygame as pg
from types import SimpleNamespace
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / 'src'))
from carrion.ui import runtime
runtime.WEB = True
import main
from carrion.ui.title import PAGES, Settings
assert Path(runtime.__file__).is_relative_to(Path.cwd())
assert PAGES['home'] == ('Skirmish', 'Field Manual', 'Settings', 'Campaign   [C]')
storage = {}
platform.window = SimpleNamespace(localStorage=SimpleNamespace(
    getItem=storage.get, setItem=storage.__setitem__))
Settings(speed=4).save()
assert Settings.load().speed == 4
storage[runtime.KEY] = 'invalid'
assert Settings.load().speed == 1
del platform.window
assert Settings.load().speed == 1
try:
    Settings().save()
except OSError:
    pass
else:
    raise AssertionError('storage failure was hidden')
leave = [pg.K_ESCAPE, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN, pg.K_DOWN, pg.K_RETURN]
keys = iter([pg.K_ESCAPE, pg.K_k, pg.K_RETURN, pg.K_RETURN, *leave,
             pg.K_d, pg.K_k, pg.K_TAB, None])
def flip():
    key = next(keys)
    pg.event.post(pg.event.Event(pg.QUIT if key is None else pg.KEYDOWN, key=key))
pg.display.flip = flip
main.run()
assert next(keys, 'end') == 'end'
"""
    subprocess.run(
        [sys.executable, "-c", script],
        cwd=tmp_path,
        check=True,
        timeout=30,
        env={**os.environ, "SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"},
    )



def test_staged_field_recovery(tmp_path: Path) -> None:
    stage(tmp_path)
    script = """
import json, os, platform, sys
from types import SimpleNamespace
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "src"))
from carrion.ui import runtime
runtime.WEB = True
import main
import pygame as pg
from carrion.campaign.bandits import GANGS
from carrion.campaign.overland import March
from carrion.campaign.snapshot import decode
store = []
fail_once = True
def send(raw):
    global fail_once
    data = json.loads(raw)
    assert data["kind"] == "auto"
    result = store
    if "body" in data:
        if len(store) == 2 and fail_once:
            fail_once = False
            platform.window.valeReply = json.dumps(dict(id=data["id"], error="Quota"))
            return
        result = len(store) + 1
        store.insert(0, dict(kind="auto", slot="", revision=result, body=data["body"]))
    platform.window.valeReply = json.dumps(dict(id=data["id"], result=result))
platform.window = SimpleNamespace(eval=lambda source: None, valeQuick=send)
original = main.Atlas.__init__
def seed(a, **kw):
    original(a, **kw)
    a.trip.hour = 24
    a.march = March(GANGS[0].location(29), [])
main.Atlas.__init__ = seed
keys = iter([pg.K_c, pg.K_t, pg.K_RETURN, pg.K_e, pg.K_a, pg.K_y,
             pg.K_m, pg.K_l, pg.K_ESCAPE, pg.K_m, pg.K_s, pg.K_s, pg.K_c, None])
titles = []
title_draw = main.Title.draw
def title(menu, *args):
    titles.append(len(store))
    return title_draw(menu, *args)
main.Title.draw = title
draw = main.Atlas.draw
states = []
def inspect(a, screen):
    draw(a, screen)
    states.append((a.menu_open, bool(a.menu_error), len(store)))
main.Atlas.draw = inspect
def flip():
    key = next(keys)
    pg.event.post(pg.event.Event(pg.QUIT if key is None else pg.KEYDOWN, key=key))
pg.display.flip = flip
main.run()
assert titles == [0, 3], titles
assert (True, True, 2) in states
assert states[-1][0] is False and states[-1][2] == 3
assert len(store) == 3
assert store[0]["body"] == store[1]["body"]
assert decode(store[2]["body"]).patrols.contact == GANGS[0]
saved = decode(store[0]["body"])
assert saved.trip.hour == 32 and not saved.patrols.contact
"""
    subprocess.run(
        [sys.executable, "-c", script],
        cwd=tmp_path,
        check=True,
        timeout=30,
        env={**os.environ, "SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"},
    )
