import asyncio
import sys
from pathlib import Path
from secrets import randbits

import pygame as pg

if sys.platform == "emscripten":
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from carrion.campaign.encounter import deploy
from carrion.combat.duel import Duel, Fighter
from carrion.rendering.field import point
from carrion.rendering.terrain import pick
from carrion.ui import skirmish
from carrion.ui.atlas import Atlas
from carrion.ui.controls import Settings
from carrion.ui.runtime import WEB, frame
from carrion.ui.title import Title

__all__ = ["new_duel", "pick", "play", "point", "run"]


def new_duel(team: list[Fighter], seed: int) -> Duel:
    fighters = [
        Fighter(f.pos, f.kind, f.weapon, f.suit, f.offhand, callsign=f.callsign) for f in team
    ]
    match = Duel(fighters, seed=seed)
    match.deploy()
    return match


def run() -> None:
    asyncio.run(play())


async def play() -> None:
    if WEB:
        from carrion.ui.web_slot import flush

    pg.init()
    window = pg.display.set_mode((1152, 648), pg.RESIZABLE)
    pg.display.set_caption("The Carrion Company  |  v0.1.0-dev")
    hud = pg.Surface((1280, 720))
    clock = pg.time.Clock()
    atlas = None
    picker = None
    travelling = False
    menu = Title()
    menu.settings = Settings.load()
    menu.refresh_saves()
    t = 0.0
    while True:
        dt = await frame(clock)
        t += dt
        area = hud.get_rect().fit(window.get_rect())
        for event in pg.event.get():
            x, y = (
                pg.mouse.get_pos() if event.type == pg.MOUSEWHEEL else getattr(event, "pos", (0, 0))
            )
            pos = ((x - area.x) * 1280 // max(1, area.w), (y - area.y) * 720 // max(1, area.h))
            if travelling and atlas is not None:
                if event.type == pg.QUIT:
                    pg.quit()
                    return
                if atlas.handle(event, pos):
                    menu.refresh_saves()
                    travelling = False
                    break
                if WEB and atlas.web_dirty:
                    await flush(atlas)
                if WEB and atlas.browser_action:
                    from carrion.ui.web_slot import quickslot

                    action, atlas.browser_action = atlas.browser_action, ""
                    if action == "SaveExit":
                        if await quickslot(atlas, "Autosave"):
                            atlas.menu_open = False
                            travelling = False
                            menu.refresh_saves()
                        else:
                            atlas.menu_error = atlas.notice
                    else:
                        await quickslot(atlas, action)
                    break
                if atlas.fight and atlas.patrols.contact:
                    atlas.fight = False
                    atlas.checkpoint()
                    if WEB:
                        await flush(atlas)
                    encounter, battle = deploy(atlas.snapshot())
                    back = await skirmish.run(
                        window,
                        battle.units[0],
                        battle.seed,
                        settings=menu.settings,
                        encounter=battle,
                    )
                    if not back and not WEB:
                        pg.quit()
                        return
                    report = battle.results() if back and battle.over else None
                    atlas.notice = encounter.apply(atlas.snapshot(), report)
                    atlas.checkpoint()
                    if WEB:
                        await flush(atlas)
                    travelling = back
                    clock.tick()
                    area = hud.get_rect().fit(window.get_rect())
                    break
                continue
            if picker is not None and event.type != pg.QUIT:
                loaded = picker.handle(event, pos, None)
                if picker.closed:
                    picker = None
                    menu.refresh_saves()
                    if loaded:
                        atlas = Atlas(persist=True)
                        atlas.restore(loaded.state, loaded.recovered)
                        travelling = True
                        clock.tick()
                    break
                continue
            result = menu.handle(event, pos)
            if result == "browse" and not WEB:
                from carrion.ui.controls import settings_path
                from carrion.ui.save_picker import Picker

                picker = Picker(settings_path().with_name("blackwater.sqlite3"), load_only=True)
                break
            if result in ("resume", "confirmed") and not WEB:
                if atlas is not None and result == "resume":
                    menu.confirm_resume = True
                    menu.resume_notice = "Discard current journey? Continue again or Esc."
                    break
                candidate = Atlas(persist=True)
                if not candidate.resume_latest():
                    menu.resume_notice = candidate.notice
                    break
                menu.resume_notice = ""
                atlas = candidate
                result = "campaign"
            if result == "campaign":
                atlas = atlas or Atlas(persist=not WEB)
                travelling = True
                clock.tick()
                break
            if result == "quit":
                pg.quit()
                return
            if result == "skirmish":
                back = await skirmish.run(
                    window, Fighter((7, 7)), randbits(24), settings=menu.settings, from_title=True
                )
                if not back and not WEB:
                    pg.quit()
                    return
                clock.tick()
                area = hud.get_rect().fit(window.get_rect())
                break
        if travelling and atlas is not None:
            atlas.update(dt)
            if WEB and atlas.web_dirty:
                await flush(atlas)
            atlas.draw(hud)
        else:
            menu.draw(hud, t)
            if picker is not None:
                picker.draw(hud)
        window.fill("black")
        pg.transform.smoothscale(hud, area.size, window.subsurface(area))
        pg.display.flip()


if __name__ == "__main__":
    asyncio.run(play())
