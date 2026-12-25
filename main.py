import asyncio
import sys
from pathlib import Path
from secrets import randbits

import pygame as pg

if sys.platform == "emscripten":
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from carrion.campaign.bandits import ambush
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
    pg.init()
    window = pg.display.set_mode((1152, 648), pg.RESIZABLE)
    pg.display.set_caption("The Carrion Company  |  v0.1.0-dev")
    hud = pg.Surface((1280, 720))
    clock = pg.time.Clock()
    atlas = None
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
                if atlas.fight and atlas.patrols.contact:
                    atlas.fight = False
                    battle = ambush(
                        atlas.patrols.contact, atlas.trip.hour, tuple(atlas.company.hired)
                    )
                    back = await skirmish.run(
                        window,
                        battle.units[0],
                        battle.seed,
                        settings=menu.settings,
                        encounter=battle,
                    )
                    outcome = battle.results().outcome if battle.over else "Withdrawal"
                    atlas.notice = atlas.patrols.resolve(atlas.trip, outcome)
                    if not back and not WEB:
                        pg.quit()
                        return
                    travelling = back
                    clock.tick()
                    area = hud.get_rect().fit(window.get_rect())
                    break
                continue
            result = menu.handle(event, pos)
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
            atlas.draw(hud)
        else:
            menu.draw(hud, t)
        window.fill("black")
        pg.transform.smoothscale(hud, area.size, window.subsurface(area))
        pg.display.flip()


if __name__ == "__main__":
    asyncio.run(play())
