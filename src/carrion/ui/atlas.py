"""Blackwater Vale, an illustrated regional travel screen."""

import itertools
from math import ceil, dist, sin
from typing import TYPE_CHECKING

import pygame as pg

from carrion.campaign.bandits import MAP_COLUMNS, MAP_ROWS, Patrols
from carrion.campaign.company import Company, trader_here
from carrion.campaign.contracts import TOWER
from carrion.campaign.overland import STEP, TICKS, XY, March, road_point, sight, vertex
from carrion.campaign.snapshot import GANG_IDS, Incompatible, Snapshot
from carrion.campaign.travel import ROADS, TOWNS, Journey, route
from carrion.rendering.vale import landscape, model
from carrion.ui.controls import settings_path
from carrion.ui.runtime import WEB
from carrion.ui.town import ENTER, Visit, button, font

if TYPE_CHECKING:
    from carrion.ui.save_picker import Picker

INK = "#211f19"
GOLD = "#ecc17a"
PAPER = "#f6e7c9"
BUTTONS = (
    (977, 363, 267, 44),
    (977, 420, 267, 48),
    (977, 482, 267, 44),
    (977, 602, 267, 46),
    (37, 653, 157, 44),
    (501, 653, 128, 44),
    (643, 653, 91, 44),
    (748, 653, 91, 44),
    (853, 653, 91, 44),
)


def label(s: pg.Surface, value: str, x: int, y: int, n: int = 18, color: str | pg.Color = PAPER) -> None:
    img = font(n).render(value, True, color)
    s.blit(img, img.get_rect(center=(x, y)))


def road(a: int, b: int) -> list[pg.Vector2]:
    return [pg.Vector2(vertex(a, b, i)) for i in range(49)]


MENU_ACTIONS = (
    (pg.K_ESCAPE, "Resume   [Esc]"),
    (pg.K_F6, "Save or load game   [F6]"),
    (pg.K_s, "Save and leave   [S]"),
    (pg.K_l, "Leave without saving   [L]"),
)


def menu_actions() -> tuple[tuple[int, str], ...]:
    if WEB:
        return (
            MENU_ACTIONS[0],
            (pg.K_l, "Load quicksave   [L]"),
            MENU_ACTIONS[2],
            (pg.K_t, "Leave without saving   [T]"),
        )
    return MENU_ACTIONS


def menu_button(index: int) -> pg.Rect:
    return pg.Rect(439, 264 + index * 60, 402, 48)


VIEW = pg.Rect(0, 64, 960, 576)


