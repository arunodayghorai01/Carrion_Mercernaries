"""Battle shortcuts and explicit, per-user saves shared by both game modes."""

import json
import os
from dataclasses import asdict, dataclass, field
from functools import cache
from pathlib import Path
from tempfile import NamedTemporaryFile

import pygame as pg

from carrion.combat import native
from carrion.ui.runtime import WEB, preferences

DEFAULTS = {
    "move_mode": pg.K_x,
    "strike": pg.K_a,
    "skill": pg.K_s,
    "guard": pg.K_g,
    "wait": pg.K_SPACE,
    "wall": pg.K_w,
    "rest": pg.K_t,
}
LABELS = ("Move", "Attack", "Weapon skill", "Guard", "End turn", "Spearwall", "Rest")
ALLOWED = {ord(c) for c in "aeghijkostuwxyz"} | {pg.K_SPACE}
NUMBERED = dict(zip(range(pg.K_1, pg.K_7), tuple(DEFAULTS)[:6], strict=True))
SKIRMISH_MENU = pg.Rect(1140, 9, 124, 36)
DUEL_MENU = pg.Rect(578, 5, 124, 33)
BACK = pg.Rect(1184, 24, 68, 40)


def settings_path() -> Path:
    root = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".config")
    return root / "CarrionCompany" / "settings.json"


def key_name(key: int) -> str:
    return "Space" if key == pg.K_SPACE else chr(key).upper()


@dataclass
class Settings:
    muted: bool = False
    speed: int = 1
    embers: bool = True
    keys: dict[str, int] = field(default_factory=DEFAULTS.copy)

    def action(self, key: int | None) -> str | None:
        if key in NUMBERED:
            return NUMBERED[key]
        return next((name for name, code in self.keys.items() if key == code), None)

    def shortcut(self, index: int) -> str:
        name = tuple(DEFAULTS)[index]
        prefix = f"{index + 1} / " if index < 6 else ""
        return prefix + key_name(self.keys[name])

    @classmethod
    def load(cls) -> "Settings":
        try:
            data = json.loads(preferences() if WEB else settings_path().read_text(encoding="utf8"))
            if not isinstance(data, dict):
                return cls()
            s = cls(**data)
            if native.enabled and not WEB:
                return s if s.native_json() else cls()
            if (
                type(s.speed) is int
                and s.speed in (1, 2, 4)
                and type(s.muted) is bool
                and type(s.embers) is bool
                and isinstance(s.keys, dict)
                and s.keys.keys() == DEFAULTS.keys()
                and all(type(k) is int and k in ALLOWED for k in s.keys.values())
                and len(set(s.keys.values())) == len(DEFAULTS)
            ):
                return s
        except (OSError, TypeError, ValueError):
            pass
        return cls()

    def native_json(self) -> str | None:
        if (
            type(self.muted) is not bool or type(self.embers) is not bool
            or type(self.speed) is not int or not isinstance(self.keys, dict)
            or self.keys.keys() != DEFAULTS.keys()
            or not all(type(key) is int for key in self.keys.values())
        ):
            return None
        return native.settings(
            self.muted, self.speed, self.embers, [self.keys[name] for name in DEFAULTS]
        )

    def save(self) -> None:
        if WEB:
            preferences(json.dumps(asdict(self)))
            return
        payload = self.native_json() if native.enabled else json.dumps(asdict(self), indent=2)
        if payload is None:
            raise ValueError("Invalid settings")
        path = settings_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp_path = Path(tmp.name)
            tmp.write(payload.encode())
        try:
            tmp_path.replace(path)
        finally:
            tmp_path.unlink(missing_ok=True)


@cache
def icon_text(label: str) -> pg.Surface:
    font = pg.font.SysFont("Segoe UI", 14, bold=True)
    return font.render(label, True, (248, 225, 183))


def menu_icon(surface: pg.Surface, rect: pg.Rect, mouse: tuple[int, int]) -> None:
    edge = (247, 206, 131) if rect.collidepoint(mouse) else (176, 134, 77)
    pg.draw.rect(surface, (28, 31, 30), rect, border_radius=5)
    pg.draw.rect(surface, edge, rect, 1, border_radius=5)
    if rect != BACK:
        for offset in (-5, 0, 5):
            y = rect.centery + offset
            pg.draw.line(surface, edge, (rect.x + 9, y), (rect.x + 24, y), 2)
        text = icon_text("Menu")
        surface.blit(text, text.get_rect(center=(rect.x + 49, rect.centery)))
        rect = pg.Rect(rect.right - 47, rect.top + 5, 40, rect.h - 10)
        pg.draw.rect(surface, edge, rect, 1, border_radius=4)
    text = icon_text("Esc")
    surface.blit(text, text.get_rect(center=rect.center))
