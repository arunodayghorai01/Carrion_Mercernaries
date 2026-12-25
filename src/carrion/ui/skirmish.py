"""Pygame adapter for the first skirmish. Playback only schedules decisions."""

from array import array
from copy import deepcopy
from math import pi, sin

import pygame as pg

from carrion.ai.orders import Job, Orders
from carrion.animation.attacks import STEP, scaled_attack, spearwall_thrust, track
from carrion.animation.playback import movement, mover_pose, sample
from carrion.animation.poses import defence, draw_pose, gait
from carrion.audio.combat import CombatAudio
from carrion.combat import native, tactics
from carrion.combat.awareness import MovePreview, preview, wall_zones
from carrion.combat.battlefield import Board, edge, ray, vision
from carrion.combat.duel import BOARD, LEVEL, Cell, Fighter, cost, exertion
from carrion.combat.gear import ARMOUR, SHIELDS
from carrion.combat.skirmish import DISENGAGE_DISTANCE, Battle, Command
from carrion.rendering import terrain
from carrion.rendering.field import BLUE, GOLD, INK, RED
from carrion.rendering.miniatures import model, portrait
from carrion.ui import action_bar
from carrion.ui.battlefields import Selection
from carrion.ui.controls import SKIRMISH_MENU, menu_icon
from carrion.ui.morale import gauge
from carrion.ui.runtime import WEB, FieldDrag, autobattle_enabled, frame
from carrion.ui.squads import Setup
from carrion.ui.title import Settings, pause_game
from carrion.ui.trim import leather

PAPER = (241, 230, 207)
DIM = (175, 177, 159)
FIELD = pg.Rect(0, 90, 1280, 474)
DETAILS = pg.Rect(888, 90, 392, 474)
INFO = pg.Rect(898, 9, 100, 36)
PAUSE = pg.Rect(1006, 9, 54, 36)
SPEED = pg.Rect(1068, 9, 60, 36)
FULL = pg.Rect(79, 106, 2310, 1180)
FLAT = dict.fromkeys(BOARD, "Grass")


def project(pos: tuple[int, int], camera: pg.Rect) -> tuple[int, int]:
    return (
        round((pos[0] - camera.x) * FIELD.w / camera.w),
        FIELD.y + round((pos[1] - camera.y) * FIELD.h / camera.h),
    )


def point(p: Cell, tiles=FLAT, camera=FULL) -> tuple[int, int]:
    return project(terrain.point(p, tiles), camera)


def pick(pos: tuple[int, int], tiles=FLAT, camera=FULL) -> Cell | None:
    if not FIELD.collidepoint(pos):
        return None
    return terrain.pick(
        (
            camera.x + pos[0] * camera.w / FIELD.w,
            camera.y + (pos[1] - FIELD.y) * camera.h / FIELD.h,
        ),
        tiles,
    )


def tone(hz: int) -> pg.mixer.Sound | None:
    spec = pg.mixer.get_init()
    if not spec or spec[1] != -16:
        return None
    rate, _, channels = spec
    if native.enabled:
        return pg.mixer.Sound(buffer=native.tone(hz, rate, channels))
    frames = rate // 7
    return pg.mixer.Sound(
        buffer=array(
            "h",
            (
                int(
                    5600
                    * (1 - i / frames) ** 2
                    * sin(2 * pi * hz * i / rate * (1 - 0.35 * i / frames))
                )
                for i in range(frames)
                for _ in range(channels)
            ),
        )
    )


END_BUTTON = pg.Rect(354, 401, 270, 53)
PURSUE_BUTTON = pg.Rect(656, 401, 270, 53)
CURRENT = pg.Rect(234, 4, 86, 80)
QUEUE_SIZE = 6
ARROWS = (pg.Rect(325, 12, 29, 66), pg.Rect(853, 12, 29, 66))


ORDER_BUTTONS: dict[Job, pg.Rect] = {
    "hold": pg.Rect(906, 49, 76, 36),
    "protect": pg.Rect(987, 49, 88, 36),
    "advance": pg.Rect(1080, 49, 96, 36),
    "auto": pg.Rect(1181, 49, 75, 36),
}


