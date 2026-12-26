"""Title, field manual and saved preferences for desktop and browser."""

from math import sin
from pathlib import Path

import pygame as pg

from carrion.ui.controls import ALLOWED, BACK, DEFAULTS, LABELS, Settings, key_name, menu_icon
from carrion.ui.runtime import WEB, autobattle_enabled, frame

GOLD = (234, 186, 107)
IVORY = (248, 231, 199)
BRASS = (159, 119, 66)
DIM = (222, 212, 190)
PAGES = {
    "pause": ("Continue Game", "Settings", "Exit Game"),
    "home": ("Skirmish", "Field Manual", "Settings", "Campaign   [C]", "Quit Game"),
    "settings": ("Battle sound", "Battle speed", "Embers", "Key bindings", "Save settings", "Back"),
    "keys": (*LABELS, "Restore defaults", "Save keys", "Back"),
    "quit": ("Stay", "Quit Game"),
    "manual": ("Combat", "Commands", "Morale", "Back"),
}
if WEB:
    PAGES["home"] = PAGES["home"][:-1]
    PAGES["pause"] = ("Continue Game", "Settings", "Main Menu")
    PAGES["quit"] = ("Stay", "Main Menu")
else:
    PAGES["home"] = (*PAGES["home"][:-1], "Continue [R]", "Quit Game")
GUIDE = (
    (
        ("1", "Move to a highlighted hex"),
        ("2 / A", "Basic attack"),
        ("3 / S", "Weapon skill"),
        ("4 / G", "Guard and end turn"),
        ("5 / Space", "End turn (+2 STA per AP)"),
        ("6 / W", "Brace a spear     T   Rest (+30 STA)"),
        ("Right click", "Cancel skirmish targeting"),
    ),
    (
        ("D", "Delegate selected ally"),
        ("V", "Watch both sides fight"),
        ("P / F", "Pause / change speed"),
        ("L / M", "Battle log / mute sound"),
        ("Wheel", "Zoom or scroll portraits"),
        ("Middle drag", "Pan the skirmish map"),
        ("Tab", "Return to setup"),
    ),
    (
        ("90+", "Confident     +5 accuracy"),
        ("70-89", "Steady"),
        ("50-69", "Concerned     -3 accuracy"),
        ("30-49", "Shaken     -5 accuracy"),
        ("10-29", "Wavering     -10 accuracy, -1 AP"),
        ("0-9", "Routed     flees to the edge"),
        ("Lost", "Gone for the rest of this battle"),
    ),
)


