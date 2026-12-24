"""Exercise the staged game independently of an editable install."""

import os
import subprocess
import sys
from pathlib import Path

from tools.build_web import stage


def test_browser_flow(tmp_path: Path) -> None:
    stage(tmp_path)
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
