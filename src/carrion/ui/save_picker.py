"""Desktop manual save picker. Imported only by the desktop atlas."""

from pathlib import Path
from sqlite3 import Error

import pygame as pg

from carrion.campaign.desktop_save import ManualSave, save_manual, slots
from carrion.campaign.snapshot import Snapshot
from carrion.campaign.travel import TOWNS
from carrion.ui.town import button, font

CAMPAIGN = "blackwater-vale"
ACTIONS = tuple(pg.Rect(265 + 194 * i, 528, 178, 50) for i in range(4))


class Picker:
    def __init__(self, path: Path, *, load_only: bool = False) -> None:
        self.path = path
        self.load_only = load_only
        self.index = 0
        self.mode = ""
        self.name = ""
        self.message = ""
        self.rows: list[ManualSave] = []
        self.closed = False
        self.saved = False
        self.reload()

    def reload(self) -> None:
        try:
            self.rows = slots(self.path, CAMPAIGN)
        except (Error, OSError, ValueError):
            self.rows = []
            self.message = "Cannot read saves. Close and retry."
        self.index = 0

    def handle(
        self, event: pg.event.Event, pos: tuple[int, int], state: Snapshot | None
    ) -> ManualSave | None:
        key = event.key if event.type == pg.KEYDOWN else None
        click = event.type == pg.MOUSEBUTTONDOWN and event.button == 1
        action = pg.Rect(*pos, 1, 1).collidelist(ACTIONS) if click else -1
        if key == pg.K_ESCAPE or action == 3:
            self.closed = not self.mode
            self.mode = self.message = self.name = ""
            return None
        row = self.rows[self.index] if self.rows else None
        if not self.mode:
            if not self.load_only and (key == pg.K_n or action == 0):
                self.mode = "New"
            elif (
                not self.load_only and row and row.manual
                and (key == pg.K_s or action == 1)
            ):
                self.mode = "Replace"
            elif row and (key == pg.K_RETURN or action == 2):
                self.mode = "Load"
            elif row:
                step = (key == pg.K_RIGHT or (click and LEFT_RIGHT[1].collidepoint(pos))) - (
                    key == pg.K_LEFT or (click and LEFT_RIGHT[0].collidepoint(pos))
                )
                self.index = (self.index + step) % len(self.rows)
            self.message = ""
            return None
        if self.mode == "New":
            if key == pg.K_BACKSPACE:
                self.name = self.name[:-1]
            elif key is not None and key != pg.K_RETURN:
                char = getattr(event, "unicode", "")
                if char.isprintable() and len(self.name + char) <= 24:
                    self.name += char
            if key != pg.K_RETURN and action != 2:
                return None
            if not self.name.strip():
                self.message = "Enter a name first."
                return None
        elif key != pg.K_y and action != 2:
            return None
        try:
            if self.mode == "Load" and row:
                current = next(
                    (
                        r
                        for r in slots(self.path, CAMPAIGN)
                        if r.name == row.name and r.automatic == row.automatic
                        and r.quick == row.quick
                    ),
                    None,
                )
                if (
                    not current or current.head != row.head
                    or current.state.encode() != row.state.encode()
                    or current.recovered != row.recovered
                ):
                    raise FileExistsError
                self.closed = True
                return current
            if state is None or self.load_only:
                raise ValueError
            if self.mode == "Replace" and row:
                save_manual(self.path, state, CAMPAIGN, row.name, expected_head=row.head)
            else:
                save_manual(self.path, state, CAMPAIGN, self.name.strip())
            self.closed = True
            self.saved = True
            self.message = "Campaign saved"
        except FileExistsError:
            self.message = "Name taken or slot changed. Review and retry."
        except (Error, OSError, ValueError):
            self.message = "Save unavailable. Campaign unchanged."
        self.mode = self.name = ""
        if not self.closed:
            self.reload()
        return None

    def draw(self, s: pg.Surface) -> None:
        veil = pg.Surface(s.get_size(), pg.SRCALPHA)
        veil.fill((8, 10, 12, 170))
        s.blit(veil, (0, 0))
        panel = pg.Rect(226, 110, 828, 500)
        pg.draw.rect(s, "#211f19", panel, 0, 10)
        pg.draw.rect(s, "#ecc17a", panel, 2, 10)

        def line(value: str, y: int, size: int = 24, gold: bool = False) -> None:
            image = font(size).render(value, True, "#ecc17a" if gold else "#f6e7c9")
            if image.get_width() > 580:
                image = pg.transform.smoothscale(image, (580, image.get_height()))
            s.blit(image, image.get_rect(center=(640, y)))

        line("BLACKWATER VALE    /    CAMPAIGN SAVES", 161, 25, True)
        if self.mode == "New":
            line("Type a new save name", 266)
            line(self.name + "_", 335, 34, True)
        elif self.rows:
            row = self.rows[self.index]
            t = row.state.trip
            location = (
                "Open ground"
                if row.state.march
                else "To " + TOWNS[t.stops[0]]
                if t.stops
                else TOWNS[t.town]
            )
            line(
                f"{self.index + 1} of {len(self.rows)}    /    "
                + (row.saved_utc[:16].replace("T", " ") + " UTC" if row.saved_utc else "Undated"),
                220,
                21,
            )
            line(row.name, 275, 34, True)
            line(f"Day {1 + t.hour // 24}   {t.hour % 24:02}:00    /    {location}", 330)
            line(
                f"{t.gold} crowns    /    {t.food} rations    /    {len(row.state.company.hired)} hires",
                370,
            )
            if row.recovered:
                line("Latest damaged. Showing previous revision.", 404, 20, True)
            if not self.mode:
                for rect, text in zip(LEFT_RIGHT, ("<", ">"), strict=True):
                    button(s, rect, text)
                line(
                    ("Quick" if row.quick else "Automatic" if row.automatic else "Manual")
                    + "    /    Left or Right to browse",
                    445,
                    20,
                )
            else:
                line(
                    "Replace this save?"
                    if self.mode == "Replace"
                    else "Load and discard unsaved progress?",
                    450,
                    24,
                    True,
                )
        else:
            line("No readable saves", 312)
        line(self.message, 491, 21, True)
        if self.mode:
            button(
                s, ACTIONS[2], "Save [Enter]" if self.mode == "New" else self.mode + " [Y]", True
            )
        else:
            if not self.load_only:
                button(s, ACTIONS[0], "New [N]", True)
            if self.rows:
                if not self.load_only and self.rows[self.index].manual:
                    button(s, ACTIONS[1], "Replace [S]")
                button(s, ACTIONS[2], "Load [Enter]")
        button(s, ACTIONS[3], ("Cancel" if self.mode else "Close") + " [Esc]")


LEFT_RIGHT = (pg.Rect(267, 280, 70, 64), pg.Rect(943, 280, 70, 64))
