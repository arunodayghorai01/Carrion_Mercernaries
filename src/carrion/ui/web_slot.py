"""Pygbag quickslot bridge. Only the campaign map calls this while paused."""

import asyncio
import json
from itertools import count
from pathlib import Path
from typing import TYPE_CHECKING

from carrion.campaign.browser_save import recover, validate
from carrion.campaign.snapshot import Incompatible, decode

if TYPE_CHECKING:
    from .atlas import Atlas

_ids = count(1)


async def request(**payload: object) -> list[dict] | int | str | None:
    from platform import window

    token = next(_ids)
    window.valeReply = ""
    window.valeQuick(json.dumps(dict(payload, id=token)))
    while True:
        await asyncio.sleep(0)
        raw = window.valeReply
        if raw:
            reply = json.loads(raw)
            if reply["id"] == token:
                if reply.get("error"):
                    raise OSError("Browser slot unavailable or changed")
                return reply["result"]


async def exchange(atlas: "Atlas", action: str) -> None:
    if action == "Export":
        body = atlas.snapshot().encode()
        decode(body)
        result = await request(transfer="export", body=body)
        atlas.notice = "Download requested" if result == "download" else "Export cancelled"
        return
    if action == "Import":
        raw = await request(transfer="import")
        if raw is None:
            atlas.notice = "Import cancelled"
            return
        if not isinstance(raw, str) or len(raw.encode("utf8")) >= 200000:
            raise ValueError("Invalid campaign file")
        atlas.restore(decode(raw), False)
        atlas.saved_state = ""
        atlas.notice = "Imported and paused. Press S to save."
        return
    kind = "auto" if action in ("Autosave", "Resume") else "quick"
    rows = await request(kind=kind)
    if not isinstance(rows, list):
        raise TypeError("Invalid response")
    if action in ("Load", "Resume"):
        result = recover(rows, kind)
        if result is None:
            atlas.notice = "No autosave found" if kind == "auto" else "No quicksave found"
        else:
            atlas.restore(result.snapshot, result.revision != result.head_revision)
        return
    if action not in ("Save", "Autosave"):
        raise ValueError("Invalid action")
    body = atlas.snapshot().encode()
    if not validate(body):
        raise ValueError("Invalid snapshot")
    valid = [body] + [r["body"] for r in rows if validate(r.get("body"))]
    expected = rows[0]["revision"] if rows else 0
    if type(expected) is not int or expected < int(bool(rows)):
        raise ValueError("Invalid revision")
    revision = await request(kind=kind, body=body, valid=valid, expected=expected)
    if type(revision) is not int or revision <= expected:
        raise ValueError("Missing commit")
    atlas.saved_state = body
    if kind == "quick":
        atlas.notice = "Campaign saved"


async def quickslot(atlas: "Atlas", action: str) -> bool:
    try:
        from platform import window

        script = Path(__file__).resolve().parents[3] / "tools/campaign_store.js"
        window.eval(script.read_text(encoding="utf8"))
        if action in ("Import", "Export"):
            await exchange(atlas, action)
        else:
            await asyncio.wait_for(exchange(atlas, action), timeout=10)
    except Incompatible:
        error = "Unsupported save version"
    except TimeoutError:
        error = action + " timed out. Check the slot before retrying."
    except (ValueError, OSError):
        error = action + " failed. Check the file or browser storage."
    except Exception:  # noqa: BLE001 - JS proxy errors vary by browser
        error = action + " failed. Check browser storage."
    else:
        return True
    atlas.notice = error
    if atlas.visit is not None:
        atlas.visit.notice = error
    return False


async def flush(atlas: "Atlas") -> None:
    if atlas.web_dirty:
        atlas.web_dirty = False
        await quickslot(atlas, "Autosave")
