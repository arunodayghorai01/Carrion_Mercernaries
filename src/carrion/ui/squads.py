"""Edit independent skirmish kits without changing the duel loadouts."""

from copy import deepcopy

import pygame as pg

from carrion.combat.battlefield import vision
from carrion.combat.duel import Fighter
from carrion.combat.skirmish import LIMIT, NAMES, Rosters
from carrion.rendering.field import BLUE, GOLD, INK, RED, equipped
from carrion.ui import armoury

START = pg.Rect(480, 654, 320, 50)
BACK = pg.Rect(38, 654, 200, 50)
PAPER = armoury.PAPER
DIM = armoury.ASH


class Setup:
    def __init__(self, leader: Fighter, *, from_title: bool = False):
        self.from_title = from_title
        self.teams: Rosters = (
            [deepcopy(leader), Fighter((0, 0), "Archer")],
            [Fighter((0, 0), "Spearman"), Fighter((0, 0), "Axeman")],
        )
        for side, team in enumerate(self.teams):
            for n, f in enumerate(team):
                f.callsign = NAMES[side][n]
        self.selected = [0, 0]
        self.screen = pg.Surface((1280, 720))
        self.fonts = {}

    def resize(self, side: int, step: int) -> None:
        team = self.teams[side]
        if step > 0 and len(team) < LIMIT:
            used = {f.callsign for f in team}
            name = next(n for n in NAMES[side] if n not in used)
            team.append(Fighter((0, 0), callsign=name))
            self.selected[side] = len(team) - 1
        elif step < 0 and len(team) > 1:
            team.pop(self.selected[side])
            self.selected[side] = min(self.selected[side], len(team) - 1)

    @staticmethod
    def row(side: int, n: int) -> pg.Rect:
        return pg.Rect(44 + 612 * side, 146 + n * 41, 580, 39)

    @staticmethod
    def field(side: int, n: int) -> pg.Rect:
        return pg.Rect(44 + 612 * side + (n % 2) * 292, 526 + (n // 2) * 49, 286, 44)

    @staticmethod
    def counter(side: int, step: int) -> pg.Rect:
        return pg.Rect(528 + 612 * side + step * 54, 82, 42, 40)

    def handle(self, e: pg.event.Event, pos: tuple[int, int]) -> str:
        if e.type == pg.QUIT:
            return "quit"
        if e.type == pg.KEYDOWN:
            if e.key in (pg.K_ESCAPE, pg.K_TAB):
                return "back"
            if e.key == pg.K_RETURN:
                return "start"
        if e.type != pg.MOUSEBUTTONDOWN or e.button not in (1, 3):
            return ""
        if START.collidepoint(pos):
            return "start"
        if BACK.collidepoint(pos):
            return "back"
        for side, team in enumerate(self.teams):
            for step in (-1, 1):
                if self.counter(side, step).collidepoint(pos):
                    self.resize(side, step)
                    return ""
            for n in range(len(team)):
                if self.row(side, n).collidepoint(pos):
                    self.selected[side] = n
                    return ""
            for n in range(4):
                box = self.field(side, n)
                if box.collidepoint(pos):
                    pair = [self.teams[j][self.selected[j]] for j in (0, 1)]
                    button = 3 if e.button == 3 or pos[0] < box.left + 36 else 1
                    armoury.cycle(pair, armoury.slot(side, n).center, button)
                    pair[side].callsign = team[self.selected[side]].callsign
                    team[self.selected[side]] = pair[side]
                    return ""
        return ""

    def label(
        self, msg: str, x: int, y: int, size: int = 16, col=PAPER, center=False, title=False
    ) -> None:
        key = size, title
        if key not in self.fonts:
            self.fonts[key] = pg.font.SysFont("Georgia" if title else "Segoe UI", size, bold=True)
        img = self.fonts[key].render(msg, True, col)
        self.screen.blit(img, img.get_rect(center=(x, y)) if center else (x, y))

    def draw(self, mouse: tuple[int, int]) -> None:
        s, t = self.screen, self.label
        s.fill((15, 19, 21))
        t("Assemble the Companies", 640, 35, 32, GOLD, True, True)
        for side, team in enumerate(self.teams):
            x = 44 + 612 * side
            col = (BLUE, RED)[side]
            pg.draw.rect(s, INK, (x - 10, 72, 600, 560), border_radius=8)
            pg.draw.line(s, col, (x, 72), (x + 580, 72), 2)
            t(("YOUR COMPANY", "OPPOSING COMPANY")[side], x + 8, 89, 19, col)
            t(f"{len(team)} / {LIMIT}", x + 505, 102, 16, PAPER, True)
            for step in (-1, 1):
                r = self.counter(side, step)
                enabled = len(team) > 1 if step < 0 else len(team) < LIMIT
                pg.draw.rect(
                    s,
                    (58, 66, 66) if enabled and r.collidepoint(mouse) else (36, 42, 44),
                    r,
                    border_radius=4,
                )
                t("+" if step > 0 else "-", *r.center, 23, col if enabled else (88, 89, 85), True)
            for dx, name in [
                (46, "SOLDIER"),
                (152, "CLASS"),
                (293, "WEAPON"),
                (416, "ARMOUR"),
                (522, "HP"),
            ]:
                t(name, x + dx, 125, 13, DIM)
            for n, f in enumerate(team):
                r = self.row(side, n)
                selected = n == self.selected[side]
                pg.draw.rect(
                    s,
                    (50, 57, 56) if selected or r.collidepoint(mouse) else (29, 35, 37),
                    r,
                    border_radius=4,
                )
                if selected:
                    pg.draw.rect(s, col, r, 1, border_radius=4)
                s.blit(pg.transform.scale(equipped(side, f, 0), (40, 40)), r.topleft)
                for dx, val in [
                    (46, f.callsign),
                    (152, f.kind),
                    (293, f.weapon),
                    (416, f.suit),
                    (522, str(f.hp)),
                ]:
                    t(val, x + dx, r.y + 9, 15, col if dx == 46 else PAPER)
            if len(team) < LIMIT:
                t(
                    "Use + to add a soldier",
                    x + 290,
                    self.row(side, len(team)).centery,
                    15,
                    DIM,
                    True,
                )
            n = self.selected[side]
            f = team[n]
            t(
                f"{f.callsign}    /    {f.skill.name}    /    {f.skill.ap} AP   /   Sight {vision(f)}",
                x + 5,
                490,
                18,
                col,
            )
            for j, (name, attr, _) in enumerate(armoury.ROWS):
                box = self.field(side, j)
                locked = (f.boss and j > 0) or (j == 3 and f.weapon == "Bow")
                pg.draw.rect(
                    s,
                    (54, 60, 60) if box.collidepoint(mouse) and not locked else (36, 42, 44),
                    box,
                    border_radius=4,
                )
                if not locked:
                    t("<", box.x + 16, box.centery, 17, GOLD, True)
                    t(">", box.right - 16, box.centery, 17, GOLD, True)
                t(name, box.x + 33, box.y + 11, 15, DIM)
                t(getattr(f, attr), box.x + 177, box.centery, 16, DIM if locked else PAPER, True)
        t(
            "Select a soldier to edit. Right-click a field to cycle back. Minus removes the selected soldier.",
            640,
            640,
            15,
            DIM,
            True,
        )
        pg.draw.rect(s, GOLD if not START.collidepoint(mouse) else PAPER, START, border_radius=5)
        t(
            f"Map   {len(self.teams[0])} vs {len(self.teams[1])}     [Enter]",
            *START.center,
            20,
            INK,
            True,
        )
        t(
            "<  Main menu    [Tab]" if self.from_title else "<  Armoury    [Tab]",
            *BACK.center,
            17,
            DIM,
            True,
        )