class View:
    def shown(self, i: int) -> bool:
        return self.b.side[i] == 0 or self.b.units[i].pos in self.light or self.b.over

    def illuminate(self) -> None:
        b = self.b
        self.shade: pg.Surface | None = None
        self.light = set(b.tiles) if self.spectator else b.visible(0)
        if not self.shown(self.inspect):
            self.inspect = next(iter(b.living(0)), 0)

    def __init__(self, b: Battle, settings: Settings | None = None):
        self.settings = settings or Settings()
        self.b = b
        self.campaign = False
        # Give a fitted map room to slide in every direction without changing world coordinates.
        self.backdrop = pg.Surface((3040, 1760))
        self.backdrop.fill((34, 42, 32))
        self.world = self.backdrop.subsurface((240, 160, 2560, 1440))
        terrain.paint(self.world, b.tiles, b.seed)
        self.screen = pg.Surface((1280, 720))
        self.board = pg.Surface(FIELD.size)
        self.camera = FULL.copy()
        self.zoom = 1.0
        self.refresh()
        self.fonts = {}
        self.orders = Orders()
        self.test_controls = autobattle_enabled()
        self.auto = self.orders.auto
        self.seed_input: str | None = None
        self.speed, self.muted = self.settings.speed, self.settings.muted
        self.paused = self.journal = False
        self.scroll = 0
        self.mode = ""
        self.portrait_offset = 0
        self.skill_offset = 0
        self.details = False
        self.pursuing = False
        self.inspect = b.actor
        self.spectator = False
        self.notes: list[str] = []
        self.illuminate()
        self.delay = 0.0
        self.breath_time = 0.0
        self.turn_time = 0.0
        self.drag = FieldDrag()
        self.duration = 0.0
        self.contact = 0.0
        self.attack_visible = False
        self.segments = []
        self.before = deepcopy(b.units)
        self.message = "Select Move, Strike or a skill. Right-click cancels."
        self.audio = CombatAudio()
        self.paths = b.paths()

    def label(self, msg, x, y, size=16, col=PAPER, center=False, title=False):
        key = (size, title)
        if key not in self.fonts:
            self.fonts[key] = pg.font.SysFont("Georgia" if title else "Segoe UI", size, bold=True)
        img = self.fonts[key].render(str(msg), True, col)
        self.screen.blit(img, img.get_rect(center=(x, y)) if center else (x, y))

    @property
    def automatic(self) -> bool:
        return bool(self.b.side[self.b.actor] or self.b.actor in self.auto or self.b.active.routed)

    @property
    def offer_end(self) -> bool:
        return (
            not (self.delay or self.pursuing or self.journal or self.seed_input is not None)
            and self.b.can_end_battle
        )

    def issue(self, c: Command) -> None:
        b = self.b
        escape = b.escape_path() if b.active.routed else []
        seen = self.shown(c.actor)
        target_seen = c.target is not None and self.shown(c.target)
        old = deepcopy(b.units)
        light_before = self.light
        visible_before = {k for k in range(len(b.units)) if self.shown(k)}
        old_links = tactics.links(b, visible_before)
        log_start = len(b.log)
        if not b.play(c):
            self.message = "Invalid action. Select a highlighted target."
            return
        if not b.can_end_battle:
            self.pursuing = False
        if not isinstance(b.tiles, Board):
            self.notes.extend(b.log[log_start:])
        updates = self.orders.reconcile(b)
        self.route = [old[c.actor].pos]
        if c.action == "move":
            path = escape or self.paths.get(c.cell, [])
            if b.units[c.actor].pos in path:
                self.route += path[: path.index(b.units[c.actor].pos) + 1]
        self.skill_offset = 0
        self.details = False
        self.before = old
        self.mode = ""
        self.portrait_offset = 0
        self.inspect = b.actor
        self.illuminate()
        if not seen or (b.side[c.actor] and any(p not in self.light for p in self.route)):
            self.route = []
            old[c.actor].pos = b.units[c.actor].pos
        if (
            self.zoom > 1
            and c.actor != b.actor
            and not FIELD.inflate(-80, -100).collidepoint(self.point(b.active.pos))
        ) and self.shown(b.actor):
            self.focus(b.active.pos)
        self.paths = b.paths() if not b.over else {}
        fallen = any(f.hp and not g.hp for f, g in zip(old, b.units, strict=True))
        self.attack_visible = bool(
            seen
            and target_seen
            and self.shown(c.actor)
            and c.target is not None
            and self.shown(c.target)
        )
        self.segments = []
        if c.action == "move" and self.route and b.counter_contacts:
            contacts = [
                event
                for event in b.counter_contacts
                if event[0] in visible_before
                and (self.spectator or event[1] in light_before or event[1] in self.light)
            ]
            if contacts:
                self.segments = movement(
                    old[c.actor].pos, path, b.units[c.actor].pos, old, contacts
                )
        self.contact = 0.0
        duration = 0.7 if fallen else 0.42
        if self.attack_visible:
            clip = track(old[c.actor], c.action == "skill")
            self.contact = clip.contact
            duration = clip.seconds
        elif self.segments:
            duration = sum(segment.seconds for segment in self.segments)
        elif len(self.route) > 1:
            duration = max(duration, STEP * (len(self.route) - 1))
        self.delay = self.duration = duration
        self.audio.pending.clear()
        if self.attack_visible and c.target is not None:
            self.audio.attack(
                old[c.actor],
                old[c.target],
                b.last_impact,
                self.contact * duration,
                duration,
                bash=c.action == "skill" and old[c.actor].weapon == "Short sword",
                intercepted=b.interception is not None,
            )
        elif self.segments:
            mover = deepcopy(old[c.actor])
            offset = 0.0
            for part in self.segments:
                if part.source is None:
                    self.audio.pending.append((offset, "step"))
                else:
                    self.audio.attack(
                        old[part.source],
                        mover,
                        part.impact,
                        offset + part.contact * part.seconds,
                        part.seconds,
                    )
                    mover.hp -= part.damage
                    if part.impact:
                        mover.shield -= part.impact.shield
                        mover.armour -= part.impact.wear
                offset += part.seconds
        elif seen and self.shown(c.actor) and c.action == "move":
            for step in range(len(self.route) - 1):
                self.audio.pending.append((step * STEP, "step"))
        losses = [f.callsign for i, f in enumerate(b.units) if f.lost and not old[i].lost]
        self.message = ", ".join(losses) + " lost / fled the field" if losses else b.log[-1][:125]

        if isinstance(b.tiles, Board):
            self.message = "Enemy activity beyond sight"
            if seen and self.shown(c.actor):
                self.message = f"{old[c.actor].callsign} / {c.action.replace('_', ' ')}"
                if any(not part.wall and part.source is not None for part in self.segments):
                    self.message += " / Opportunity attack stopped movement"
                if b.contact and b.side[c.actor] == 0:
                    self.message += " / Enemy spotted"
                if c.target is not None and self.shown(c.target):
                    unit = b.units[c.target]
                    if b.interception:
                        self.message = (
                            f"{b.interception.source} intercepted the arrow / {unit.callsign}"
                        )
                    else:
                        self.message += f" / {unit.callsign} -{old[c.target].hp - unit.hp} HP"
            elif not self.shown(c.actor):
                self.delay = 0
            if not self.spectator and seen and self.shown(c.actor):
                self.notes.append(self.message)
                for k, unit in enumerate(b.units):
                    if self.shown(k) and unit.stamina != old[k].stamina:
                        self.notes.append(
                            f"{unit.callsign} / {unit.stamina - old[k].stamina:+} STA / {unit.fatigue.name}"
                        )
            if not self.spectator:
                for k, unit in enumerate(b.units):
                    if old[k].on_field and not unit.on_field and self.shown(k):
                        self.notes.append(unit.callsign + (" fled" if unit.lost else " fell"))

        if b.tactics:
            for k, kind, damage in b.reactions:
                if self.shown(k) and self.shown(c.actor):
                    updates.append(f"{b.units[k].callsign} / {kind} / -{damage} HP")
            visible = {k for k in range(len(b.units)) if self.shown(k)}
            for k in sorted(visible):
                unit = b.units[k]
                if unit.on_field and unit.disrupted and not old[k].disrupted:
                    updates.append(f"{unit.callsign} / Rear hit / Disrupted")
            current = tactics.links(b, visible)
            for pair, kind in old_links.items():
                if current.get(pair) != kind and visible.issuperset(pair):
                    updates.append(
                        f"{kind} broken / {b.units[pair[0]].callsign} + {b.units[pair[1]].callsign}"
                    )
        if c.actor in self.orders.jobs and not old[c.actor].routed:
            reason = self.orders.reasons.get(c.actor)
            if reason:
                updates.insert(
                    0,
                    f"{old[c.actor].callsign} / {self.orders.jobs[c.actor].job.title()} / {reason}",
                )
        if updates:
            self.notes.extend(updates)
            self.message = updates[-1]

    def order(self) -> list[int]:
        queue = self.b.order
        index = queue.index(self.b.actor)
        ids = queue[index:] + queue[:index]
        return [i for i in ids if self.b.units[i].on_field and self.shown(i)]

    def portraits(self) -> list[tuple[int, pg.Rect]]:
        order = self.order()
        if not order or self.b.over or not self.shown(self.b.actor):
            return []
        start = 1 + self.portrait_offset
        width = 82
        return [(order[0], CURRENT)] + [
            (i, pg.Rect(358 + n * width, 7, width - 5, 76))
            for n, i in enumerate(order[start : start + QUEUE_SIZE])
        ]

    def scroll_portraits(self, delta: int) -> None:
        limit = max(0, len(self.order()) - 1 - QUEUE_SIZE)
        self.portrait_offset = max(0, min(limit, self.portrait_offset + delta))

    def draw_queue(self, mouse: tuple[int, int]) -> None:
        b, s, text = self.b, self.screen, self.label
        if b.over:
            return
        text(f"ROUND  {b.round:02}", 20, 9, 22, GOLD, False, True)
        text(b.preset, 20, 36, 17, PAPER, False, True)
        state = (
            "Paused"
            if self.paused
            else "Enemy turn"
            if b.side[b.actor]
            else "Delegated"
            if self.automatic
            else "Your turn"
        )
        text(f"{state}   /   {self.speed}x", 20, 61, 15, DIM)
        pg.draw.line(s, (121, 92, 53), (214, 11), (214, 78))
        if not self.shown(b.actor):
            text("Outside vision", 555, 44, 19, GOLD, True)
            return
        order = self.order()
        limit = max(0, len(order) - 1 - QUEUE_SIZE)
        if limit:
            for n, box in enumerate(ARROWS):
                enabled = self.portrait_offset > 0 if n == 0 else self.portrait_offset < limit
                s.blit(leather(*box.size, enabled and box.collidepoint(mouse)), box)
                text(
                    "<" if n == 0 else ">", *box.center, 21, GOLD if enabled else (96, 89, 76), True
                )
        for n, (i, box) in enumerate(self.portraits()):
            f = b.units[i]
            col = (BLUE, RED)[b.side[i]]
            current = i == b.actor
            highlight = box.collidepoint(mouse) or i == self.inspect
            edge = GOLD if current else PAPER if highlight else (96, 77, 51)
            pg.draw.rect(s, (51, 41, 29) if current else (25, 23, 21), box, border_radius=5)
            pg.draw.rect(s, edge, box, 2 if current or highlight else 1, border_radius=5)
            size = 56 if current else 52
            pic = portrait(model(f), b.side[i], size)
            s.blit(pic, pic.get_rect(midtop=(box.centerx, box.y + 3)))
            text(f.callsign, box.centerx, box.bottom - 13, 14, GOLD if current else PAPER, True)
            pg.draw.rect(s, (67, 55, 46), (box.x + 5, box.bottom - 5, box.w - 10, 3))
            pg.draw.rect(s, col, (box.x + 5, box.bottom - 5, (box.w - 10) * f.hp // f.stats.hp, 3))
            if n and b.order.index(i) < b.order.index(order[n + self.portrait_offset - 1]):
                pg.draw.line(s, GOLD, (box.x - 3, 10), (box.x - 3, 78), 2)
            if box.collidepoint(mouse):
                self.queue_hint = f"{f.callsign}   /   {f.hp} HP   /   Initiative {f.initiative}   /   Morale {f.morale}   /   {self.order_label(i) if not b.side[i] else 'Enemy'}"

    def refresh(self) -> None:
        self.shade = None
        offset = self.world.get_offset()
        self.camera.clamp_ip(FULL.inflate(self.camera.w // 4, self.camera.h // 4))
        crop = self.backdrop.subsurface(self.camera.move(offset))
        pg.transform.smoothscale(crop, FIELD.size, self.board)

    def point(self, p: Cell) -> tuple[int, int]:
        return point(p, self.b.tiles, self.camera)

    def pick(self, pos: tuple[int, int]) -> Cell | None:
        if self.details and DETAILS.collidepoint(pos):
            return None
        return pick(pos, self.b.tiles, self.camera)

    def hexagon(self, p: Cell) -> list[tuple[int, int]]:
        return [project(q, self.camera) for q in terrain.hexagon(p, 0.93, self.b.tiles)]

    def focus(self, p: Cell) -> None:
        self.camera.center = terrain.point(p, self.b.tiles)
        self.refresh()

    def target(self, pos) -> int | None:
        for i, box in self.portraits():
            if box.collidepoint(pos):
                return i
        if not FIELD.collidepoint(pos) or (self.details and DETAILS.collidepoint(pos)):
            return None
        p = self.pick(pos)
        for i, f in enumerate(self.b.units):
            if self.shown(i) and f.on_field and f.pos == p:
                return i
        if self.mode != "move_mode":
            for i, f in enumerate(self.b.units):
                x, y = self.point(f.pos)
                if (
                    self.shown(i)
                    and f.on_field
                    and abs(x - pos[0]) <= 15 * self.zoom**0.76
                    and 0 <= y - pos[1] <= 32 * self.zoom**0.76
                ):
                    return i
        return None

    def show_orders(self) -> bool:
        return (
            self.test_controls
            and not self.b.over
            and self.mode != "move_mode"
            and self.inspect in self.b.living(0)
        )

    def assign(self, job: Job, target: int | None = None) -> None:
        b, i = self.b, self.inspect
        self.orders.assign(b, i, job, target)
        self.mode = ""
        self.spectator = all(k in self.auto for k in b.living(0))
        self.illuminate()
        self.portrait_offset = 0
        self.message = f"{b.units[i].callsign} / {self.order_label(i)}"
        self.notes.append(self.message)

    def order_label(self, i: int) -> str:
        order = self.orders.jobs.get(i)
        if not order:
            return "Autonomous" if i in self.auto else "Manual"
        if order.target is not None:
            return "Protect  /  " + self.b.units[order.target].callsign
        if order.anchor is not None:
            return f"Hold  /  {order.anchor}"
        return "Advance"

    @property
    def journal_lines(self) -> list[str]:
        return self.b.log if self.b.over else self.notes

    def input_event(self, e: pg.event.Event, pos: tuple[int, int]) -> str:
        if self.journal or self.offer_end or self.seed_input is not None:
            self.drag.origin = None
            return self.handle(e, pos)
        turn = (self.b.actor, len(self.b.commands), bool(self.delay), self.mode)
        click, delta = self.drag.route(e, pos, FIELD, turn)
        if delta:
            self.camera.move_ip(
                round(delta.x * self.camera.w / FIELD.w), round(delta.y * self.camera.h / FIELD.h)
            )
            self.refresh()
            return ""
        if e.type in (pg.MOUSEBUTTONUP, pg.MOUSEBUTTONDOWN) and e.button == 1:
            if not click:
                return ""
            e = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos)
        return self.handle(e, pos)

    def handle(self, e: pg.event.Event, pos: tuple[int, int]) -> str:
        b = self.b
        key = e.key if e.type == pg.KEYDOWN else None
        click = e.type == pg.MOUSEBUTTONDOWN and e.button == 1
        if e.type == pg.QUIT:
            return "quit"
        if click and SKIRMISH_MENU.collidepoint(pos):
            return "pause"
        if self.offer_end:
            if key == pg.K_RETURN or click and END_BUTTON.collidepoint(pos):
                self.before = deepcopy(b.units)
                b.play(Command(b.actor, "end_battle"))
                self.segments = []
                self.route = []
                self.contact = 0
                self.attack_visible = False
                self.audio.pending.clear()
                self.delay = self.duration = 1.15
                self.paths.clear()
                self.orders.reconcile(b)
                self.illuminate()
                self.mode = ""
            elif key == pg.K_ESCAPE or click and PURSUE_BUTTON.collidepoint(pos):
                self.pursuing = True
                self.message = "Pursuit continues."
            return ""
        if self.seed_input is not None:
            if key == pg.K_ESCAPE:
                self.seed_input = None
            elif key == pg.K_BACKSPACE:
                self.seed_input = self.seed_input[:-1]
            elif key == pg.K_RETURN and self.seed_input:
                return "seed"
            elif key and pg.K_0 <= key <= pg.K_9 and len(self.seed_input) < 9:
                self.seed_input += str(key - pg.K_0)
            return ""
        if self.campaign and key in (pg.K_b, pg.K_n, pg.K_r):
            return ""
        if key == pg.K_b:
            self.seed_input = ""
            return ""
        if key == pg.K_TAB:
            return "back"
        if key == pg.K_ESCAPE:
            if self.details:
                self.details = False
                return ""
            if self.mode == "protect":
                self.mode = ""
                self.message = "Order cancelled"
                return ""
            return "pause"
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 3:
            self.mode = ""
            self.details = False
            self.journal = False
            self.message = "Selection cleared"
            return ""
        if key == pg.K_l:
            self.journal = not self.journal
            self.scroll = 0
            return ""
        if self.journal:
            if e.type == pg.MOUSEWHEEL:
                self.scroll = max(0, min(len(self.journal_lines) - 18, self.scroll + e.y * 3))
            return ""
        spear = b.active.weapon == "Spear"
        if not b.over:
            scroll = 0
            if action_bar.TRAY.collidepoint(pos) and e.type == pg.MOUSEWHEEL:
                scroll = -e.y
            if key == pg.K_PAGEUP or click and action_bar.PREV.collidepoint(pos):
                scroll = -1
            if key == pg.K_PAGEDOWN or click and action_bar.NEXT.collidepoint(pos):
                scroll = 1
            if scroll:
                limit = max(0, len(action_bar.cards(spear, b.tactics)) - action_bar.VISIBLE)
                self.skill_offset = max(0, min(limit, self.skill_offset + scroll))
                return ""
            if click and (
                INFO.collidepoint(pos)
                or action_bar.at(pos, spear, self.skill_offset, b.tactics) == "inspect"
            ):
                self.details = not self.details
                return ""
            if click and PAUSE.collidepoint(pos):
                key = pg.K_p
            if click and SPEED.collidepoint(pos):
                key = pg.K_f
            if self.details and DETAILS.collidepoint(pos) and (click or e.type == pg.MOUSEWHEEL):
                if click:
                    self.details = False
                return ""
            if click and FIELD.collidepoint(pos):
                self.details = False
        if click and self.show_orders():
            for job, box in ORDER_BUTTONS.items():
                if box.collidepoint(pos):
                    self.details = False
                    if job == "protect":
                        if len(b.living(0)) < 2:
                            self.message = "No other ally to protect"
                        else:
                            self.mode = "protect"
                            self.message = "Select a teammate on the field or in the queue"
                    elif job != "auto" or self.inspect in self.orders.jobs:
                        self.assign(job)
                    return ""
        if self.mode == "protect" and click:
            ally = self.target(pos)
            if ally in b.living(0) and ally != self.inspect:
                self.assign("protect", ally)
                return ""
            if not any(box.collidepoint(pos) for box in ARROWS):
                self.message = "Choose a different living ally"
                return ""
        if pos[1] < 90 and pos[0] < 888 and not b.over:
            if e.type == pg.MOUSEWHEEL:
                self.scroll_portraits(-e.y)
                return ""
            if click:
                for n, box in enumerate(ARROWS):
                    if box.collidepoint(pos):
                        self.scroll_portraits(1 if n else -1)
                        return ""
                unit = self.target(pos)
                if unit is not None:
                    self.inspect = unit
                    self.details = unit != b.actor
                    self.mode = ""
                    if unit == b.actor:
                        self.portrait_offset = 0
                    self.focus(b.units[unit].pos)
                    self.message = (
                        f"{b.active.callsign} acts now.   /   Inspecting {b.units[unit].callsign}"
                    )
                return ""
        if e.type == pg.MOUSEWHEEL and FIELD.collidepoint(pos):
            anchor = pg.Vector2((pos[0] - FIELD.x) / FIELD.w, (pos[1] - FIELD.y) / FIELD.h)
            old = self.camera.copy()
            self.zoom = min(2.6, max(1.0, self.zoom * 1.22**e.y))
            self.camera.size = round(FULL.w / self.zoom), round(FULL.h / self.zoom)
            self.camera.x += round((old.w - self.camera.w) * anchor.x)
            self.camera.y += round((old.h - self.camera.h) * anchor.y)
            self.refresh()
        if e.type == pg.MOUSEMOTION and e.buttons[1]:
            self.camera.move_ip(
                round(-e.rel[0] * self.camera.w / FIELD.w),
                round(-e.rel[1] * self.camera.h / FIELD.h),
            )
            self.refresh()
        if key == pg.K_HOME:
            self.zoom = 1.0
            self.camera = FULL.copy()
            self.refresh()
        if key == pg.K_c and self.shown(b.actor):
            self.focus(b.active.pos)
        if key == pg.K_r:
            return "restart"
        if key == pg.K_n:
            return "next"
        if key == pg.K_p:
            self.paused = not self.paused
        if key == pg.K_f:
            self.speed = {1: 2, 2: 4, 4: 1}[self.speed]
        if key == pg.K_m:
            self.muted = not self.muted
        if b.over:
            return ""
        if self.test_controls and key == pg.K_v:
            allies = b.living(0)
            manual = all(i in self.auto for i in allies)
            for i in allies:
                if manual or i not in self.auto:
                    self.orders.assign(b, i, "manual" if manual else "auto")
            self.spectator = not manual
            self.illuminate()
            self.message = "Spectating" if self.spectator else "Company view"
            self.portrait_offset = 0
            self.mode = ""
            return ""
        if self.test_controls and key == pg.K_d and self.inspect in b.living(0):
            self.assign("manual" if self.inspect in self.auto else "auto")
            return ""
        if self.mode == "protect":
            return ""
        if b.tactics and not (self.paused or self.automatic or self.delay):
            if key == pg.K_q or (
                click and action_bar.at(pos, spear, self.skill_offset, True) == "pivot"
            ):
                self.details = False
                self.mode = "" if self.mode == "pivot" or b.active.wall else "pivot"
                self.message = (
                    "Braced / cannot turn"
                    if b.active.wall
                    else "Choose facing"
                    if self.mode
                    else "Cancelled"
                )
                return ""
            if self.mode == "pivot":
                cell = self.pick(pos) if click else None
                if cell and cell != b.active.pos:
                    index = tactics.direction(b.active.pos, cell)
                elif key and pg.K_1 <= key <= pg.K_6:
                    index = key - pg.K_1
                else:
                    return ""
                if index != b.active.facing:
                    self.issue(Command(b.actor, "pivot", cell=tactics.ring(b.active.pos)[index]))
                else:
                    self.mode = ""
                    self.message = "Already facing that way"
                return ""
        target = self.target(pos) if click else None
        if target is not None and (not self.mode or target not in b.enemies or pos[1] < 90):
            self.inspect = target
            self.details = target != b.actor
            self.mode = ""
            return ""
        if self.delay or self.paused or self.automatic:
            return ""
        action = self.settings.action(key) or (
            action_bar.at(pos, spear, self.skill_offset, b.tactics) if click else None
        )
        if action:
            self.details = False
            keys = action_bar.cards(spear, b.tactics)
            if action in keys:
                idx = keys.index(action)
                self.skill_offset = max(idx - action_bar.VISIBLE + 1, min(self.skill_offset, idx))
        if action in ("guard", "wait", "wall", "rest"):
            if reason := b.active.stamina_block(action):
                self.message = reason
                return ""
            if action == "wall" and (reason := b.pair(b.enemies[0]).wall_block()):
                self.message = reason
            else:
                self.issue(Command(b.actor, action))
        elif action:
            if reason := b.active.stamina_block(action):
                self.message = reason
                self.mode = ""
                return ""
            self.mode = "" if action == self.mode else action
            self.message = "Select a highlighted hex or enemy. Right-click cancels."
            if self.mode == "move_mode" and len(self.paths) < 2:
                self.message = "Pinned until next activation" if b.pinned else "No reachable tiles"
            if self.mode in ("strike", "skill") and not any(
                b.allowed(j, self.mode == "skill") for j in b.enemies
            ):
                self.message = (
                    "No clear target in skill range"
                    if self.mode == "skill"
                    else "Needs 4 AP or a target in reach"
                )
        elif click and self.mode == "move_mode" and self.pick(pos) in self.paths:
            self.issue(Command(b.actor, "move", cell=self.pick(pos)))
        elif click and target in b.enemies and self.mode in ("strike", "skill"):
            self.issue(Command(b.actor, self.mode, target))
        elif click and target is not None:
            self.inspect = target
            self.details = target != b.actor
            self.mode = ""
        return ""

    def update(self, dt: float) -> None:
        if self.paused or self.journal or self.seed_input is not None or self.mode == "protect":
            return
        self.turn_time += dt
        self.breath_time += dt * self.speed
        if self.delay:
            self.delay = max(0, self.delay - dt * self.speed)
            self.audio.advance(self.duration - self.delay, self.muted, dt)
        elif not self.b.over and self.automatic and not self.offer_end:
            while not self.b.over and self.automatic and not self.offer_end:
                self.issue(self.orders.choose(self.b))
                if WEB or self.delay or self.shown(self.b.actor):
                    break

    def fence_marker(self, origin: Cell, target: Cell) -> pg.Vector2:
        a, b = edge(ray(origin, target)[-2], target)
        centre = pg.Vector2(self.point(a)).lerp(self.point(b), 0.5)
        scale = FIELD.w / self.camera.w
        centre.y -= 12 * scale
        span = pg.Vector2(0, 20) if a[1] == b[1] else pg.Vector2(27, -10 if b[1] > a[1] else 10)
        for colour, width in ((INK, 6), (GOLD, 3)):
            pg.draw.line(self.screen, colour, centre - span * scale, centre + span * scale, width)
        return centre

    def cover_markers(self, special: bool) -> None:
        b, s = self.b, self.screen
        for j in b.known(b.side[b.actor]):
            target = b.units[j].pos
            x, y = self.point(target)
            y -= round(42 * self.zoom**0.76)
            if not b.clear_attack(j):
                pg.draw.circle(s, INK, (x, y), 11)
                pg.draw.line(s, PAPER, (x - 6, y + 6), (x + 5, y - 5), 2)
                pg.draw.polygon(s, PAPER, [(x + 6, y - 6), (x + 5, y), (x, y - 5)])
                pg.draw.line(s, RED, (x - 6, y - 6), (x + 6, y + 6), 3)
                continue
            if not b.allowed(j, special):
                continue
            cover = b.tiles.cover(b.active.pos, target)
            if not cover.penalty:
                continue
            fence = cover.source == "Fence"
            if fence:
                self.fence_marker(b.active.pos, target)
            pg.draw.rect(s, INK, (x - 26, y - 11, 52, 22), border_radius=5)
            shield = [
                (x - 21, y - 6),
                (x - 9, y - 6),
                (x - 9, y + 2),
                (x - 15, y + 7),
                (x - 21, y + 2),
            ]
            pg.draw.polygon(s, GOLD, shield)
            if fence:
                pg.draw.polygon(
                    s, INK, [(x - 15, y - 5), (x - 10, y - 5), (x - 10, y + 1), (x - 15, y + 5)]
                )
            self.label(f"-{cover.penalty}", x + 8, y, 14, GOLD, True)

    def arrow_impact(self, phase: float, command: Command) -> None:
        b, s = self.b, self.screen
        cover = b.interception
        if (
            not cover
            or command.target is None
            or not self.shown(command.actor)
            or not self.shown(command.target)
        ):
            return
        origin = self.before[command.actor].pos
        target = self.before[command.target].pos
        start = pg.Vector2(self.point(origin)) - pg.Vector2(0, 19 * self.zoom)
        dest = (
            self.fence_marker(origin, target)
            if cover.source == "Fence"
            else pg.Vector2(self.point(target)) - pg.Vector2(0, 6)
        )
        if phase < self.contact:
            return
        tip = dest
        direction = (dest - start).normalize()
        pg.draw.line(s, INK, tip - direction * 19, tip, 5)
        pg.draw.line(s, PAPER, tip - direction * 19, tip, 2)
        t = (phase - self.contact) / (1 - self.contact)
        for angle in range(0, 360, 60):
            v = direction.rotate(angle)
            pg.draw.line(s, GOLD, dest + v * (3 + 13 * t), dest + v * (10 + 6 * t), 2)
        self.label("COVER", dest.x, dest.y - 27 - 14 * t, 15, GOLD, True)

    def draw(self, mouse: tuple[int, int]) -> None:
        s, b, text = self.screen, self.b, self.label
        s.fill(INK)
        s.blit(self.board, FIELD)
        s.set_clip(FIELD)
        if len(self.light) < len(b.tiles) and not b.over:
            if self.shade is None:
                self.shade = pg.Surface(s.get_size(), pg.SRCALPHA)
                for p in b.tiles.keys() - self.light:
                    pg.draw.polygon(
                        self.shade,
                        (8, 14, 24, 133),
                        [project(q, self.camera) for q in terrain.hexagon(p, 1.04, b.tiles)],
                    )
            s.blit(self.shade, (0, 0))
        phase = 1 - self.delay / self.duration if self.duration else 1
        attack = b.commands[-1] if self.delay and self.attack_visible else None
        segment, progress = (
            sample(self.segments, phase * self.duration)
            if self.delay and self.segments
            else (None, 0.0)
        )
        counter = segment.source if segment else None
        mover = b.commands[-1].actor if segment else None
        reaction = max(0.0, (phase - self.contact) / (1 - self.contact))
        hover = self.target(mouse)
        cell = self.pick(mouse)
        special = self.mode == "skill"
        ready = not (self.paused or self.delay or self.automatic or b.over)
        hint = (
            f"{b.active.callsign} is routed and will try to leave the battlefield."
            if b.active.routed
            else self.message
        )
        if counter is not None:
            kind = "Spearwall" if segment.wall else "Opportunity attack"
            hint = f"{self.before[counter].callsign} / {kind}"
        if attack and phase < self.contact:
            striker = self.before[attack.actor]
            hint = striker.skill.name if attack.action == "skill" else striker.weapon
        plan = None
        if (
            ready
            and self.mode == "move_mode"
            and not (self.journal or self.offer_end or self.seed_input is not None)
        ):
            for p in self.paths:
                pg.draw.polygon(s, (110, 181, 174), self.hexagon(p), 1)
            for p in wall_zones(b):
                pg.draw.polygon(s, RED, self.hexagon(p), 3)
            if path := self.paths.get(cell):
                plan = preview(b, path)
                stop = path[plan.steps - 1] if plan.steps else b.active.pos
                previous = pg.Vector2(self.point(b.active.pos))
                for n, q in enumerate(path):
                    dest = pg.Vector2(self.point(q))
                    for fraction in (0.25, 0.5, 0.75):
                        pg.draw.circle(
                            s, PAPER if n < plan.steps else INK, previous.lerp(dest, fraction), 2
                        )
                    previous = dest
                    pg.draw.circle(
                        s,
                        PAPER if n < plan.steps else INK,
                        self.point(q),
                        4 if n < plan.steps else 3,
                    )
                pg.draw.polygon(s, RED if plan.wall is not None else GOLD, self.hexagon(stop), 4)
        if not plan and cell and isinstance(b.tiles, Board) and ready:
            if b.tiles[cell] == "Rock":
                hint = b.tiles.describe(cell) + "   /   Impassable"
            elif cell != b.active.pos and cell in self.paths:
                hint = f"{b.tiles.describe(cell)}   /   {cost(b.active.pos, self.paths[cell], b.tiles)} AP"
            if hover is None and not self.mode:
                hint += (
                    "   /   In sight"
                    if cell in b.tiles.sight(b.active.pos, vision(b.active))
                    else "   /   Outside personal sight"
                )
        if (
            ready
            and cell in self.paths
            and self.paths[cell]
            and not plan
            and isinstance(b.tiles, Board)
        ):
            hint += f"  /  {exertion(b.active.pos, self.paths[cell], b.tiles)} STA"
        if plan:
            travelled = path[: plan.steps]
            terrain_name = b.tiles.describe(stop) if isinstance(b.tiles, Board) else b.tiles[stop]
            hint = f"{terrain_name}    /    {cost(b.active.pos, travelled, b.tiles)} AP    /    {b.active.stamina - plan.stamina} STA"
            if plan.wall is not None:
                hint += "    /    To first Spearwall only"
        if b.tactics and ready and self.mode == "pivot":
            arc = (
                tactics.direction(b.active.pos, cell)
                if cell and cell != b.active.pos
                else b.active.facing
            )
            hint = f"Turn {tactics.DIRECTIONS[arc]}   /   1 AP   /   Click a direction or press 1 E  2 SE  3 SW  4 W  5 NW  6 NE"
        if plan and plan.opportunity:
            risks = [(plan.steps + 1, k) for k in plan.opportunity]
            n, k = risks[0]
            hint += (
                f"   /   Opportunity on step {n} from {b.units[k].callsign} (+{len(risks) - 1})"
                if len(risks) > 1
                else f"   /   Opportunity on step {n} from {b.units[k].callsign}"
            )
            for step, reactor in risks:
                pg.draw.polygon(s, RED, self.hexagon(b.units[reactor].pos), 3)
                boundary = self.hexagon(path[step - 1])
                stamp = pg.Surface((210, 210), pg.SRCALPHA)
                centre = pg.Vector2(self.point(path[step - 1]))
                origin = centre - pg.Vector2(105, 105)
                pg.draw.polygon(
                    stamp, (189, 52, 32, 85), [pg.Vector2(q) - origin for q in boundary]
                )
                stripes = pg.Surface(stamp.get_size(), pg.SRCALPHA)
                stripes.fill((255, 255, 255, 55))
                for dx in range(0, 420, 9):
                    pg.draw.line(stripes, (255, 255, 255, 255), (dx, 0), (dx - 210, 210), 3)
                stamp.blit(stripes, (0, 0), special_flags=pg.BLEND_RGBA_MULT)
                s.blit(stamp, origin)
                pg.draw.polygon(s, RED, boundary, 2)
        if self.mode == "protect":
            hint = "Choose an ally on the field or in the turn queue    /    Right-click to cancel"
            for k in b.living(0):
                if k != self.inspect:
                    pg.draw.polygon(s, BLUE, self.hexagon(b.units[k].pos), 3)
        elif not self.mode and not self.delay and not b.over:
            order = self.orders.jobs.get(self.inspect)
            if order and not b.units[self.inspect].routed:
                post = b.units[order.target].pos if order.target is not None else order.anchor
                if post is not None:
                    pg.draw.polygon(s, GOLD, self.hexagon(post), 3)
                    x, y = self.point(post)
                    badge = pg.Rect(0, 0, 76 if order.target is not None else 52, 19)
                    badge.center = (x, y - 42 * self.zoom**0.76)
                    badge.clamp_ip(FIELD)
                    pg.draw.rect(s, INK, badge, border_radius=4)
                    text(
                        "PROTECT" if order.target is not None else "HOLD",
                        *badge.center,
                        14,
                        GOLD,
                        True,
                    )
        if cell:
            pg.draw.polygon(s, PAPER, self.hexagon(cell), 1)
        s.set_clip(None)
        s.blit(leather(1280, 90), (0, 0))
        self.queue_hint = ""
        self.draw_queue(mouse)
        s.set_clip(FIELD)
        scale = self.zoom**0.76
        if b.tactics and not self.delay:
            visible = {k for k in range(len(b.units)) if self.shown(k)}
            for (left, right), kind in tactics.links(b, visible).items():
                start = pg.Vector2(self.point(b.units[left].pos)) + pg.Vector2(0, 19 * scale)
                end = pg.Vector2(self.point(b.units[right].pos)) + pg.Vector2(0, 19 * scale)
                pg.draw.line(s, INK, start, end, 7)
                pg.draw.line(s, GOLD if kind == "Spear Line" else BLUE, start, end, 4)
        for i in sorted(
            range(len(b.units)),
            key=lambda k: (
                bool((attack and k == attack.actor) or k == counter),
                bool(b.units[k].hp),
                b.units[k].pos[1],
            ),
        ):
            f = b.units[i]
            # A fatal departure can remove the mover's vision immediately. Replay
            # only the previously visible striker, and only during its own swing.
            if not self.shown(i):
                if i != counter:
                    continue
                f = self.before[i]
            old = self.before[i]
            if f.lost and (old.lost or not self.delay):
                continue
            x, y = self.point(f.pos)
            ox, oy = self.point(old.pos)
            x, y = round(ox + (x - ox) * phase), round(oy + (y - oy) * phase)
            if i == mover:
                x, y = pg.Vector2(self.point(segment.start)).lerp(self.point(segment.end), progress)
                x, y = round(x), round(y)
                f = mover_pose(old, self.segments, segment, progress)
                if segment.hit and progress >= segment.contact:
                    recoil = (progress - segment.contact) / (1 - segment.contact)
                    away = pg.Vector2(x, y) - self.point(self.before[counter].pos)
                    if away.length_squared():
                        x, y = pg.Vector2(x, y) + away.normalize() * (7 * scale * sin(pi * recoil))
                        x, y = round(x), round(y)
            elif self.delay and b.commands[-1].actor == i and len(self.route) > 1:
                t = phase * (len(self.route) - 1)
                k = min(int(t), len(self.route) - 2)
                x, y = pg.Vector2(self.point(self.route[k])).lerp(
                    self.point(self.route[k + 1]), t - k
                )
                x, y = round(x), round(y)
            action = b.commands[-1].action if self.delay and i == b.commands[-1].actor else ""
            facing = f.facing
            if action == "pivot" and b.tactics:
                turn = (facing - old.facing + 3) % 6 - 3
                facing = old.facing + turn * phase * phase * (3 - 2 * phase)
            if action in ("rest", "wait") and phase > 0.2:
                gain = f.stamina - old.stamina
                label = action.upper() + (f" +{gain} STA" if gain > 0 else "")
                text(label, x, y - (40 + 14 * phase) * scale, 14, PAPER, True)
            victim = attack is not None and i == attack.target
            if victim and phase < self.contact:
                f = old
            fall = reaction if victim else phase
            if i == mover:
                fall = max(0, (progress - segment.contact) / (1 - segment.contact))
            dying = old.hp and not f.hp and fall < 1
            if victim and b.last_impact and reaction:
                away = pg.Vector2(x, y) - self.point(self.before[attack.actor].pos)
                if away.length_squared():
                    x, y = pg.Vector2(x, y) + away.normalize() * (7 * scale * sin(pi * reaction))
                    x, y = round(x), round(y)
            if f.hp:
                col = (BLUE, RED)[b.side[i]]
                if i == b.actor:
                    pg.draw.polygon(
                        s, GOLD, self.hexagon(segment.start if i == mover else f.pos), 3
                    )
                elif i == self.inspect or i == hover:
                    pg.draw.polygon(s, PAPER, self.hexagon(f.pos), 2)
                if ready and self.mode in ("strike", "skill") and b.allowed(i, special):
                    pg.draw.polygon(s, RED, self.hexagon(f.pos), 3)
            if i == counter and not segment.wall:
                scaled_attack(
                    s,
                    b.side[i],
                    old,
                    pg.Vector2(x, y),
                    pg.Vector2(self.point(segment.end)),
                    progress,
                    False,
                    segment.hit,
                    scale,
                )
            elif attack and i == attack.actor:
                goal = pg.Vector2(self.point(self.before[attack.target].pos))
                if b.interception:
                    if b.interception.source == "Fence":
                        goal = self.fence_marker(old.pos, self.before[attack.target].pos)
                    else:
                        goal.y -= 6
                    goal.y += 38 * scale * 49 / 96
                scaled_attack(
                    s,
                    b.side[i],
                    old,
                    pg.Vector2(x, y),
                    goal,
                    phase,
                    attack.action == "skill",
                    bool(b.last_impact or b.interception),
                    scale,
                )
            else:
                heading = pg.Vector2(1, 0).rotate(60 * facing) if b.tactics else None
                pose, at = "", phase
                if action in ("rest", "wait", "guard", "wall"):
                    pose = "slump" if action == "rest" and old.fatigue.ap <= 6 else action
                if i == mover and segment.start != segment.end:
                    heading = pg.Vector2(self.point(segment.end)) - self.point(segment.start)
                    pose = gait(old, len(self.route) - 1)
                elif action == "move" and i != mover and len(self.route) > 1:
                    heading = pg.Vector2(self.point(self.route[k + 1])) - self.point(self.route[k])
                    pose = gait(old, len(self.route) - 1)
                if victim and not b.interception:
                    heading = pg.Vector2(self.point(self.before[attack.actor].pos)) - (x, y)
                    ranged = self.before[attack.actor].weapon == "Bow"
                    pose = defence(old, b.last_impact, ranged)
                    at = (phase - self.contact) / (1 - self.contact)
                elif i == mover and counter is not None:
                    heading = pg.Vector2(self.point(self.before[counter].pos)) - (x, y)
                    pose = defence(old, segment.impact, False)
                    at = (progress - segment.contact) / (1 - segment.contact)
                if dying:
                    pose, at = "fall", fall
                elif f.lost and old.routed and not f.allowed_to_flee:
                    pose, at = "panic", phase
                elif f.lost and f.allowed_to_flee:
                    pose, at = "yield", phase
                elif (
                    f.hp
                    and self.delay
                    and at >= 0
                    and (
                        (f.dismembered and not old.dismembered)
                        or (f.bleeding > old.bleeding and at > 0.4)
                    )
                ):
                    pose = "injury"
                if pose in ("walk", "run", "panic", "limp") and self.delay:
                    # Keep strides tied to the playback clock, including at 4x speed.
                    clock = phase * self.duration
                else:
                    clock = self.breath_time
                draw_pose(
                    s,
                    b.side[i],
                    f,
                    old,
                    pg.Vector2(x, y),
                    heading,
                    clock,
                    pose,
                    at,
                    scale=scale * 49 / (174 if f.boss else 96),
                    hide_weapon=i == counter and segment.wall,
                    turn_time=self.turn_time
                    if i == b.actor and not (self.delay or b.over)
                    else None,
                )
            if i == counter and segment.wall:
                ratio = scale * 49 / 96
                layer = pg.Surface((360, 360), pg.SRCALPHA)
                centre = pg.Vector2(180, 180)
                goal = centre + (pg.Vector2(self.point(segment.end)) - (x, y)) / ratio
                spearwall_thrust(
                    layer,
                    centre,
                    goal - (0, 38),
                    (progress - segment.contact) * segment.seconds,
                    segment.hit,
                )
                size = round(360 * ratio)
                s.blit(
                    pg.transform.smoothscale(layer, (size, size)), (x - size // 2, y - size // 2)
                )
            if f.on_field and b.tactics:
                choosing = i == b.actor and self.mode == "pivot" and ready
                if choosing and cell and cell != f.pos:
                    facing = tactics.direction(f.pos, cell)
                d = pg.Vector2(1, 0).rotate(60 * facing)
                d.y *= 0.72
                tip = pg.Vector2(x, y) + d * 23 * scale
                points = [tip, tip - d.rotate(32) * 11 * scale, tip - d.rotate(-32) * 11 * scale]
                pg.draw.polygon(s, GOLD if choosing else (BLUE, RED)[b.side[i]], points)
                pg.draw.polygon(s, INK, points, 1)
            if f.routed:
                text("ROUTED", x, y - 38, 13, PAPER, True)
            if f.on_field:
                pg.draw.rect(s, INK, (x - 17, y + 9, 34, 5))
                pg.draw.rect(s, col, (x - 16, y + 10, 32 * f.hp // f.stats.hp, 3))
                if i == b.actor or i == self.inspect or i == hover:
                    action_bar.stamina_bar(s, f, x - 16, y + 15, 32)
        if (
            ready
            and self.mode in ("strike", "skill")
            and b.active.weapon == "Bow"
            and isinstance(b.tiles, Board)
        ):
            self.cover_markers(special)
        if plan:
            self.incoming_arrows(stop, plan)
        if self.delay:
            if attack:
                self.arrow_impact(phase, attack)
            for i, f in enumerate(b.units):
                if not self.shown(i):
                    continue
                loss = self.before[i].hp - f.hp
                x, y = self.point(f.pos)
                if i == mover:
                    if counter is not None and progress >= segment.contact:
                        x, y = self.point(segment.end)
                        outcome = segment.outcome
                        if segment.impact and (segment.impact.wear or segment.impact.shield):
                            t = (progress - segment.contact) / (1 - segment.contact)
                            if t < 0.5:
                                centre = pg.Vector2(x, y - 21 * scale)
                                for angle in range(0, 360, 45):
                                    d = pg.Vector2(1, 0).rotate(angle)
                                    a = centre + d * (5 + 40 * t) * scale
                                    pg.draw.line(s, GOLD, a, a + d * 6 * scale, 2)
                        text(outcome, x, y - 46 * scale - 10 * progress, 17, PAPER, True)
                    continue
                if attack and i == attack.target:
                    if phase < self.contact or b.interception:
                        continue
                    impact = b.last_impact
                    label = "MISS" if not impact else "BLOCK" if impact.shield else "0 HP"
                    if loss:
                        label = ("BLOCK " if impact and impact.shield else "") + f"-{loss} HP"
                    text(label, x, y - 44 * scale - int(reaction * 22), 17, PAPER, True)
                    if impact and reaction > 0.2:
                        effects = []
                        if impact.shield and not f.shield:
                            effects.append("Shield broken")
                        if impact.wear and not f.armour:
                            effects.append("Armour broken")
                        if f.bleeding > self.before[i].bleeding:
                            effects.append("Bleeding")
                        if f.dismembered and not self.before[i].dismembered:
                            effects.append("Arm lost")
                        if f.staggered and not self.before[i].staggered:
                            effects.append("Stagger")
                        if effects:
                            text(" / ".join(effects), x, y - 38 * scale, 14, GOLD, True)
                    if impact and (impact.wear or impact.shield) and reaction < 0.55:
                        centre = pg.Vector2(x, y - 21 * scale)
                        for angle in range(0, 360, 45):
                            ray_dir = pg.Vector2(1, 0).rotate(angle)
                            a = centre + ray_dir * (5 + 40 * reaction) * scale
                            pg.draw.line(s, GOLD, a, a + ray_dir * 6 * scale, 2)
                elif loss:
                    text(f"-{loss} HP", x, y - 35 - int(phase * 18), 17, PAPER, True)
        s.set_clip(None)
        if not b.over:
            self.toolbar(mouse)
            if self.details:
                s.set_clip(DETAILS)
                self.sidebar(cell, plan)
                s.set_clip(None)
            elif plan:
                threats = plan.opportunity
                warning = bool(threats or plan.wall is not None)
                box = self.move_callout(path[plan.steps] if threats else stop)
                s.blit(leather(*box.size), box)
                title = "Held by enemy" if threats else "Spearwall" if warning else "Move"
                text(
                    title,
                    box.centerx,
                    box.y + 16,
                    17,
                    (255, 145, 105) if warning else GOLD,
                    True,
                    True,
                )
                text(
                    "Strike stops movement" if threats else f"{cost(b.active.pos, travelled, b.tiles)} AP   /   {plan.stamina} STA left",
                    box.centerx,
                    box.y + 37,
                    15,
                    PAPER,
                    True,
                )
            if not self.shown(b.actor):
                s.blit(leather(1280, 156), (0, 564))
                text("Enemy moving outside vision", 640, 640, 22, GOLD, True, True)
        if not b.over and self.shown(b.actor):
            targets = b.known(b.side[b.actor])
            j = (
                hover
                if hover in b.enemies
                else next(
                    (k for k in b.enemies if b.allowed(k, special)), (targets or b.enemies)[0]
                )
            )
            g = b.pair(j)
            if hover in targets and self.mode in ("strike", "skill"):
                shot = b.forecast(b.active, b.units[j], skill=special)
                hint = (
                    f"{b.units[j].callsign}  /  {b.active.skill.ap if special else 4} AP  /  {b.active.effort(self.mode)} STA  /  "
                    + (
                        ((shot.approach.label() + "  /  ") if b.tactics else "") + shot.summary()
                        if b.allowed(j, special)
                        else "Line blocked or beyond vision"
                        if not b.clear_attack(j)
                        else g.skill_block()
                        if special
                        else "Out of reach or insufficient AP"
                    )
                )
            rows = action_bar.entries(g, len(self.paths) > 1)
            for idx in (1, 2):
                candidate = next((k for k in targets if b.allowed(k, idx == 2)), None)
                if candidate is not None:
                    rows[idx] = action_bar.entries(b.pair(candidate), True)[idx]
                    if idx == 2:
                        g = b.pair(candidate)
                if not targets or not any(b.clear_attack(k) for k in targets):
                    rows[idx] = (
                        *rows[idx][:2],
                        "No clear target",
                        "Move to gain a clear line of sight.",
                    )
            if b.pinned:
                rows[0] = ("Move", "Pinned", "Pinned until next activation", "Other actions remain available.")
            elif isinstance(b.tiles, Board):
                rows[0] = (rows[0][0], "1-8 AP", *rows[0][2:])
            action_bar.draw(
                s,
                text,
                g,
                mouse,
                ready,
                self.queue_hint or hint,
                mode=self.mode,
                offset=self.skill_offset,
                tactics=b.tactics,
                side=b.side[b.actor],
                rows=rows,
                settings=self.settings,
            )
        elif b.over and not self.delay:
            self.report()
        if self.journal:
            pg.draw.rect(s, INK, (90, 75, 1100, 570))
            text("BATTLE LOG    /    Wheel to scroll    /    L to close", 115, 89, 19, GOLD)
            stop = len(self.journal_lines) - self.scroll
            for n, line in enumerate(self.journal_lines[max(0, stop - 18) : stop]):
                text(line, 115, 132 + n * 27, 15)

        if self.seed_input is not None:
            pg.draw.rect(s, INK, (335, 287, 610, 120))
            pg.draw.rect(s, GOLD, (335, 287, 610, 120), 2)
            text("Map seed    /    Enter to start    /    Esc to cancel", 640, 320, 19, GOLD, True)
            text(self.seed_input + "_", 640, 366, 24, PAPER, True)

        if self.offer_end:
            veil = pg.Surface(s.get_size(), pg.SRCALPHA)
            veil.fill((5, 8, 10, 158))
            s.blit(veil, (0, 0))
            panel = pg.Rect(302, 222, 676, 264)
            pg.draw.rect(s, INK, panel, border_radius=9)
            pg.draw.rect(s, GOLD, panel, 2, border_radius=9)
            text("The enemy is routing", 640, 267, 30, GOLD, True, True)
            text(
                f"All remaining enemies are at least {DISENGAGE_DISTANCE} hexes from your company.",
                640,
                317,
                18,
                PAPER,
                True,
            )
            text(
                "Claim victory and let them escape, or continue the pursuit.",
                640,
                350,
                17,
                DIM,
                True,
            )
            for box, label, primary in [
                (END_BUTTON, "End battle   [Enter]", True),
                (PURSUE_BUTTON, "Pursue   [Esc]", False),
            ]:
                accent = PAPER if box.collidepoint(mouse) else GOLD
                pg.draw.rect(s, accent, box, 0 if primary else 1, border_radius=5)
                text(label, *box.center, 18, INK if primary else accent, True)

        menu_icon(s, SKIRMISH_MENU, mouse)

    def move_callout(self, stop: Cell) -> pg.Rect:
        """Prefer a clear spot beside the destination, away from visible fighters."""
        x, y = self.point(stop)
        bounds = FIELD.inflate(-12, -12)
        gap = round(34 * self.zoom)
        candidates = [
            pg.Rect(x + dx, y + dy, 220, 56).clamp(bounds)
            for dx, dy in ((gap, -28), (-gap - 220, -28), (-110, -91), (-110, 35))
        ]
        obstacles = [pg.Rect(x - gap, y - 25, 2 * gap, 50)]
        for i, unit in enumerate(self.b.units):
            if unit.on_field and self.shown(i):
                body = pg.Rect(0, 0, round(48 * self.zoom), round(58 * self.zoom))
                body.midbottom = self.point(unit.pos)
                obstacles.append(body.inflate(6, 16))
        return min(
            candidates,
            key=lambda rect: (rect.collidepoint(x, y), len(rect.collidelistall(obstacles))),
        )

    def incoming_arrows(self, stop: Cell, plan: MovePreview) -> None:
        end = pg.Vector2(self.point(stop))
        for k, cover in plan.shots.items():
            start = pg.Vector2(self.point(self.b.units[k].pos))
            delta = end - start
            if not delta.length_squared():
                continue
            d = delta.normalize()
            tip = end - d * min(14, delta.length() * 0.3)
            tail = start + d * min(15, delta.length() * 0.3)
            color = GOLD if cover.penalty else RED
            pg.draw.line(self.screen, INK, tail, tip, 5)
            pg.draw.line(self.screen, color, tail, tip, 3)
            pg.draw.polygon(
                self.screen, color, [tip, tip - d.rotate(29) * 11, tip - d.rotate(-29) * 11]
            )

        for n, (k, cover) in enumerate(plan.shots.items(), 1):
            start = pg.Vector2(self.point(self.b.units[k].pos))
            color = GOLD if cover.penalty else RED
            badge = start + pg.Vector2(12, -19) * self.zoom**0.76
            pg.draw.circle(self.screen, INK, badge, 10)
            pg.draw.circle(self.screen, color, badge, 10, 2)
            self.label(str(n), badge.x, badge.y, 14, PAPER, True)

    def move_panel(self, plan: MovePreview) -> None:
        b, text, x = self.b, self.label, 906
        risk = plan.wall is not None
        text("AT SPEARWALL" if risk else "AFTER MOVE", x, 97, 16, RED if risk else GOLD)
        text(b.active.callsign[:14], 1110, 97, 16, BLUE)
        text(f"{plan.ap} AP     {plan.stamina} STA     {plan.fatigue}", x, 123, 21)
        text("If you hold ground" if risk else "Action budget", x, 166, 17, GOLD)
        for n, (name, reason) in enumerate(plan.actions.items()):
            y = 194 + n * 26
            text(name, x, y, 16, DIM if reason else PAPER)
            text(
                reason.replace("Shield Bash needs an intact shield", "Needs intact shield")
                or "Affordable",
                1035,
                y,
                15,
                DIM if reason else BLUE,
            )
        text(
            "Attack in reach" if plan.can_attack else "No affordable attack in reach",
            x,
            301,
            15,
            DIM,
        )
        pg.draw.line(self.screen, (75, 72, 63), (x, 333), (1258, 333))
        text("Bow threats", x, 345, 17, GOLD)
        text("Potential shots", 1130, 347, 15, DIM)
        if not plan.shots:
            text("No visible bow has a clear shot", x, 375, 16, DIM)
        for n, (k, cover) in enumerate(plan.shots.items()):
            y = 375 + n * 22
            text(f"{n + 1}   {b.units[k].callsign[:10]}", x, y, 15)
            line = (
                f"{cover.source}  -{cover.penalty} pts" + ("  downhill" if cover.downhill else "")
                if cover.penalty
                else "Exposed"
            )
            text(line, 1035, y, 15, GOLD if cover.penalty else RED)
        text("Movement may be interrupted", x, 536, 14, DIM)

    def sidebar(self, cell: Cell | None, plan: MovePreview | None = None) -> None:
        b, text = self.b, self.label
        f = b.units[self.inspect]
        x = 906
        s = self.screen
        s.blit(leather(*DETAILS.size), DETAILS)
        if plan:
            self.move_panel(plan)
            return
        s.blit(leather(370, 166), (899, 92))
        s.blit(portrait(model(f), b.side[self.inspect], 104), (x + 4, 92))
        text(f.callsign, x + 120, 88, 20, GOLD, False, True)
        text(f.kind, x + 120, 113, 14, PAPER)
        for j, (title, value, maximum, color) in enumerate(
            (
                ("HP", f.hp, f.stats.hp, (172, 56, 39)),
                ("Armour", f.armour, ARMOUR[f.suit].durability, (194, 146, 66)),
                ("Shield", f.shield, SHIELDS[f.offhand].durability, (94, 136, 162)),
            )
        ):
            y = 137 + j * 20
            text(f"{title}  {value}/{maximum}" if maximum else f"{title}  -", x + 120, y, 13, PAPER)
            pg.draw.rect(s, (109, 87, 61), (x + 220, y + 3, 126, 11), border_radius=3)
            pg.draw.rect(s, (19, 15, 14), (x + 221, y + 4, 124, 9))
            if value and maximum:
                w = round(122 * min(1, value / maximum))
                pg.draw.rect(s, color, (x + 222, y + 5, w, 7))
                pg.draw.line(
                    s, tuple(c + 49 for c in color), (x + 222, y + 5), (x + 221 + w, y + 5)
                )
        text(f"{f.weapon} / {f.suit}", x + 5, 204, 14, DIM)
        gauge(s, x + 161, 209, f.morale, 76)
        text(f"{f.resolve}  {f.morale}", x + 245, 204, 13)
        s.blit(leather(370, 58), (899, 261))
        text(
            (f.status or "No wounds")
            + ("  Guard" if f.guard else "")
            + ("  Stagger" if f.staggered else ""),
            x,
            228,
            14,
            GOLD,
        )
        text(
            f"{b.preset}   /   Sight {vision(f)}   /   {sum(self.shown(i) for i in b.living(1))} seen"
            if isinstance(b.tiles, Board)
            else f"FIELD NOTES     {len(b.living(0))} vs {len(b.living(1))} alive",
            x,
            270,
            14,
            GOLD,
        )
        text(
            b.tiles.describe(cell)
            if cell and isinstance(b.tiles, Board)
            else f"{b.tiles[cell]}   /   Elevation {LEVEL[b.tiles[cell]]:+}"
            if cell and b.tiles[cell] in LEVEL
            else "Rock   /   Impassable"
            if cell
            else "Wheel zoom   /   Left drag to pan   /   Home fit",
            x,
            295,
            15,
        )
        if b.tactics:
            visible = {k for k in range(len(b.units)) if self.shown(k)}
            formations = {
                kind for pair, kind in tactics.links(b, visible).items() if self.inspect in pair
            }
            status = "Disrupted" if f.disrupted else " + ".join(sorted(formations)) or "Unlinked"
            text(f"Q  Turn   /   {tactics.DIRECTIONS[f.facing]}   /   {status}", x, 371, 15, GOLD)
        for n, line in enumerate(self.notes[-2 if b.tactics else -3 :]):
            text(line[:41], x, 327 + n * 23, 14, DIM)
        action_bar.stamina_bar(self.screen, f, x, 404, 344)
        text(
            f"STA {f.stamina}/{f.max_stamina}   /   {f.fatigue.name}   /   {self.settings.shortcut(6)}  Rest",
            x,
            414,
            15,
            PAPER,
        )
        text(
            f"Resolve {f.base_resolve}  -  gear {f.load_penalty}  +  roll {f.initiative_roll}  =  Init {f.initiative}",
            x,
            438,
            15,
            GOLD,
        )
        if self.show_orders():
            i = self.inspect
            picking = self.mode == "protect"
            label = "Choose teammate" if picking else self.order_label(i)
            text("TEST AI", x, 469, 14, GOLD)
            text(label, x + 85, 466, 17, BLUE)
            order = self.orders.jobs.get(i)
            default = (
                "Clear returns to autonomous control"
                if order
                else "Choose a job or take control"
                if i in self.auto
                else "Select an order to delegate this fighter"
            )
            reason = (
                "Right-click to cancel"
                if picking
                else "Routed / orders suspended"
                if f.routed
                else self.orders.reasons.get(i, default)
            )
            text(reason, x, 492, 15, DIM)
            text("D  Delegate     V  Watch AI     L  Log", x, 529, 15, PAPER)
        else:
            text("Click panel to close", x, 520, 15, DIM)

    def toolbar(self, mouse: tuple[int, int]) -> None:
        b, text, s = self.b, self.label, self.screen
        for box, name in (
            (INFO, "Close" if self.details else "Details"),
            (PAUSE, ">" if self.paused else "II"),
            (SPEED, f"{self.speed}x"),
        ):
            s.blit(leather(*box.size, box.collidepoint(mouse)), box)
            text(name, *box.center, 16, GOLD, True)
        if self.show_orders():
            order = self.orders.jobs.get(self.inspect)
            for job, box in ORDER_BUTTONS.items():
                active = (
                    self.mode == "protect"
                    if job == "protect" and self.mode
                    else order and order.job == job
                )
                disabled = (job == "auto" and not order) or (
                    job == "protect" and len(b.living(0)) < 2
                )
                s.blit(leather(*box.size, bool(active or box.collidepoint(mouse))), box)
                text(
                    "Clear" if job == "auto" else job.title(),
                    *box.center,
                    15,
                    DIM if disabled else GOLD if active else PAPER,
                    True,
                )
        else:
            text(f"Seed {b.seed}   /   L   Battle log", 1080, 65, 15, GOLD, True)

    def restart(self, seed: int) -> "View":
        teams = tuple(
            [
                Fighter((0, 0), kind, weapon, suit, shield, callsign=name)
                for name, kind, weapon, suit, shield in team
            ]
            for team in self.b.starting_kits
        )
        fresh = View(
            Battle(seed, rosters=teams, preset=self.b.preset, tactics=True), self.settings
        )
        fresh.speed, fresh.muted = self.speed, self.muted
        return fresh

    def report(self) -> None:
        s, b, text = self.screen, self.b, self.label
        result = b.results()
        s.fill((62, 62, 62), special_flags=pg.BLEND_RGB_MULT)
        panel = pg.Rect(113, 49, 1054, 637)
        pg.draw.rect(s, INK, panel, border_radius=8)
        pg.draw.rect(s, GOLD, panel, 2, border_radius=8)
        text(result.outcome, 148, 56, 33, GOLD, title=True)
        text(
            f"{b.preset}    /    Seed {result.seed}    /    Round {result.rounds}",
            465,
            64,
            18,
            PAPER,
        )
        columns = (150, 210, 402, 531, 607, 722, 810)
        titles = ("ID", "Fighter", "Outcome", "HP", "HP dealt", "Kills", "Condition / final blow")
        for x, title in zip(columns, titles, strict=True):
            text(title, x, 106, 16, DIM)
        y = 136
        for side, name in enumerate(("Company", "Enemy")):
            colour = (BLUE, RED)[side]
            alive, dead, gone = result.counts(side)
            pg.draw.rect(s, (48, 48, 45), (142, y, 996, 29))
            text(name, 150, y + 3, 17, colour)
            text(f"{alive} survived      {dead} fallen      {gone} lost", 402, y + 3, 16, PAPER)
            y += 32
            for row in result.rows:
                if row.side != side:
                    continue
                detail = row.condition or "-"
                if hit := row.fatal_hit:
                    source = result.rows[hit.source] if hit.source is not None else None
                    detail = f"{hit.cause} / #{source.id} {source.name}" if source else hit.cause
                cells = (row.id, row.name, row.outcome, row.hp, row.damage, row.kills, detail)
                for x, val in zip(columns, cells, strict=True):
                    text(val, x, y, 16, colour if x in columns[:2] else PAPER)
                y += 25
            y += 10
        pg.draw.line(s, GOLD, (142, 629), (1138, 629))
        text(
            "L   Full log       Tab   Return to campaign"
            if self.campaign
            else "R   Same seed      N   Next seed      L   Full log      Tab   Squads",
            640,
            655,
            18,
            GOLD,
            True,
        )


async def run(
    window: pg.Surface,
    leader: Fighter,
    seed: int,
    *,
    settings: Settings | None = None,
    from_title: bool = False,
    encounter: Battle | None = None,
) -> bool:
    clock = pg.time.Clock()

    settings = settings or Settings.load()
    setup = Setup(leader, from_title=from_title)

    index = 0
    preset = "Classic"

    def create() -> View:
        return View(Battle(seed, rosters=setup.teams, preset=preset, tactics=True), settings)

    view = setup
    if encounter is not None:
        view = View(encounter, settings)
        view.campaign = True
    while True:
        dt = await frame(clock)
        area = view.screen.get_rect().fit(window.get_rect())

        def local(pos, area=area):
            return (
                (pos[0] - area.x) * 1280 // max(1, area.w),
                (pos[1] - area.y) * 720 // max(1, area.h),
            )

        for e in pg.event.get():
            if e.type == pg.MOUSEMOTION and e.buttons[1]:
                e.rel = (e.rel[0] * 1280 / max(1, area.w), e.rel[1] * 720 / max(1, area.h))
            handler = view.input_event if isinstance(view, View) else view.handle
            result = handler(e, local(getattr(e, "pos", pg.mouse.get_pos())))
            if isinstance(view, View):
                settings.speed, settings.muted = view.speed, view.muted
            if result == "pause":
                if not await pause_game(window, settings):
                    return False
                view.speed, view.muted = settings.speed, settings.muted
                view.paused = False
                clock.tick()
                dt = 0
                area = view.screen.get_rect().fit(window.get_rect())
                break
            if result == "start":
                view = Selection(seed, index)
                break
            if result == "deploy":
                seed, index, preset = view.seed, view.index, view.preset
                view = create()
                dt = 0
                break
            if encounter is not None and result == "back":
                return True
            if result == "back" and view is not setup:
                view = setup
                break
            if result in ("back", "quit"):
                return result == "back"
            if result in ("restart", "next", "seed"):
                if result == "seed":
                    seed = int(view.seed_input or 0)
                if result == "next":
                    seed += 1
                view = view.restart(seed)
                dt = 0
                break
        if isinstance(view, View) and dt:
            view.update(dt)
        view.draw(local(pg.mouse.get_pos()))
        window.fill("black")
        pg.transform.smoothscale(view.screen, area.size, window.subsurface(area))
        pg.display.flip()
