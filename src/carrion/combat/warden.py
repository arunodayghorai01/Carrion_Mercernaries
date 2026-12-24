"""Validated Fen Warden preset. Existing fighters retain their own immutable snapshot."""

import json
import re
from dataclasses import dataclass
from pathlib import Path

from carrion.combat.gear import ARMOUR, SHIELDS

WARDEN = "Fen Warden"
FILE = Path(__file__).resolve().parents[3] / "data/fen_warden.json"


@dataclass(frozen=True)
class Design:
    hp: int = 16
    weapon: str = "Axe"
    armour: str = "Leather"
    shield: str = "Wood"
    rage_bonus: int = 1
    cloak: str = "#20695F"
    shadow: str = "#10373F"
    trim: str = "#E3B56E"
    mask: str = "#CDE8DC"
    glow: str = "#71FFE0"
    antlers: bool = True
    crest: tuple[str, ...] = (
        "...#...",
        "#..#..#",
        ".#.#.#.",
        "..###..",
        "...#...",
        "...#...",
        "..###..",
    )


def read_design(path: Path) -> Design:
    obj = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(obj, dict) or set(obj) != set(Design.__dataclass_fields__):
        raise ValueError("Keep all original field names")
    for key, low, high in (("hp", 1, 99), ("rage_bonus", 0, 9)):
        if type(obj[key]) is not int or not low <= obj[key] <= high:
            raise ValueError(f"{key} must be {low}-{high}")
    if obj["weapon"] == "Sword":  # Legacy preset
        obj["weapon"] = "Claymore"
    if obj["weapon"] == "Claymore":
        obj["shield"] = "None"
    for key, values in (
        ("weapon", ("Claymore", "Short sword", "Axe", "Mace")),
        ("armour", ARMOUR),
        ("shield", SHIELDS),
    ):
        if not isinstance(obj[key], str) or obj[key] not in values:
            raise ValueError(f"Invalid {key}")
    if obj["weapon"] == "Short sword" and obj["shield"] == "None":
        raise ValueError("Shield Bash needs a shield")
    for key in ("cloak", "shadow", "trim", "mask", "glow"):
        if not isinstance(obj[key], str) or not re.fullmatch("#[a-fA-F0-9]{6}", obj[key]):
            raise ValueError(f"Use #RRGGBB for {key}")
    if type(obj["antlers"]) is not bool:
        raise ValueError("Antlers must be true or false")
    grid = obj["crest"]
    if (
        not isinstance(grid, list)
        or len(grid) != 7
        or not all(isinstance(row, str) and re.fullmatch("[.#]{7}", row) for row in grid)
    ):
        raise ValueError("Crest needs 7 rows of 7 dots or # marks")
    obj["crest"] = tuple(grid)
    return Design(**obj)


current = Design()


def reload_design() -> str:
    global current
    try:
        current = read_design(FILE)
    except (OSError, ValueError) as error:
        return "Kept previous design. " + str(error)[:75]
    return "Fen Warden reloaded"


status = reload_design()
