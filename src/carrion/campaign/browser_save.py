"""Python boundary for newest-first IndexedDB records from campaign_store.js."""

from dataclasses import dataclass

from .snapshot import Incompatible, Snapshot, decode


@dataclass(frozen=True)
class Recovery:
    snapshot: Snapshot
    revision: int
    head_revision: int


def validate(body: str) -> bool:
    """Reject corruption but abort rotation if a newer format is encountered."""
    try:
        decode(body)
    except Incompatible:
        raise
    except ValueError:
        return False
    return True


def recover(rows: list[dict], kind: str, slot: str = "") -> Recovery | None:
    """Return None for an empty slot. Preserve the head for overwrite checks."""
    if kind not in ("manual", "quick", "auto") or (
        not slot.strip() if kind == "manual" else slot != ""
    ):
        raise ValueError("Invalid slot")
    head = previous = None
    for row in rows:
        if row.get("kind") != kind or row.get("slot") != slot:
            continue
        revision = row.get("revision")
        if type(revision) is not int or revision <= 0 or (
            previous is not None and revision >= previous
        ):
            raise ValueError("Invalid revision order")
        if head is None:
            head = revision
        previous = revision
        try:
            snapshot = decode(row.get("body"))
        except Incompatible:
            raise
        except ValueError:
            continue
        return Recovery(snapshot, revision, head)
    if head is not None:
        raise ValueError("No valid revision in slot")
    return None
