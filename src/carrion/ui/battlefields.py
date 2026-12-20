"""Terrain-only deployment preview."""

import pygame as pg

from carrion.combat.battlefield import MODES
from carrion.combat.skirmish import Battle
from carrion.rendering import terrain

GOLD = (221, 177, 102)
PAPER = (233, 223, 195)
INK = (22, 23, 20)


class Selection:
    def __init__(self, seed: int, index: int = 0):
        self.screen = pg.Surface((1280, 720))
        self.seed = seed
        self.tactics = False
        self.toggle = pg.Rect(694, 620, 217, 54)
        self.index = index
        self.boxes = [pg.Rect(54, 146 + i * 59, 302, 50) for i in range(len(MODES))]
        self.buttons = [
            pg.Rect(54, 620, 302, 54),
            pg.Rect(412, 620, 262, 54),
            pg.Rect(931, 620, 290, 54),
        ]
        self.refresh()

    def refresh(self) -> None:
        battle = Battle(self.seed, preset=MODES[self.index])
        self.preset = battle.preset
        world = pg.Surface((2560, 1440))
        world.fill((37, 44, 33))
        terrain.paint(world, battle.tiles, self.seed)
        self.image = pg.transform.smoothscale(world, (808, 455))

    def handle(self, e: pg.event.Event, pos: tuple[int, int]) -> str:
        if e.type == pg.QUIT:
            return "quit"
        key = getattr(e, "key", None)
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
            if self.toggle.collidepoint(pos):
                key = pg.K_F2
            for i, box in enumerate(self.boxes):
                if box.collidepoint(pos):
                    self.index = i
                    self.refresh()
                    return ""
            for box, k in zip(self.buttons, (pg.K_TAB, pg.K_n, pg.K_RETURN), strict=True):
                if box.collidepoint(pos):
                    key = k
        if key == pg.K_F2:
            self.tactics = not self.tactics
        if key in (pg.K_ESCAPE, pg.K_TAB):
            return "back"
        if key == pg.K_RETURN:
            return "deploy"
        if key in (pg.K_UP, pg.K_DOWN, pg.K_n):
            if key == pg.K_n:
                self.seed += 1
            else:
                self.index = (self.index + (1 if key == pg.K_DOWN else -1)) % len(MODES)
            self.refresh()
        return ""

    def draw(self, mouse: tuple[int, int]) -> None:
        s = self.screen
        s.fill(INK)

        def label(value, x, y, size, col=PAPER):
            s.blit(pg.font.SysFont("georgia", size).render(value, True, col), (x, y))

        pg.draw.rect(s, GOLD if self.tactics else (45, 42, 35), self.toggle)
        label(
            "Tactics   [F2]   " + ("ON" if self.tactics else "OFF"),
            708,
            632,
            20,
            INK if self.tactics else PAPER,
        )
        if self.tactics:
            label("Experimental   /   Facing, flanks, formations and reactions", 412, 48, 18, GOLD)
        label("Choose battlefield", 54, 41, 38, GOLD)
        label("SKIRMISH    /    DEPLOYMENT", 55, 101, 15)
        label(self.preset, 412, 88, 25)
        label(f"Seed   {self.seed}", 963, 94, 19, GOLD)
        s.blit(self.image, (412, 133))
        pg.draw.rect(s, GOLD, (411, 132, 810, 457), 1)
        for i, (box, name) in enumerate(
            zip(
                self.boxes + self.buttons,
                (*MODES, "Back   [Tab]", "New seed   [N]", "Deploy   [Enter]"),
                strict=True,
            )
        ):
            active = i == self.index or i == len(MODES) + 2
            pg.draw.rect(
                s,
                GOLD if active else (82, 67, 48) if box.collidepoint(mouse) else (45, 42, 35),
                box,
            )
            label(name, box.x + 18, box.y + 11, 21, INK if active else PAPER)
        label(
            "Full visibility" if self.preset == "Classic" else "Shared vision   /   Fog of war",
            55,
            568,
            17,
            GOLD,
        )
