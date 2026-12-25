"""Browser adapters kept outside combat and rendering."""

import asyncio
import os
import sys

import pygame as pg

WEB = sys.platform == "emscripten"
KEY = "carrion.settings.v1"


def autobattle_enabled() -> bool:
    return not WEB and os.environ.get("CARRION_TEST_AUTOBATTLE") == "1"


async def frame(clock: pg.time.Clock) -> float:
    if WEB:
        await asyncio.sleep(0)
        return min(clock.tick(), 100) / 1000
    return clock.tick(60) / 1000


def preferences(value: str | None = None) -> str:
    """Bridge Pygbag storage errors to the same UI path as disk errors."""
    try:
        from platform import window

        storage = window.localStorage
        if value is None:
            return storage.getItem(KEY) or "{}"
        storage.setItem(KEY, value)
        return value
    except Exception as exc:
        raise OSError("Browser storage unavailable") from exc


class FieldDrag:
    """Separate a battlefield click from a captured left-button drag in HUD coordinates."""

    def __init__(self) -> None:
        self.origin: pg.Vector2 | None = None
        self.previous = pg.Vector2()
        self.dragging = False
        self.turn: object = None

    def route(
        self, event: pg.event.Event, pos: tuple[int, int], field: pg.Rect, turn: object
    ) -> tuple[bool, pg.Vector2]:
        """Return a click and camera displacement. HUD presses remain immediate."""
        zero = pg.Vector2()
        if event.type in (pg.KEYDOWN, pg.WINDOWFOCUSLOST, pg.MOUSEWHEEL, pg.MOUSEBUTTONDOWN):
            self.origin = None
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if not field.collidepoint(pos):
                return True, zero
            self.origin = pg.Vector2(pos)
            self.previous.update(pos)
            self.dragging = False
            self.turn = turn
        release = event.type == pg.MOUSEBUTTONUP and event.button == 1
        if self.origin is None or not (release or event.type == pg.MOUSEMOTION):
            return False, zero
        if not release and not event.buttons[0]:
            self.origin = None
            return False, zero
        self.dragging |= self.origin.distance_squared_to(pos) >= 36
        delta = self.previous - pos if self.dragging else zero
        if self.dragging:
            self.previous.update(pos)
        if release:
            self.origin = None
            return not self.dragging and turn == self.turn and field.collidepoint(pos), delta
        return False, delta