class Title:
    def __init__(self, *, paused: Settings | None = None) -> None:
        self.can_resume = True
        self.resume_notice = ""
        self.confirm_resume = False
        self.in_game = paused is not None
        self.page = "pause" if self.in_game else "home"
        self.guide = 0
        self.index = 0
        self.settings = paused or Settings()
        self.capture: str | None = None
        self.notice = ""
        self.fonts = {}
        art = pg.image.load(Path(__file__).resolve().parents[3] / "assets/ui/raven.png")
        self.background = pg.transform.smoothscale(art, (1280, 720))
        shade = pg.Surface((1280, 720), pg.SRCALPHA)
        for x in range(720):
            pg.draw.line(shade, (5, 10, 10, round(155 * (1 - x / 720) ** 0.65)), (x, 0), (x, 720))
        self.background.blit(shade, (0, 0))
        self.ribbon = pg.Surface((380, 48), pg.SRCALPHA)
        for x in range(380):
            pg.draw.line(self.ribbon, (159, 106, 41, int(94 * (1 - x / 380))), (x, 0), (x, 47))

    def refresh_saves(self) -> None:
        if WEB:
            return
        from sqlite3 import Error

        from carrion.campaign.desktop_save import latest
        from carrion.ui.controls import settings_path

        try:
            latest(settings_path().with_name("blackwater.sqlite3"))
            self.can_resume = True
            self.resume_notice = ""
        except (Error, OSError, ValueError):
            self.can_resume = False
            self.resume_notice = "No readable save. Start with Campaign [C]."

    def boxes(self) -> list[pg.Rect]:
        if self.page == "keys":
            return [pg.Rect(68, 184 + i * 46, 380, 42) for i in range(len(PAGES["keys"]))]
        if self.page == "manual":
            return [pg.Rect(62 + i * 140, 166, 132, 40) for i in range(3)] + [
                pg.Rect(62, 572, 380, 48)
            ]
        y = {"pause": 272, "home": 276, "settings": 265, "quit": 332}[self.page]
        return [
            pg.Rect(68, y + i * (52 if self.page == "home" else 56), 380, 48)
            for i in range(len(PAGES[self.page]))
        ]

    def back(self) -> None:
        self.notice = ""
        if self.page == "keys":
            self.page, self.index = "settings", 3
            return
        if self.in_game:
            self.index = 1 if self.page == "settings" else 2
            self.page = "pause"
            return
        self.index = {"settings": 2, "manual": 1, "quit": len(PAGES["home"]) - 1}[self.page]
        self.page = "home"

    def handle(self, e: pg.event.Event, pos: tuple[int, int]) -> str:
        if e.type == pg.QUIT:
            return "quit"
        key = e.key if e.type == pg.KEYDOWN else None
        back = key == pg.K_ESCAPE or (
            e.type == pg.MOUSEBUTTONDOWN
            and (e.button == 3 or (e.button == 1 and BACK.collidepoint(pos)))
        )
        if self.confirm_resume:
            if back or key == pg.K_n:
                self.confirm_resume = False
                self.resume_notice = ""
            elif key in (pg.K_RETURN, pg.K_y, pg.K_r) or (
                e.type == pg.MOUSEBUTTONDOWN and e.button == 1 and self.boxes()[4].collidepoint(pos)
            ):
                self.confirm_resume = False
                self.resume_notice = ""
                return "confirmed"
            return ""
        if self.capture:
            if back:
                self.capture = None
                self.notice = ""
            elif key is not None:
                if key not in ALLOWED:
                    self.notice = "Reserved key. Try another letter or Space."
                elif any(k == key and a != self.capture for a, k in self.settings.keys.items()):
                    self.notice = "Already assigned. Choose another key."
                else:
                    self.settings.keys[self.capture] = key
                    self.capture = None
                    self.notice = "Active now. Select Save keys to keep changes."
            return ""
        if back:
            if self.page == "pause":
                return "continue"
            if self.page == "home":
                if WEB:
                    return ""
                self.page, self.index = "quit", 0
            else:
                self.back()
            return ""
        if self.page == "home" and not WEB and key == pg.K_F6:
            return "browse"
        if self.page == "home" and not WEB and key == pg.K_r:
            self.index = 4
            return "resume" if self.can_resume else ""
        if self.page == "home" and key == pg.K_c:
            self.index = 3
            return "campaign"
        if self.page == "home" and key == pg.K_k:
            self.index = 0
            return "skirmish"
        if key in (pg.K_DOWN, pg.K_UP, pg.K_LEFT, pg.K_RIGHT, pg.K_TAB):
            self.index = (self.index + (-1 if key in (pg.K_LEFT, pg.K_UP) else 1)) % len(
                PAGES[self.page]
            )
            return ""
        if e.type in (pg.MOUSEMOTION, pg.MOUSEBUTTONDOWN):
            hit = next((i for i, r in enumerate(self.boxes()) if r.collidepoint(pos)), None)
            if hit is None:
                return ""
            self.index = hit
            if e.type == pg.MOUSEMOTION or e.button != 1:
                return ""
        elif key not in (pg.K_RETURN, pg.K_KP_ENTER, pg.K_SPACE):
            return ""
        if self.page == "pause":
            if self.index == 0:
                return "continue"
            self.page = "settings" if self.index == 1 else "quit"
            self.index = 0
        elif self.page == "home":
            if self.index == 0:
                return "skirmish"
            if self.index == 3:
                return "campaign"
            if self.index == 4 and not WEB:
                if e.type == pg.MOUSEBUTTONDOWN and pos[0] >= 260:
                    return "browse"
                return "resume" if self.can_resume else ""
            self.page = {1: "manual", 2: "settings", 5: "quit"}[self.index]
            self.index = 0
        elif self.page == "quit":
            if self.index:
                return "quit"
            self.back()
        elif self.index == len(PAGES[self.page]) - 1:
            self.back()
        elif self.page in ("settings", "keys") and self.index == len(PAGES[self.page]) - 2:
            try:
                self.settings.save()
                self.notice = "Saved in this browser." if WEB else "Saved on this computer."
            except OSError:
                self.notice = "Save failed. Changes apply this session only."
        elif self.page == "keys":
            if self.index == len(DEFAULTS):
                self.settings.keys = DEFAULTS.copy()
                self.notice = "Defaults active. Select Save keys to keep them."
            else:
                self.capture = tuple(DEFAULTS)[self.index]
                self.notice = "Press a letter or Space. Esc cancels."
        elif self.page == "settings":
            self.notice = ""
            if self.index == 3:
                self.page, self.index = "keys", 0
            elif self.index == 0:
                self.settings.muted = not self.settings.muted
            elif self.index == 1:
                self.settings.speed = {1: 2, 2: 4, 4: 1}[self.settings.speed]
            else:
                self.settings.embers = not self.settings.embers
        return ""

    def draw(self, s: pg.Surface, t: float) -> None:
        s.blit(self.background, (0, 0))

        def text(msg, x, y, size, col=IVORY, *, center=False, serif=False, bold=False, spacing=0):
            bold = bold or not serif
            key = (size, serif, bold)
            if key not in self.fonts:
                self.fonts[key] = pg.font.SysFont(
                    "Georgia" if serif else "Segoe UI", size, bold=bold
                )
            font = self.fonts[key]
            parts = list(msg) if spacing else [msg]
            if center:
                x -= sum(font.size(c)[0] + spacing for c in parts) // 2 - spacing // 2
            for c in parts:
                img = font.render(c, True, col)
                s.blit(font.render(c, True, (9, 9, 8)), (x + 1, y - img.get_height() // 2 + 2))
                s.blit(img, (x, y - img.get_height() // 2))
                x += img.get_width() + spacing

        def diamond(x, y, r, col):
            pg.draw.polygon(s, col, [(x, y - r), (x + r, y), (x, y + r), (x - r, y)])

        if self.settings.embers:
            for i in range(34):
                k = (i * 0.357 + t * (0.043 + i % 5 * 0.009)) % 1
                x = int(420 + (i * 187) % 830 + 38 * sin(i + 4 * k))
                y = int(720 - 280 * k)
                pg.draw.line(
                    s,
                    (int(242 - 135 * k), int(158 - 91 * k), 55),
                    (x, y),
                    (x + 1, y - 2),
                    1 + i % 2,
                )
        if self.page == "home":
            for x in (67, 306):
                pg.draw.line(s, BRASS, (x, 81), (x + 130, 81))
            text("THE", 252, 80, 19, GOLD, center=True, serif=True, spacing=7)
            text("CARRION", 252, 137, 72, center=True, serif=True, bold=True)
            text("COMPANY", 252, 200, 34, GOLD, center=True, serif=True, spacing=13)
            pg.draw.line(s, BRASS, (68, 252), (436, 252))
            diamond(252, 252, 9, (20, 23, 19))
            diamond(252, 252, 5, GOLD)
            text(
                (
                    "Command a company of 1 to 8 soldiers.",
                    "Learn the controls and morale rules.",
                    "Adjust skirmish defaults and menu effects.",
                    "Explore Blackwater Vale."
                    if WEB
                    else "Open or return to your current company.",
                    self.resume_notice or "R for latest save or F6 to browse.",
                    "Return to the desktop.",
                )[self.index],
                75,
                605,
                17,
                DIM,
            )
        else:
            text("THE CARRION COMPANY", 68, 62, 15, GOLD, spacing=3, bold=True)
            text(
                {
                    "pause": "Game Paused",
                    "settings": "Settings",
                    "keys": "Key bindings",
                    "manual": "Field Manual",
                    "quit": "Leave the field?",
                }[self.page],
                64,
                117,
                42,
                serif=True,
            )
            if self.page == "settings":
                text("Skirmish sound, playback and menu effects", 68, 189, 18)
                text(self.notice or "Select Save settings to keep changes.", 68, 219, 16, DIM)
            if self.page == "keys":
                text(
                    self.notice or "Select an action. Number keys 1-6 stay available.",
                    68,
                    158,
                    16,
                    GOLD,
                )
            if self.page == "quit":
                text(
                    "Return to main menu? This battle will be lost."
                    if WEB
                    else "Exit to desktop? This battle will be lost."
                    if self.in_game
                    else "Close The Carrion Company and return to desktop?",
                    68,
                    214,
                    17,
                )
            if self.page == "manual":
                if self.index < 3:
                    self.guide = self.index
                page = self.guide
                text(
                    ("BATTLE ACTIONS", "SKIRMISH CONTROLS", "SKIRMISH MORALE")[page],
                    70,
                    246,
                    14,
                    GOLD,
                    bold=True,
                    spacing=2,
                )
                rows = GUIDE[page]
                if page == 1 and not autobattle_enabled():
                    rows = rows[2:]
                for j, (key, desc) in enumerate(rows):
                    if page == 0 and j < 6:
                        key = self.settings.shortcut(j)
                        if j == 5:
                            desc = f"Brace a spear     {self.settings.shortcut(6)}   Rest (+30 STA)"
                    text(key, 70, 290 + j * 38, 16, GOLD, bold=True)
                    text(desc, 195, 290 + j * 38, 17)
        for i, (box, name) in enumerate(zip(self.boxes(), PAGES[self.page], strict=True)):
            active = i == self.index
            if self.page == "manual" and i < 3:
                text(
                    name,
                    box.centerx,
                    box.centery,
                    18,
                    GOLD if i == self.guide else IVORY,
                    center=True,
                    bold=True,
                )
                if active:
                    pg.draw.line(s, GOLD, box.bottomleft, box.bottomright, 2)
                continue
            if self.page == "home" and i == 4 and not WEB and not self.can_resume:
                text("Load [F6]", 275, box.centery, 25, DIM, serif=True)
                text(name, box.x + 41, box.centery, 25, DIM, serif=True)
                continue
            if active:
                s.blit(self.ribbon, box)
                pg.draw.line(s, BRASS, box.topleft, (box.x + 260, box.y))
                pg.draw.line(s, BRASS, box.bottomleft, (box.x + 260, box.bottom))
                diamond(box.x + 17, box.centery, 6, GOLD)
            text(name, box.x + 41, box.centery, 25, GOLD if active else IVORY, serif=True)
            if self.page == "home" and i == 4 and not WEB:
                text("Load [F6]", 275, box.centery, 25, GOLD if active else IVORY, serif=True)
            if self.page == "keys" and i < len(DEFAULTS):
                value = (
                    "..."
                    if active and self.capture
                    else key_name(self.settings.keys[tuple(DEFAULTS)[i]])
                )
                text(value, 398, box.centery, 18, GOLD, bold=True, center=True)
            if self.page == "settings" and i < 3:
                value = (
                    "Off" if self.settings.muted else "On",
                    f"{self.settings.speed}x",
                    "On" if self.settings.embers else "Off",
                )[i]
                text(value, 394, box.centery, 18, GOLD, bold=True)
        text(
            "Arrows   Navigate       Enter   Select"
            if WEB and self.page == "home"
            else "Arrows   Navigate       Enter   Select       Esc   "
            + ("Quit" if self.page == "home" else "Continue" if self.page == "pause" else "Back"),
            72,
            682,
            15,
            DIM,
        )
        menu_icon(s, BACK, (-1, -1))
        text("v0.1.0-dev", 1160, 682, 15, IVORY)


async def pause_game(window: pg.Surface, settings: Settings) -> bool:
    """Suspend the caller's battle loop until resume or confirmed exit."""
    menu = Title(paused=settings)
    screen = pg.Surface((1280, 720))
    clock = pg.time.Clock()
    while True:
        await frame(clock)
        area = screen.get_rect().fit(window.get_rect())
        for event in pg.event.get():
            x, y = getattr(event, "pos", (0, 0))
            result = menu.handle(
                event, ((x - area.x) * 1280 // max(1, area.w), (y - area.y) * 720 // max(1, area.h))
            )
            if result:
                return result == "continue"
        menu.draw(screen, pg.time.get_ticks() / 1000)
        window.fill("black")
        pg.transform.smoothscale(screen, area.size, window.subsurface(area))
        pg.display.flip()
