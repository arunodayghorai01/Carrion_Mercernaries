"""Local desktop campaign saves. Import only on desktop."""

import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from .snapshot import Incompatible, Snapshot, decode

QUICK = "CREATE TABLE IF NOT EXISTS quicksave (revision INTEGER PRIMARY KEY, body TEXT NOT NULL)"


def load(path: Path) -> tuple[Snapshot, bool]:
    if not path.is_file():
        raise FileNotFoundError(path)
    with closing(sqlite3.connect(path, timeout=1)) as db:
        rows = db.execute("SELECT body FROM quicksave ORDER BY revision DESC LIMIT 2")
        for i, (body,) in enumerate(rows):
            try:
                return decode(body), bool(i)
            except Incompatible:
                raise
            except ValueError:
                continue
    raise ValueError("No readable revision")


def save(path: Path, state: Snapshot) -> None:
    body = state.encode()
    decode(body)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=1)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(QUICK)
        keep = 0
        for rev, old in db.execute(
            "SELECT revision,body FROM quicksave ORDER BY revision DESC LIMIT 2"
        ):
            try:
                decode(old)
                keep = rev
                break
            except Incompatible:
                raise
            except ValueError:
                continue
        current = db.execute("INSERT INTO quicksave(body) VALUES (?)", (body,)).lastrowid
        db.execute("DELETE FROM quicksave WHERE revision NOT IN (?,?)", (current, keep))
        _record(db, "quicksave", current)


@dataclass(frozen=True)
class ManualSave:
    campaign: str
    name: str
    head: int
    saved_utc: str
    state: Snapshot
    recovered: bool
    automatic: bool = False
    quick: bool = False

    @property
    def manual(self) -> bool:
        return not (self.quick or self.automatic)


def _manual(db: sqlite3.Connection, campaign: str, name: str) -> ManualSave:
    rows = db.execute(
        "SELECT revision,saved_utc,body FROM manual WHERE campaign=? AND name=? "
        "ORDER BY revision DESC LIMIT 2",
        (campaign, name),
    )
    head = None
    for revision, stamp, body in rows:
        if head is None:
            head = revision
        try:
            return ManualSave(campaign, name, head, stamp, decode(body), revision != head)
        except Incompatible:
            raise
        except ValueError:
            continue
    raise ValueError("No readable manual revision")


def manuals(path: Path, campaign: str) -> list[ManualSave]:
    """Readable slots for one campaign, with metadata taken from the restored state."""
    if not path.is_file():
        return []
    with closing(sqlite3.connect(path, timeout=1)) as db:
        db.execute("BEGIN")
        if not db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='manual'"
        ).fetchone():
            return []
        result = []
        for (name,) in db.execute(
            "SELECT DISTINCT name FROM manual WHERE campaign=? ORDER BY name", (campaign,)
        ):
            try:
                result.append(_manual(db, campaign, name))
            except ValueError:
                continue
        return sorted(result, key=lambda slot: slot.saved_utc, reverse=True)


def save_manual(
    path: Path, state: Snapshot, campaign: str, name: str, *, expected_head: int | None = None
) -> None:
    """Create only unless the caller confirms the exact revision it inspected."""
    for key in (campaign, name):
        if not key.isprintable() or not 1 <= len(key) <= 64 or key != key.strip():
            raise ValueError("Invalid campaign or slot name")
    body = state.encode()
    decode(body)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=1)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(QUICK)
        db.execute(
            "CREATE TABLE IF NOT EXISTS manual (revision INTEGER PRIMARY KEY AUTOINCREMENT,"
            "campaign TEXT NOT NULL,name TEXT NOT NULL,saved_utc TEXT NOT NULL,body TEXT NOT NULL)"
        )
        key_pair = (campaign, name)
        rows = db.execute(
            "SELECT revision,body FROM manual WHERE campaign=? AND name=? "
            "ORDER BY revision DESC LIMIT 2",
            key_pair,
        ).fetchall()
        if expected_head != (rows[0][0] if rows else None):
            raise FileExistsError("Slot changed or overwrite not confirmed")
        keep = 0
        for revision, old in rows:
            try:
                decode(old)
                keep = revision
                break
            except Incompatible:
                raise
            except ValueError:
                continue
        current = db.execute(
            "INSERT INTO manual(campaign,name,saved_utc,body) "
            "VALUES (?,?,strftime('%Y-%m-%dT%H:%M:%fZ','now'),?)",
            (*key_pair, body),
        ).lastrowid
        db.execute(
            "DELETE FROM manual WHERE campaign=? AND name=? AND revision NOT IN (?,?)",
            (*key_pair, current, keep),
        )
        _record(db, "manual", current)