class Atlas:
    def __init__(self, *, persist: bool = False) -> None:
        self.persist = persist and not WEB
        self.world = landscape(XY, [road(a, b) for a, b, _, _ in ROADS])
        self.zoom = 1.0
        self.camera = pg.Vector2(VIEW.center)
        self.follow = True
        self.drag: tuple[int, int] | None = None
        self.wagon = pg.transform.smoothscale(model("wagon"), (52, 30))
        self.picker: Picker | None = None
        self.menu_open = False
        self.menu_error = ""
        self.saved_state = ""
        self.browser_action = ""
        self.web_dirty = False
        self.pending_slot = ""
        self.trip = Journey()
        self.company = Company()
        self.visit: Visit | None = None
        self.march: March | None = None
        self.patrols = Patrols()
        self.fight = False
        self.waypoint: int | None = None
        self.notice = ""
        self.target = 3
        self.free = False
        self.speed = 0
        self.elapsed = 0.0

    def focus(self, point: pg.Vector2) -> None:
        half = pg.Vector2(VIEW.size) / (2 * self.zoom)
        self.camera = pg.Vector2(
            max(half.x, min(960 - half.x, point.x)), max(64 + half.y, min(640 - half.y, point.y))
        )

    def screen_point(self, point: tuple[int, int] | pg.Vector2) -> pg.Vector2:
        return (pg.Vector2(point) - self.camera) * self.zoom + VIEW.center

    def cross_country(self, pos: tuple[int, int], town: int | None = None) -> None:
        t = self.trip
        goal = (
            XY[town]
            if town is not None
            else tuple(self.camera + (pg.Vector2(pos) - VIEW.center) / self.zoom)
        )
        start = road_point(t.town, t.stops[0], t.progress + self.elapsed) if t.stops else XY[t.town]
        march = self.march or March(start, [], ticks=int(self.elapsed * TICKS))
        if not march.order(goal, town):
            self.notice = "Choose dry ground or steer around peaks"
            return
        if not self.march:
            self.elapsed %= 1 / TICKS
        self.march = march
        t.stops = ()
        t.progress = 0
        t.halt = False
        self.waypoint = None
        self.speed = 1
        self.follow = True
        self.notice = ""
        if town is not None:
            self.target = town

    def steer(self, pos: tuple[int, int]) -> None:
        """A town previews a route at rest. A road click orders a march."""
        t = self.trip
        for i, town in enumerate(XY):
            x, y = self.screen_point(town)
            if (
                pg.Rect(x - 64, y + 12, 128, 29).collidepoint(pos)
                or pg.Vector2(x, y).distance_to(pos) < 19
            ):
                if self.march:
                    self.cross_country(pos, i)
                    return
                if not t.stops:
                    self.target = i
                    self.notice = ""
                    return
                if not t.redirect(i, self.free):
                    self.notice = "Insufficient rations or crowns"
                    return
                self.target = i
                self.waypoint = None
                self.speed = 1 if t.stops else 0
                self.elapsed = 0
                self.follow = True
                self.notice = "Route changed"
                return
        distance, a, b, hours, index = min(
            (self.screen_point(p).distance_to(pos), a, b, hours, i)
            for a, b, hours, _ in ROADS
            for i, p in enumerate(road(a, b))
        )
        if (
            self.march
            or distance > 6
            or (t.stops and self.elapsed > 0)
            or (t.progress and {a, b} != {t.town, t.stops[0]})
            or (not t.progress and t.town not in (a, b))
        ):
            self.cross_country(pos)
            return
        mark = max(1, min(hours - 1, round(index * hours / 48)))
        if t.progress:
            if t.town == b:
                a, b = b, a
                mark = hours - mark
            if mark == t.progress:
                self.speed = 0
                self.waypoint = None
                self.notice = "Party halted"
                return
            if mark < t.progress:
                a, b = b, a
                mark = hours - mark
        elif t.town == b:
            a, b = b, a
            mark = hours - mark
        if self.free and not t.progress and route(a, b)[1]:
            self.notice = "Switch off toll-free travel first"
            return
        if not t.redirect(b, self.free):
            self.notice = "Need supplies to reach the next town"
            return
        self.target = b
        self.waypoint = mark
        self.speed = 1
        self.elapsed = 0
        self.follow = True
        self.notice = "Marching to road marker"

    def snapshot(self) -> Snapshot:
        return Snapshot(
            self.trip, self.march, self.company, self.patrols, self.target, self.free, self.waypoint
        )

    def resume_latest(self) -> bool:
        from sqlite3 import Error

        from carrion.campaign.desktop_save import latest

        try:
            self.restore(*latest(settings_path().with_name("blackwater.sqlite3")))
        except (OSError, Error, ValueError):
            self.notice = "No readable campaign save available."
            return False
        return True

    def checkpoint(self) -> bool:
        self.company.settle(self.trip)
        if WEB:
            self.web_dirty = True
            return False
        if not self.persist:
            return False
        from sqlite3 import Error

        from carrion.campaign.desktop_save import autosave
        from carrion.ui.save_picker import CAMPAIGN

        try:
            autosave(settings_path().with_name("blackwater.sqlite3"), self.snapshot(), CAMPAIGN)
            self.saved_state = self.snapshot().encode()
            return True
        except (OSError, Error, ValueError):
            self.notice = "Autosave failed. Use F6 to retry."
            if self.visit is not None:
                self.visit.notice = "Autosave failed. Return to the map and use F6."
            self.speed = 0
            self.elapsed = 0
            return False

    def quickslot(self, action: str) -> None:
        from sqlite3 import Error

        from carrion.campaign.desktop_save import load, save

        try:
            path = settings_path().with_name("blackwater.sqlite3")
            if action == "Save":
                save(path, self.snapshot())
                self.saved_state = self.snapshot().encode()
                self.notice = "Campaign saved"
                return
            loaded, recovered = load(path)
        except FileNotFoundError:
            self.notice = "No quicksave found"
        except Incompatible:
            self.notice = "Unsupported save version"
        except (OSError, Error, ValueError, IndexError, KeyError):
            self.notice = action + " failed. Campaign unchanged."
        else:
            self.restore(loaded, recovered)

    def restore(self, loaded: Snapshot, recovered: bool) -> None:
        self.speed = 0
        self.menu_open = False
        self.saved_state = loaded.encode()
        self.visit = None  # Visits hold references to the previous company and journey.
        self.trip, self.march, self.company = loaded.trip, loaded.march, loaded.company
        self.patrols, self.target, self.free = loaded.patrols, loaded.target, loaded.free
        self.waypoint = loaded.waypoint
        self.elapsed = 0
        self.follow = True
        self.fight = False
        self.notice = "Previous save recovered" if recovered else "Campaign loaded   /   Paused"

    def handle(self, e: pg.event.Event, pos: tuple[int, int]) -> bool:
        t = self.trip
        k = getattr(e, "key", None) if e.type == pg.KEYDOWN else None
        if self.visit is not None:
            # Only activation can commit a transaction. Ignore hover and navigation.
            activating = k in (pg.K_RETURN, pg.K_KP_ENTER) or (
                e.type == pg.MOUSEBUTTONDOWN and e.button == 1
            )
            before = self.snapshot().encode() if activating and (self.persist or WEB) else None
            if self.visit.handle(e, pos):
                changed = self.visit.checkpoint_on_exit
                if changed or self.visit.market_closed:
                    self.notice = self.visit.notice
                self.visit = None
                if changed:
                    self.checkpoint()
            elif before is not None and before != self.snapshot().encode():
                self.checkpoint()
            return False
        if self.patrols.contact:
            click = e.type == pg.MOUSEBUTTONDOWN and e.button == 1
            if k == pg.K_f or (click and pg.Rect(258, 376, 205, 48).collidepoint(pos)):
                self.fight = bool(self.company.available)
            elif k == pg.K_e or (click and pg.Rect(493, 376, 205, 48).collidepoint(pos)):
                if self.company.guarding(t):
                    self.company.escort.escort_event("raided")
                self.notice = self.patrols.resolve(t, "Evade")
                self.checkpoint()
            return k == pg.K_ESCAPE
        if self.picker:
            loaded = self.picker.handle(e, pos, self.snapshot())
            if self.picker.closed:
                self.notice = self.picker.message
                if self.picker.saved:
                    self.saved_state = self.snapshot().encode()
                self.picker = None
                if loaded:
                    self.restore(loaded.state, loaded.recovered)
            return False
        if self.pending_slot:
            click = e.type == pg.MOUSEBUTTONDOWN and e.button == 1
            if k == pg.K_y or (click and pg.Rect(403, 365, 218, 52).collidepoint(pos)):
                action, self.pending_slot = self.pending_slot, ""
                if WEB:
                    self.browser_action = action
                else:
                    self.quickslot(action)
            elif k in (pg.K_ESCAPE, pg.K_n) or (
                click and pg.Rect(659, 365, 218, 52).collidepoint(pos)
            ):
                self.pending_slot = ""
            return False
        click = e.type == pg.MOUSEBUTTONDOWN and e.button == 1
        if self.menu_open:
            if click:
                k = next(
                    (key for i, (key, _) in enumerate(menu_actions()) if menu_button(i).collidepoint(pos)),
                    None,
                )
            if WEB and k == pg.K_l:
                self.menu_open = False
                self.pending_slot = "Load"
                return False
            if k == pg.K_s:
                if WEB:
                    self.browser_action = "SaveExit"
                    return False
                if not self.checkpoint():
                    self.menu_error = "Save failed. Try F6 or resume the journey."
                    return False
                self.menu_open = False
                return True
            if k == (pg.K_t if WEB else pg.K_l):
                self.menu_open = False
                return True
            if k in (pg.K_ESCAPE, pg.K_m, pg.K_RETURN):
                self.menu_open = False
            if WEB or k != pg.K_F6:
                return False
            self.menu_open = False
        elif (self.persist or WEB) and (
            k == pg.K_m or (click and pg.Rect(BUTTONS[4]).collidepoint(pos))
            or (k == pg.K_ESCAPE and self.saved_state != self.snapshot().encode())
        ):
            self.drag = None
            self.speed = 0
            self.menu_error = ""
            self.menu_open = True
            return False
        if not WEB and (
            k == pg.K_F6
            or (
                e.type == pg.MOUSEBUTTONDOWN
                and e.button == 1
                and pg.Rect(620, 697, 324, 23).collidepoint(pos)
            )
        ):
            from carrion.ui.save_picker import Picker

            self.speed = 0
            self.drag = None
            self.picker = Picker(settings_path().with_name("blackwater.sqlite3"))
            return False
        if WEB and k in (pg.K_i, pg.K_o, pg.K_a):
            self.speed = 0
            self.drag = None
            self.pending_slot = {pg.K_i: "Import", pg.K_o: "Export", pg.K_a: "Resume"}[k]
            return False
        save_key, load_key = (pg.K_s, pg.K_l) if WEB else (pg.K_F5, pg.K_F9)
        if k in (save_key, load_key):
            self.speed = 0
            self.drag = None
            self.pending_slot = "Save" if k == save_key else "Load"
            return False
        if k == pg.K_j or (
            e.type == pg.MOUSEBUTTONDOWN and e.button == 1
            and pg.Rect(260, 653, 172, 42).collidepoint(pos)
        ):
            self.speed = 0
            self.drag = None
            self.visit = Visit(t, self.company, self.patrols)
            self.visit.page = "journal"
            return False
        if self.march and not self.march.path and (
            k == pg.K_t or (e.type == pg.MOUSEBUTTONDOWN and e.button == 1 and ENTER.collidepoint(pos))
        ):
            self.speed = 0
            self.drag = None
            self.visit = Visit(t, self.company, self.patrols)
            self.visit.field = (self.patrols, self.march.pos)
            self.visit.page = "rest"
            return False
        if (
            not self.march
            and (not t.stops or trader_here(t))
            and (
                k == pg.K_t
                or (e.type == pg.MOUSEBUTTONDOWN and e.button == 1 and ENTER.collidepoint(pos))
            )
        ):
            self.speed = 0
            self.drag = None
            self.visit = Visit(t, self.company, self.patrols)
            return False
        if self.company.camp is not None:
            if k == pg.K_ESCAPE or (
                e.type == pg.MOUSEBUTTONDOWN and e.button == 1
                and pg.Rect(BUTTONS[0]).collidepoint(pos)
            ):
                return True
            if e.type in (pg.KEYDOWN, pg.MOUSEBUTTONDOWN):
                self.notice = "Second watch paused. Press T to resume or leave."
            return False
        if e.type == pg.MOUSEWHEEL and VIEW.collidepoint(pos):
            offset = pg.Vector2(pos) - VIEW.center
            anchor = self.camera + offset / self.zoom
            self.zoom = max(1.0, min(2.5, self.zoom * 1.25 ** max(-6, min(6, e.y))))
            self.focus(anchor - offset / self.zoom)
            self.follow = False
            return False
        if e.type == pg.MOUSEBUTTONDOWN and e.button in (2, 3) and VIEW.collidepoint(pos):
            self.drag = pos
            self.follow = False
        if e.type in (pg.MOUSEBUTTONUP, pg.WINDOWFOCUSLOST):
            self.drag = None
        if e.type == pg.MOUSEMOTION and self.drag is not None:
            self.focus(self.camera + (pg.Vector2(self.drag) - pos) / self.zoom)
            self.drag = pos
        if k in (pg.K_HOME, pg.K_0):
            self.follow = True
            if k == pg.K_0:
                self.zoom = 1.0
            return False
        keys = (
            pg.K_f,
            pg.K_RETURN,
            pg.K_b,
            pg.K_x,
            pg.K_ESCAPE,
            pg.K_SPACE,
            pg.K_1,
            pg.K_2,
            pg.K_3,
        )
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
            for rect, key in zip(BUTTONS, keys, strict=True):
                if pg.Rect(rect).collidepoint(pos):
                    k = key
            if VIEW.collidepoint(pos):
                self.steer(pos)
                return False
            if t.stops and pg.Rect(BUTTONS[2]).collidepoint(pos):
                k = pg.K_x
        if k == pg.K_ESCAPE:
            self.drag = None
            self.speed = 0
            return True
        if self.march:
            if k in (pg.K_SPACE, pg.K_RETURN) and self.march.path:
                self.speed = 0 if self.speed else 1
            elif k in keys[6:] and self.march.path:
                self.speed = (1, 2, 4)[keys.index(k) - 6]
            elif k == pg.K_x:
                self.march.path.clear()
                self.march.town = None
                self.speed = 0
            return False
        if t.stops:
            if k in (pg.K_SPACE, pg.K_RETURN):
                self.speed = 0 if self.speed else 1
            elif k in keys[6:]:
                self.speed = (1, 2, 4)[keys.index(k) - 6]
            elif k == pg.K_x:
                self.waypoint = None
                t.halt = not t.halt
                self.target = t.stops[0] if t.halt else t.stops[-1]
        elif k in (pg.K_RIGHT, pg.K_LEFT, pg.K_TAB):
            self.target = (self.target + (-1 if k == pg.K_LEFT else 1)) % len(TOWNS)
            self.follow = False
            self.focus(pg.Vector2(XY[self.target]))
        elif k == pg.K_f:
            self.free = not self.free
        elif k == pg.K_b:
            if t.provision():
                self.checkpoint()
        elif k == pg.K_x:
            self.target = t.town
        elif k == pg.K_RETURN and t.depart(self.target, self.free):
            self.follow = True
            self.speed = 1
            self.elapsed = 0
        return False

    def update(self, dt: float) -> None:
        if self.pending_slot or self.picker or self.menu_open:
            return
        if self.visit is None:
            previous = self.patrols.contact
            self.advance(dt)
            gang = self.patrols.contact
            if previous is None and gang is not None:
                self.company.disrupt_imports(self.trip.hour, (gang.a, gang.b))
        self.company.settle(self.trip)

    def advance(self, dt: float) -> None:
        if self.patrols.contact:
            return
        self.elapsed += dt * self.speed
        if self.march:
            m = self.march
            t = self.trip
            while self.elapsed + 1e-9 >= 1 / TICKS and m.path:
                self.elapsed = max(0, self.elapsed - 1 / TICKS)
                self.notice = self.company.pursue(t) if m.pos == XY[t.town] else ""
                self.patrols.observe(m.pos, t.hour * TICKS + m.ticks)
                m.tick(t)
                job = self.company.survey
                near_tower = job.accepted is not None and not job.branch and dist(m.pos, TOWER) <= 15
                found = near_tower and "surveyed" not in job.events
                if found:
                    job.events.append("surveyed")
                if near_tower:
                    self.notice = "Ruined tower found   /   Return to Ashmill"
                self.patrols.observe(m.pos, t.hour * TICKS + m.ticks)
                if not m.path and m.town is not None:
                    t.town = m.town
                    self.march = None
                    self.patrols.passed = False
                    self.patrols.avoided.clear()
                    self.checkpoint()
                else:
                    self.patrols.scout(m.pos, t.hour + m.ticks / TICKS)
                    if found:
                        self.checkpoint()
                if not m.path or self.patrols.contact:
                    self.elapsed = 0
                    self.speed = 0
                    break
            return
        while self.elapsed >= 1 and self.trip.stops:
            self.elapsed -= 1
            self.notice = ""
            previous = self.trip.town
            if not self.trip.progress:
                self.notice = self.company.pursue(self.trip)
            escorting = self.company.guarding(self.trip)
            rebate = self.company.bridge_rebate(self.trip)
            self.patrols.tick(self.trip)
            if rebate:
                self.trip.gold += rebate
                self.notice = f"Bridge agreement   /   {rebate} crowns refunded"
            if previous != self.trip.town:
                if escorting:
                    self.company.escort.escort_event("arrived")
                    self.notice = "Wagon arrived. Collect the fee at Highwatch."
                self.checkpoint()
            if self.waypoint == self.trip.progress:
                self.waypoint = None
                self.speed = 0
                self.elapsed = 0
                self.notice = "Party halted   /   Space to continue"
                return
            if self.patrols.contact:
                self.speed = 0
                self.elapsed = 0
                self.drag = None
                return
        if not self.trip.stops:
            self.speed = 0
            self.elapsed = 0

    def draw(self, s: pg.Surface) -> None:
        t = self.trip
        if self.visit is not None:
            self.visit.draw(s, self.world)
            return
        s.fill(INK)

        hours, toll, path = route(t.town, self.target, self.free)
        if t.stops:
            path = (t.town, *(t.stops[:1] if t.halt else t.stops))
            hours = sum(route(a, b)[0] for a, b in itertools.pairwise(path)) - t.progress
            toll = sum(route(a, b)[1] for a, b in itertools.pairwise(path))
            if t.progress:
                toll -= route(t.town, t.stops[0])[1]
        marker = pg.Vector2(XY[t.town])
        if t.stops:
            leg = road(t.town, t.stops[0])
            phase = (t.progress + self.elapsed) * 48 / route(t.town, t.stops[0])[0]
            i = int(phase)
            marker = leg[i].lerp(leg[i + 1], phase - i)
        m = self.march
        if m:
            marker = pg.Vector2(m.pos)
            path = ()
            hours = ceil(
                sum(dist(a, b) for a, b in itertools.pairwise([m.pos, *m.path])) / (STEP * TICKS)
            )
            toll = 0
        if self.follow:
            self.focus(marker)
        region = pg.Rect(0, 0, round(1920 / self.zoom), round(1152 / self.zoom))
        region.center = round(self.camera.x * 2), round(self.camera.y * 2)
        region.clamp_ip(self.world.get_rect())
        pg.transform.smoothscale(self.world.subsurface(region), VIEW.size, s.subsurface(VIEW))
        s.set_clip(VIEW)
        now = t.hour + self.elapsed + (m.ticks / TICKS if m else 0)
        light = now % 24
        if light < 7 or light > 17:
            strength = min(1, max(7 - light, light - 17) / 3)
            shade = pg.Surface(VIEW.size)
            shade.fill(
                (int(255 - 125 * strength), int(255 - 107 * strength), int(255 - 65 * strength))
            )
            s.blit(shade, VIEW, special_flags=pg.BLEND_RGB_MULT)
        center = self.screen_point(marker)
        fog = pg.Surface(VIEW.size, pg.SRCALPHA)
        fog.fill((15, 23, 30, 100))
        if self.zoom == 1.0:
            # Soften the boundary between travelled corridors and unfamiliar land.
            haze = pg.Surface((MAP_COLUMNS * 8, MAP_ROWS * 8), pg.SRCALPHA)
            haze.fill((15, 23, 30, 177))
            for cell in self.patrols.explored:
                origin = (cell % MAP_COLUMNS * 8 + 4, cell // MAP_COLUMNS * 8 + 4)
                pg.draw.circle(haze, (15, 23, 30, 96), origin, 16)
            pg.transform.smoothscale(haze, VIEW.size, fog)
        radius = int(sight(now, 172) * self.zoom)
        for extra in range(16, -1, -2):
            pg.draw.circle(fog, (15, 23, 30, extra * 6), center - VIEW.topleft, radius + extra)
        s.blit(fog, VIEW)
        pg.draw.circle(s, "#e2cc96", center, radius, 1)
        search = None
        if self.zoom == 1.0 and self.company.bounty.stage(t.hour) == "active":
            # Only mark the public route. Its geometry must not depend on the patrol.
            target = GANG_IDS[self.company.bounty.target]
            points = [self.screen_point(q) for q in road(target.a, target.b)]
            for index in range(4, 44, 5):
                segment = points[index:index + 4]
                pg.draw.lines(s, INK, False, segment, 7)
                pg.draw.lines(s, "#f79a72", False, segment, 4)
            search = points[24]
        survey = self.company.survey
        if survey.accepted is not None and not survey.branch:
            found = "surveyed" in survey.events
            centre = self.screen_point(TOWER if found else (455, 452))
            radius = round((9 if found else 40) * self.zoom)
            pg.draw.circle(s, INK, centre, radius, 4)
            pg.draw.circle(s, GOLD, centre, radius, 2)
        if m and m.path:
            for dot in m.path[::2]:
                pg.draw.circle(s, GOLD, self.screen_point(dot), 3)
            pg.draw.circle(s, PAPER, self.screen_point(m.path[-1]), 10, 2)
        for a, b in itertools.pairwise(path):
            pts = road(a, b)
            start = int(phase) + 1 if t.stops and a == t.town else 0
            for point in pts[start::2]:
                p = self.screen_point(point)
                pg.draw.circle(s, "#593623", p, 4)
                pg.draw.circle(s, "#ffd988", p, 2)
        if self.waypoint is not None:
            at = self.waypoint * 48 / route(t.town, t.stops[0])[0]
            spot = self.screen_point(leg[int(at)].lerp(leg[int(at) + 1], at - int(at)))
            pg.draw.circle(s, INK, spot, 11)
            pg.draw.circle(s, GOLD, spot, 9, 3)
        for i, town in enumerate(XY):
            x, y = self.screen_point(town)
            if i == 1 and self.company.rival_phase:
                phase_id = self.company.rival_phase
                color = "#b44838" if phase_id == 2 else GOLD if phase_id == 1 else "#35826a"
                pole = int(x - 68), int(y + 5)
                px, py = pole
                pg.draw.line(s, PAPER, pole, (px, py - 37), 2)
                flag = [(px, py - 36), (px + 32, py - 36), (px + 24, py - 26),
                        (px + 32, py - 16), (px, py - 16)]
                pg.draw.polygon(s, color, flag)
                pg.draw.polygon(s, PAPER, flag, 1)
                label(s, ("", "!", "R", "C", "C")[phase_id], px + 12, py - 26, 16, PAPER if phase_id != 1 else INK)
            rect = pg.Rect(x - 64, y + 12, 128, 29)
            pg.draw.rect(s, INK, rect, 0, 5)
            pg.draw.rect(
                s,
                GOLD if i == (m.town if m else self.target) else "#8f815f",
                rect,
                2 if i == (m.town if m else self.target) else 1,
                5,
            )
            label(
                s,
                TOWNS[i],
                *rect.center,
                18,
                GOLD if i == (m.town if m else self.target) else PAPER,
            )
        occupied = [pg.Rect(x - 66, y + 10, 132, 33) for x, y in map(self.screen_point, XY)]
        occupied.append(pg.Rect(center.x - 33, center.y - 69, 75, 79))
        spotted = False
        visible = self.patrols.visible(tuple(marker), now)
        for gang in visible:
            u, v = self.screen_point(gang.location(now))
            alerted = gang.sees(tuple(marker), now)
            spotted |= alerted
            pg.draw.circle(
                s, "#f77150" if alerted else "#b99064", (u, v), int(gang.radius(now) * self.zoom), 1
            )
            if not VIEW.collidepoint(u, v):
                continue
            offset = 0
            for rect in occupied:
                if rect.collidepoint(u, v):
                    anchor = rect.bottom + 15 if rect.bottom + 28 < VIEW.bottom else rect.top - 15
                    pg.draw.line(s, INK, (u, v), (u, anchor), 2)
                    v = anchor
                    break
            for shift in (0, -30, 90, -60, -90, 120, -120, 150):
                tag = pg.Rect(u - 65, v + shift - 41, 130, 55)
                if tag.collidelist(occupied) == -1 and VIEW.contains(tag):
                    if shift:
                        pg.draw.line(s, INK, (u, v), (u, v + shift), 2)
                    offset = shift
                    occupied.append(tag)
                    break
            pg.draw.circle(s, INK, (u, v), 13)
            pg.draw.circle(s, "#a12f21", (u, v), 11)
            label(s, "!" if alerted else "?", int(u), int(v) - 1, 18)
            plate = pg.Rect(u - 65, v + offset - 41, 130, 25)
            pg.draw.rect(s, "#501e18", plate, 0, 5)
            label(s, gang.name, *plate.center, 15)
        if search is not None:
            for dx in (-183, 16, -252, -308):
                plate = pg.Rect(search.x + dx, search.y - 14, 167, 28)
                if VIEW.contains(plate) and plate.collidelist(occupied) == -1:
                    occupied.append(plate)
                    if dx < -183:
                        pg.draw.line(s, "#f79a72", plate.midright, (search.x - 72, search.y), 2)
                    pg.draw.rect(s, INK, plate, 0, 5)
                    pg.draw.rect(s, "#f79a72", plate, 1, 5)
                    label(s, "Red Sash search area", *plate.center, 16)
                    break
        if self.zoom == 1.0:
            for gang, tick in sorted(self.patrols.sightings.items(), key=lambda pair: pair[0].name):
                age = now - tick / TICKS
                if gang in visible or gang in self.patrols.defeated or not 0 <= age < 24:
                    continue
                tint = pg.Color(PAPER).lerp("#ad9f8c", age / 24)
                u, v = self.screen_point(gang.location(tick / TICKS))
                if not VIEW.collidepoint(u, v):
                    continue
                for shift in (-37, 13, -66, 42):
                    tag = pg.Rect(u - 91, v + shift, 182, 24)
                    if VIEW.contains(tag) and tag.collidelist(occupied) == -1:
                        clear = pg.Rect(u - 7, v - 7, 14, 14).collidelist(occupied) == -1
                        occupied.append(tag)
                        if clear:
                            pg.draw.circle(s, tint, (u, v), 7, 2)
                            pg.draw.line(s, tint, (u, v), tag.center)
                        pg.draw.rect(s, INK, tag, 0, 5)
                        if not clear:
                            pg.draw.circle(s, tint, (tag.left + 10, tag.centery), 5, 1)
                        when = f"{int(age)}h ago" if age >= 1 else "<1h ago"
                        label(s, f"{gang.name} / {when}", *tag.center, 15, tint)
                        break
        x, y = self.screen_point(marker)
        s.blit(self.wagon, (x - 32, y - 27))
        for i, (dx, dy) in enumerate(((19, -9), (30, 1), (12, 5))):
            u, v = x + dx, y + dy
            pg.draw.ellipse(s, INK, (u - 5, v - 2, 14, 5))
            for sign in (-1, 1):
                step = sin(now * 24 + i) * 2 if self.speed else 0
                pg.draw.line(s, INK, (u, v - 8), (u + sign * (2 + step), v), 3)
            pg.draw.circle(s, "#773128", (u, v - 11), 6)
            pg.draw.circle(s, INK, (u, v - 17), 5)
            pg.draw.circle(s, "#bdb49a", (u - 1, v - 18), 4)
        pg.draw.line(s, INK, (x, y), (x, y - 66), 3)
        pg.draw.polygon(
            s,
            "#822c28",
            [(x, y - 65), (x + 36, y - 65), (x + 29, y - 52), (x + 36, y - 39), (x, y - 39)],
        )
        label(s, "C", int(x) + 14, int(y) - 53, 18, GOLD)
        s.set_clip(None)
        label(
            s, "Wheel zoom   /   Right drag   /   Home follow   /   0 overview", 346, 709, 14, GOLD
        )
        pg.draw.rect(s, INK, (0, 0, 1280, 64))
        for a, b in [((0, 63), (1280, 63)), ((960, 64), (960, 640)), ((0, 640), (960, 640))]:
            pg.draw.line(s, GOLD, a, b)
        label(s, "Blackwater Vale", 155, 31, 29, GOLD)
        label(s, f"Day {1 + t.hour // 24}    /    {t.hour % 24:02}:00", 460, 31, 21)
        label(s, f"{t.gold} crowns        {t.food} rations", 785, 31, 21)
        label(s, "THE CARRION COMPANY", 1110, 31, 17, GOLD)
        label(
            s,
            "CROSS COUNTRY" if m else "ON THE ROAD" if t.stops else "AT " + TOWNS[t.town].upper(),
            1110,
            112,
            17,
            GOLD,
        )
        label(s, "Open ground" if m and m.town is None else TOWNS[self.target], 1110, 164, 33)
        label(
            s,
            "Click to redirect"
            if m
            else "Via " + TOWNS[path[1]]
            if len(path) > 2
            else "Direct road"
            if hours
            else "In town",
            1110,
            207,
        )
        label(s, f"{hours} hours    /    {hours} rations", 1110, 263, 21, GOLD)
        label(s, f"Road toll     {toll} crowns" if toll else "No toll", 1110, 302)
        action = "Travel   [Enter]" if hours else "Choose a town"
        if hours > t.food or toll > t.gold:
            action = "Need food" if hours > t.food else "Try toll-free"
        names = [
            "Toll-free   [F]" if self.free else "Fastest   [F]",
            action,
            "Resupply   [B]",
            "Clear route   [X]",
            "Menu   [M]" if self.persist or WEB else "Menu   [Esc]",
            "Pause" if self.speed else "Resume" if t.stops else "At rest",
            "1x",
            "2x",
            "4x",
        ]
        if t.stops:
            names[:4] = [
                "Next   " + TOWNS[t.stops[0]],
                "Pause   [Space]" if self.speed else "Resume   [Space]",
                f"Halt in {self.waypoint - t.progress}h"
                if self.waypoint
                else "Stop at next town"
                if t.halt
                else "Travelling",
                "Continue route   [X]" if t.halt else "Stop next town   [X]",
            ]
        if m:
            names[:4] = [
                "Sight    " + str(int(sight(now, 172))),
                ("Pause   [Space]" if self.speed else "Resume   [Space]")
                if m.path
                else "Click map to move",
                "Public bridges",
                "Halt   [X]",
            ]
            names[5] = "Pause" if self.speed else "Resume" if m.path else "At rest"
        for i, (box, name) in enumerate(zip(BUTTONS, names, strict=True)):
            rect = pg.Rect(box)
            active = i == 1 or i == 5 + (0, 1, 2, 4).index(self.speed)
            pg.draw.rect(s, "#80382b" if active else "#373127", rect, 0, 5)
            pg.draw.rect(s, GOLD if active else "#82693f", rect, 1, 5)
            label(s, name, *rect.center, 18)
        if m:
            label(s, "Forage if empty   /   +6h", 1110, 554, 16)
        elif not t.stops:
            label(
                s,
                "Full pack"
                if t.food == 36
                else "Up to 18 food / " + ("10 gold" if t.gold >= 10 else "12h work"),
                1110,
                554,
                16,
            )
        label(s, "Journal   [J]", 346, 675)
        if m and not m.path:
            button(s, ENTER, "Field camp   [T]", True)
        elif not m and trader_here(t):
            button(s, ENTER, "Road trader   [T]", True)
        elif not m and not t.stops:
            title = "Second watch" if self.company.camp is not None else "Enter " + TOWNS[t.town]
            button(s, ENTER, title + "   [T]", True)
        else:
            label(s, "Browser save" if WEB else "Blackwater Vale", 1110, 682, 16, GOLD)

        if WEB and not self.patrols.contact:
            label(s, "S Save   L Load   A Resume   I Import   O Export", 782, 708, 15, GOLD)
        if not WEB and not self.patrols.contact:
            label(s, "F6   Saves    /    F5   Quicksave    /    F9   Quickload", 782, 708, 15, GOLD)
        if spotted and not self.patrols.contact:
            pg.draw.rect(s, "#712820", (715, 77, 224, 34), border_radius=5)
            label(s, "Spotted by bandits", 827, 94, 17)
        if self.notice:
            pg.draw.rect(s, INK, (270, 77, 420, 40), border_radius=6)
            label(s, self.notice, 480, 97, 19, GOLD)
        if gang := self.patrols.contact:
            veil = pg.Surface(s.get_size())
            veil.fill((135, 135, 135))
            s.blit(veil, (0, 0), special_flags=pg.BLEND_RGB_MULT)
            panel = pg.Rect(194, 196, 572, 274)
            pg.draw.rect(s, INK, panel, 0, 9)
            pg.draw.rect(s, GOLD, panel, 2, 9)
            title = "BANDIT AMBUSH"
            if self.company.guarding(t):
                title = "WAGON RAID / Only victory protects the full fee"
            label(s, title, 480, 229, 18, GOLD)
            label(s, gang.name, 480, 275, 32)
            label(s, f"Three raiders     /     Bounty   {gang.reward} crowns", 480, 317)
            label(s, "Defeat or withdrawal costs up to 20 crowns", 480, 348, 16)
            fight = "Fight   [F]" if self.company.available else "None ready"
            for x, title in [(258, fight), (493, "Evade  +3h   [E]")]:
                pg.draw.rect(s, "#80382b", (x, 376, 205, 48), border_radius=5)
                label(s, title, x + 102, 400)
            label(s, "Esc   Return to menu", 480, 447, 15, GOLD)

        if self.pending_slot:
            veil = pg.Surface(s.get_size(), pg.SRCALPHA)
            veil.fill((8, 10, 12, 160))
            s.blit(veil, (0, 0))
            panel = pg.Rect(346, 235, 588, 230)
            pg.draw.rect(s, INK, panel, 0, 8)
            pg.draw.rect(s, GOLD, panel, 2, 8)
            label(s, self.pending_slot + " campaign?", 640, 282, 30, GOLD)
            message = {
                "Save": "Replace the quicksave?",
                "Load": "Unsaved progress will be lost.",
                "Resume": "Replace progress with last autosave?",
                "Import": "Replace current progress? Quicksave stays intact.",
                "Export": "Download the current journey as JSON?",
            }[self.pending_slot]
            label(s, message, 640, 329, 20)
            button(s, pg.Rect(403, 365, 218, 52), self.pending_slot + "   [Y]", True)
            button(s, pg.Rect(659, 365, 218, 52), "Cancel   [Esc]")
        if self.menu_open:
            veil = pg.Surface(s.get_size(), pg.SRCALPHA)
            veil.fill((8, 10, 12, 160))
            s.blit(veil, (0, 0))
            panel = pg.Rect(371, 138, 538, 444)
            pg.draw.rect(s, INK, panel, 0, 9)
            pg.draw.rect(s, GOLD, panel, 2, 9)
            label(s, "Campaign paused", 640, 181, 30, GOLD)
            dirty = self.saved_state != self.snapshot().encode()
            label(s, "Unsaved progress" if dirty else "Progress saved", 640, 227, 19)
            for i, (_, title) in enumerate(menu_actions()):
                button(s, menu_button(i), title, i == 0)
            message = self.menu_error or "Save and leave uses an automatic slot."
            label(s, message, 640, 535, 18, GOLD)
        if self.picker:
            self.picker.draw(s)
