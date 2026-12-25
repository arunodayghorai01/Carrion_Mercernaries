"""Exchange validated Blackwater snapshots without replacing existing files or slots."""

import argparse
import sqlite3
from pathlib import Path

from carrion.campaign.desktop_save import latest, save_manual
from carrion.campaign.snapshot import decode
from carrion.ui.controls import settings_path


def export_latest(database: Path, destination: Path) -> bool:
    state, recovered = latest(database)
    body = state.encode()
    decode(body)
    with destination.open("x", encoding="utf-8") as stream:
        stream.write(body)
    return recovered


def import_slot(database: Path, source: Path, name: str) -> None:
    with source.open("rb") as stream:
        raw = stream.read(200000)
    if len(raw) >= 200000:
        raise ValueError("Campaign file too large")
    state = decode(raw.decode("utf-8"))
    save_manual(database, state, "blackwater-vale", name)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("export").add_argument("path", type=Path)
    restore = commands.add_parser("import")
    restore.add_argument("path", type=Path)
    restore.add_argument("name")
    args = parser.parse_args()
    database = settings_path().with_name("blackwater.sqlite3")
    try:
        if args.action == "export":
            if export_latest(database, args.path):
                print("Skipped unreadable saves and exported a recovered revision.")
            else:
                print("Exported latest campaign.")
        else:
            import_slot(database, args.path, args.name)
            print("Imported into a new manual slot.")
    except (OSError, sqlite3.Error, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
