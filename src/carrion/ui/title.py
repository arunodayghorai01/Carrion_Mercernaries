"""Title, field manual and session preferences for the desktop game."""

from dataclasses import dataclass
from math import sin
from pathlib import Path

import pygame as pg

GOLD = (234, 186, 107)
IVORY = (248, 231, 199)
BRASS = (159, 119, 66)
DIM = (222, 212, 190)
PAGES = {
    "pause": ("Continue Game", "Settings", "Exit Game"),
    "home": ("Skirmish", "Duel", "Field Manual", "Settings", "Quit Game"),
    "settings": ("Battle sound", "Battle speed", "Embers", "Back"),
    "quit": ("Stay", "Quit Game"),
    "manual": ("Combat", "Commands", "Morale", "Back"),
}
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


@dataclass
class Settings:
    muted: bool = False
    speed: int = 1
    embers: bool = True


class Title:
    def __init__(self, *, paused: Settings | None = None) -> None:
        self.in_game = paused is not None
        self.page = "pause" if self.in_game else "home"
        self.guide = 0
        self.index = 0
        self.settings = paused or Settings()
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

    def boxes(self) -> list[pg.Rect]:
        if self.page == "manual":
            return [pg.Rect(62 + i * 140, 166, 132, 40) for i in range(3)] + [
                pg.Rect(62, 572, 380, 48)
            ]
        y = {"pause": 272, "home": 296, "settings": 265, "quit": 348}[self.page]
        return [pg.Rect(68, y + i * 56, 380, 48) for i in range(len(PAGES[self.page]))]

    def back(self) -> None:
        if self.in_game:
            self.index = 1 if self.page == "settings" else 2
            self.page = "pause"
            return
        self.index = {"settings": 3, "manual": 2, "quit": 4}[self.page]
        self.page = "home"

    def handle(self, e: pg.event.Event, pos: tuple[int, int]) -> str:
        if e.type == pg.QUIT:
            return "quit"
        key = e.key if e.type == pg.KEYDOWN else None
        if key == pg.K_ESCAPE or (e.type == pg.MOUSEBUTTONDOWN and e.button == 3):
            if self.page == "pause":
                return "continue"
            if self.page == "home":
                self.page, self.index = "quit", 0
            else:
                self.back()
            return ""
        if self.page == "home" and key in (pg.K_k, pg.K_d):
            self.index = int(key == pg.K_d)
            return ("skirmish", "duel")[self.index]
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
            if self.index < 2:
                return ("skirmish", "duel")[self.index]
            self.page = ("manual", "settings", "quit")[self.index - 2]
            self.index = 0
        elif self.page == "quit":
            if self.index:
                return "quit"
            self.back()
        elif self.index == 3:
            self.back()
        elif self.page == "settings":
            if self.index == 0:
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
                    "Equip a fighter for single combat.",
                    "Learn the controls and morale rules.",
                    "Adjust skirmish defaults and menu effects.",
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
                text("Changes apply for this session.", 68, 219, 16, DIM)
            if self.page == "quit":
                text(
                    "Exit to desktop? This battle will be lost."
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
                for j, (key, desc) in enumerate(GUIDE[page]):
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
            if active:
                s.blit(self.ribbon, box)
                pg.draw.line(s, BRASS, box.topleft, (box.x + 260, box.y))
                pg.draw.line(s, BRASS, box.bottomleft, (box.x + 260, box.bottom))
                diamond(box.x + 17, box.centery, 6, GOLD)
            text(name, box.x + 41, box.centery, 25, GOLD if active else IVORY, serif=True)
            if self.page == "settings" and i < 3:
                value = (
                    "Off" if self.settings.muted else "On",
                    f"{self.settings.speed}x",
                    "On" if self.settings.embers else "Off",
                )[i]
                text(value, 394, box.centery, 18, GOLD, bold=True)
        text(
            "Arrows   Navigate       Enter   Select       Esc   "
            + ("Quit" if self.page == "home" else "Continue" if self.page == "pause" else "Back"),
            72,
            682,
            15,
            DIM,
        )
        text("v0.0.6-dev", 1160, 682, 15, IVORY)


def pause_game(window: pg.Surface, settings: Settings) -> bool:
    """Suspend the caller's battle loop until resume or confirmed desktop exit."""
    menu = Title(paused=settings)
    screen = pg.Surface((1280, 720))
    clock = pg.time.Clock()
    while True:
        clock.tick(60)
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