def _record(db: sqlite3.Connection, kind: str, revision: int | None) -> None:
    """Order writes inside the writer transaction, independent of clock changes."""
    db.execute(
        "CREATE TABLE IF NOT EXISTS history (seq INTEGER PRIMARY KEY AUTOINCREMENT,"
        "kind TEXT NOT NULL, revision INTEGER NOT NULL, saved_utc TEXT NOT NULL,"
        "UNIQUE(kind, revision))"
    )
    db.execute(
        "INSERT INTO history(kind,revision,saved_utc) "
        "VALUES(?,?,strftime('%Y-%m-%dT%H:%M:%fZ','now'))",
        (kind, revision),
    )
    db.execute(
        f"DELETE FROM history WHERE kind=? AND revision NOT IN (SELECT revision FROM {kind})",
        (kind,),
    )


def autosave(path: Path, state: Snapshot, campaign: str) -> None:
    body = state.encode()
    decode(body)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=1)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(QUICK)
        db.execute(
            "CREATE TABLE IF NOT EXISTS autosave (revision INTEGER PRIMARY KEY AUTOINCREMENT,"
            "campaign TEXT NOT NULL, body TEXT NOT NULL)"
        )
        current = db.execute(
            "INSERT INTO autosave(campaign,body) VALUES(?,?)", (campaign, body)
        ).lastrowid
        db.execute(
            "DELETE FROM autosave WHERE campaign=? AND revision NOT IN "
            "(SELECT revision FROM autosave WHERE campaign=? ORDER BY revision DESC LIMIT 3)",
            (campaign, campaign),
        )
        _record(db, "autosave", current)


def latest(path: Path) -> tuple[Snapshot, bool]:
    """Read all slot types in a single consistent transaction, newest commit first."""
    if not path.is_file():
        raise FileNotFoundError(path)
    with closing(sqlite3.connect(path, timeout=1)) as db:
        db.execute("BEGIN")
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        queries = []
        for kind in ("quicksave", "manual", "autosave"):
            if kind not in tables:
                continue
            # Old quicksaves have no timestamp. Prefer dated manual saves over them.
            stamp = "s.saved_utc" if kind == "manual" else "''"
            seq, join = "0", ""
            if "history" in tables:
                seq = "coalesce(h.seq,0)"
                join = f" LEFT JOIN history h ON h.kind='{kind}' AND h.revision=s.revision"
            queries.append(
                f"SELECT {seq} AS num,{stamp} AS stamp,s.revision,s.body FROM {kind} s{join}"
            )
        if queries:
            sql = " UNION ALL ".join(queries) + " ORDER BY num DESC,stamp DESC,3 DESC"
            for index, (_, _, _, body) in enumerate(db.execute(sql)):
                try:
                    return decode(body), bool(index)
                except ValueError:
                    continue
    raise ValueError("No compatible campaign save")


def slots(path: Path, campaign: str) -> list[ManualSave]:
    rows = manuals(path, campaign)
    if not path.is_file():
        return rows
    with closing(sqlite3.connect(path, timeout=1)) as db:
        db.execute("BEGIN")
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "quicksave" in tables and campaign == "blackwater-vale":
            head = None
            for rev, body in db.execute(
                "SELECT revision,body FROM quicksave ORDER BY revision DESC LIMIT 2"
            ):
                if head is None:
                    head = rev
                try:
                    state = decode(body)
                except Incompatible:
                    break
                except ValueError:
                    continue
                stamp = None
                if "history" in tables:
                    stamp = db.execute(
                        "SELECT saved_utc FROM history WHERE kind='quicksave' AND revision=?",
                        (rev,),
                    ).fetchone()
                rows.append(ManualSave(
                    campaign, "Quicksave", head, stamp[0] if stamp else "", state,
                    rev != head, quick=True,
                ))
                break
        if "autosave" not in tables:
            return rows
        for rev, stamp, body in db.execute(
            "SELECT a.revision,h.saved_utc,a.body FROM autosave a JOIN history h "
            "ON h.kind='autosave' AND h.revision=a.revision WHERE a.campaign=? ORDER BY a.revision DESC",
            (campaign,),
        ):
            try:
                state = decode(body)
            except ValueError:
                continue
            rows.append(ManualSave(campaign, f"Autosave #{rev}", rev, stamp, state, False, True))
    return rows
