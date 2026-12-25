import pygame as pg

from carrion.ui.title import Title


def press(title, key):
    return title.handle(pg.event.Event(pg.KEYDOWN, key=key), (0, 0))


def click(title, index):
    return title.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), title.boxes()[index].center)


def test_menu_routes_and_confirm_exit():
    pg.font.init()
    title = Title()
    assert press(title, pg.K_RETURN) == "skirmish"
    assert click(title, 0) == "skirmish"
    assert press(title, pg.K_k) == "skirmish"
    assert not press(title, pg.K_d) and title.page == "home"
    assert not press(title, pg.K_ESCAPE)
    assert title.page == "quit" and title.index == 0
    assert not press(title, pg.K_RETURN)
    assert title.page == "home"
    assert click(title, 3) == "campaign"
    assert press(title, pg.K_c) == "campaign"
    assert click(title, 4) == "resume"
    assert press(title, pg.K_r) == "resume"
    click(title, 5)
    assert click(title, 1) == "quit"


def test_manual_and_session_options():
    pg.font.init()
    title = Title()
    click(title, 1)
    for i in range(3):
        click(title, i)
        title.draw(pg.Surface((1280, 720)), 0)
        assert title.guide == i
    click(title, 3)
    assert title.page == "home"
    press(title, pg.K_DOWN)
    press(title, pg.K_RETURN)
    assert title.page == "settings"
    for i in range(3):
        click(title, i)
    press(title, pg.K_ESCAPE)
    assert title.settings.muted and title.settings.speed == 2 and not title.settings.embers
    assert Title().settings.speed == 1


def test_return_from_skirmish():
    import os
    import subprocess
    import sys
    from pathlib import Path

    script = """
import pygame as pg,main
keys=iter([pg.K_k,pg.K_RETURN,pg.K_RETURN,pg.K_ESCAPE,pg.K_RETURN,pg.K_TAB,pg.K_TAB,pg.K_d,pg.K_ESCAPE,pg.K_DOWN,pg.K_RETURN])
def flip():
 key=next(keys)
 pg.event.post(pg.event.Event(pg.KEYDOWN,key=key))
pg.display.flip=flip
main.run()
assert next(keys,None) is None
print("Navigation OK")
"""
    subprocess.run(
        [sys.executable, "-c", script],
        cwd=Path(__file__).resolve().parents[1],
        env={**os.environ, "SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"},
        timeout=30,
        check=True,
    )


def test_pause_screen():
    from carrion.ui.title import Settings
    pg.font.init()
    settings = Settings()
    title = Title(paused=settings)
    assert click(title, 0) == "continue"
    assert press(title, pg.K_ESCAPE) == "continue"
    assert not click(title, 1)
    assert title.page == "settings"
    click(title, 0)
    click(title, 1)
    assert settings.muted and settings.speed == 2
    press(title, pg.K_ESCAPE)
    assert title.page == "pause"
    click(title, 2)
    assert title.page == "quit"
    assert not press(title, pg.K_RETURN)
    assert title.page == "pause"
    click(title, 2)
    assert click(title, 1) == "quit"


def test_pause_preserves_turn_and_targeting():
    from carrion.ui.skirmish import Battle, View
    pg.font.init()
    view = View(Battle(42))
    view.mode = "move_mode"
    before = view.b.actor, list(view.b.ap), list(view.b.commands)
    assert view.handle(pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE),(0,0)) == "pause"
    assert (view.b.actor, view.b.ap, view.b.commands) == before
    assert view.mode == "move_mode"
