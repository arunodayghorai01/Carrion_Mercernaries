"""Exercise the normal desktop loop with physical window coordinates."""

import os
import subprocess
import sys
from pathlib import Path

import pygame as pg
import pytest

import main
from carrion.ui.skirmish import View
from carrion.ui.squads import START, Setup


def test_windows_launchers():
    root = Path(__file__).resolve().parents[1]
    normal = (root / "Play.cmd").read_text()
    harness = (root / "TestAutoBattle.cmd").read_text()
    assert 'python.exe" main.py' in normal
    assert "CARRION_TEST_AUTOBATTLE" not in normal
    assert harness.index("CARRION_TEST_AUTOBATTLE=1") < harness.index("Play.cmd")


@pytest.mark.parametrize("size", [(800, 450), (1280, 720)])
def test_manual_desktop_deployment(size, tmp_path):
    root = Path(__file__).resolve().parents[1]
    subprocess.run(
        [sys.executable, __file__, str(size[0]), str(size[1]), str(tmp_path)],
        env={**os.environ, "PYTHONPATH": os.pathsep.join((str(root), str(root / "src")))},
        cwd=root,
        timeout=30,
        check=True,
    )


def run_fixture(size, tmp_path, monkeypatch):
    monkeypatch.delenv("CARRION_TEST_AUTOBATTLE", raising=False)
    for name in (
        "LOCALAPPDATA",
        "APPDATA",
        "HOME",
        "USERPROFILE",
        "XDG_DATA_HOME",
        "XDG_CONFIG_HOME",
    ):
        monkeypatch.setenv(name, str(tmp_path))
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setattr(main, "randbits", lambda bits: 3)
    mode = pg.display.set_mode
    monkeypatch.setattr(pg.display, "set_mode", lambda requested, flags: mode(size, flags))
    frames = []
    draw = View.draw
    seen = []
    # Logical click centers at 1280x720, followed by the expected rendered state.
    # Columns are pause, speed, details, tray offset and action selection.
    controls = [
        ((1033, 27), (True, 1, False, 0, "")),
        ((1098, 27), (True, 2, False, 0, "")),
        ((1098, 27), (True, 4, False, 0, "")),
        ((1098, 27), (True, 1, False, 0, "")),
        ((1033, 27), (False, 1, False, 0, "")),
        ((948, 27), (False, 1, True, 0, "")),
        ((1050, 200), (False, 1, False, 0, "")),
        ((1019, 655), (False, 1, False, 1, "")),
        ((405, 655), (False, 1, False, 0, "")),
        ((480, 650), (False, 1, False, 0, "move_mode")),
        ((480, 650), (False, 1, False, 0, "")),
    ]

    def inspect(view, pos):
        draw(view, pos)
        assert (view.b.side.count(0), view.b.side.count(1)) == (6, 8)
        assert not view.auto and not view.test_controls and not view.b.commands
        seen.append((view.paused, view.speed, view.details, view.skill_offset, view.mode))

    def click(x, y, button=1):
        pos = x * size[0] // 1280, y * size[1] // 720
        for event in (pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP):
            pg.event.post(pg.event.Event(event, button=button, pos=pos))

    def advance():
        window = pg.display.get_surface()
        assert window.get_size() == size
        frames.append(pg.display.get_caption()[0])
        if len(frames) == 1:
            click(180, 300)
        elif len(frames) == 2:
            for side, extra in enumerate((4, 6)):
                for _ in range(extra):
                    click(*Setup.counter(side, 1).center)
            click(*START.center)
        elif len(frames) == 3:
            click(1080, 646)
        elif len(frames) <= 3 + len(controls):
            step = len(frames) - 4
            if not step:
                pg.event.post(pg.event.Event(pg.KEYDOWN, key=pg.K_v))
                pg.event.post(pg.event.Event(pg.KEYDOWN, key=pg.K_d))
            click(*controls[step][0], button=3 if step == len(controls) - 1 else 1)
        else:
            assert len(frames) == 4 + len(controls)
            pg.image.save(window, str(tmp_path / "battle.png"))
            pg.event.post(pg.event.Event(pg.QUIT))

    monkeypatch.setattr(View, "draw", inspect)
    monkeypatch.setattr(pg.display, "flip", advance)
    main.run()
    assert seen == [(False, 1, False, 0, "")] + [expected for _, expected in controls], seen
    assert frames == ["The Carrion Company  |  v0.1.0-dev"] * (4 + len(controls))


if __name__ == "__main__":
    with pytest.MonkeyPatch.context() as patch:
        run_fixture((int(sys.argv[1]), int(sys.argv[2])), Path(sys.argv[3]), patch)
