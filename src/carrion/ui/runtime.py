"""Browser adapters kept outside combat and rendering."""

import asyncio
import sys

import pygame as pg

WEB = sys.platform == "emscripten"
KEY = "carrion.settings.v1"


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
