"""Optional RUST-01 desktop backend. Synchronize the board only when its content changes."""

import atexit
import os
import sys
from functools import lru_cache
from pathlib import Path
from threading import RLock
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from random import Random
    from subprocess import Popen

    from carrion.combat.battlefield import Board

# Staged browser builds omit the Rust workspace, including in desktop smoke tests.
enabled = (
    sys.platform != "emscripten"
    and os.getenv("CARRION_RUST") == "1"
    and (Path(__file__).resolve().parents[3] / "rust" / "Cargo.toml").is_file()
)
_worker: "Popen[str] | None" = None
executable: Path | None = None
_lock = RLock()
_snapshot: tuple | None = None
Cell = tuple[int, int]
_CELLS = tuple(divmod(i, 16) for i in range(320))
_GROUND = {v: str(i) for i, v in enumerate(("Grass", "Woods", "Ridge", "Water", "Mud", "Rock"))}
_OBJECT = {
    v: str(i) for i, v in enumerate((None, "Tree", "House", "Cart", "Rock", "Shrub", "Wreck"))
}


def _id(p: Cell) -> str:
    return str(p[0] * 16 + p[1])


def close() -> None:
    global _worker, _snapshot
    with _lock:
        _snapshot = None
        if _worker is not None:
            with _worker:
                pass
            _worker = None


def _request(
    board: dict[Cell, str], op: str, start: Cell, limit: int, extra: list[str]
) -> list[str]:
    global _snapshot
    with _lock:
        current = (
            board,
            getattr(board, "heights", {}),
            getattr(board, "objects", {}),
            getattr(board, "roads", set()),
            getattr(board, "fences", set()),
        )
        fields = [op, _id(start), str(limit)]
        if current == _snapshot:
            return _exchange([*fields, "0", *extra])
        result = _exchange([*fields, "1", *_encode(board), *extra])
        _snapshot = tuple(part.copy() for part in current)
        return result


def _encode(board: dict[Cell, str]) -> list[str]:
    from carrion.combat.duel import LEVEL

    fields = []

    heights = getattr(board, "heights", {})
    objects = getattr(board, "objects", {})
    roads = getattr(board, "roads", ())
    fences = getattr(board, "fences", ())
    for p in _CELLS:
        fields.extend(
            (
                _GROUND[board[p]],
                _OBJECT[objects.get(p)],
                str(heights.get(p, LEVEL.get(board[p], 0))),
                str(int(p in roads)),
            )
        )
    fields.append(str(len(fences)))
    for a, b in fences:
        fields.extend((_id(a), _id(b)))
    return fields


def _exchange(fields: list[str]) -> list[str]:
    global _worker
    with _lock:
        if _worker is None:
            import subprocess

            name = "carrion_core.exe" if os.name == "nt" else "carrion_core"
            path = Path(__file__).resolve().parents[3] / "rust" / "target" / "release" / name
            _worker = subprocess.Popen(
                [executable or path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
                encoding="ascii",
            )
            atexit.register(close)
        assert _worker.stdin and _worker.stdout
        _worker.stdin.write(" ".join(fields) + "\n")
        _worker.stdin.flush()
        response = _worker.stdout.readline()
        if not response:
            raise RuntimeError("Rust battlefield worker stopped")
        return response.split()


def sight(board: "Board", start: Cell, radius: int) -> frozenset[Cell]:
    return frozenset(_CELLS[int(i)] for i in _request(board, "sight", start, radius, []))


def routes(
    board: dict[Cell, str], start: Cell, budget: int, stamina: int, wall: bool, excluded: set[Cell]
) -> dict[Cell, list[Cell]]:
    blocked = [_id(p) for p in excluded if p in board]
    extra = [str(stamina), str(int(wall)), str(len(blocked)), *blocked]
    result = {}
    for row in _request(board, "routes", start, budget, extra):
        target, *path = row.split(",")
        result[_CELLS[int(target)]] = [_CELLS[int(i)] for i in path]
    return result


def clear(board: "Board", a: Cell, b: Cell, units: set[Cell] | None, melee: bool) -> bool:
    blockers = [_id(p) for p in units or () if p in board]
    extra = [str(int(melee)), str(len(blockers)), *blockers]
    return _request(board, "clear", a, int(_id(b)), extra) == ["1"]


def cover(board: "Board", a: Cell, b: Cell) -> tuple[str, int]:
    result = _request(board, "cover", a, int(_id(b)), [])
    return (result[0], int(result[1])) if result else ("", 0)


def ray(a: Cell, b: Cell) -> tuple[Cell, ...]:
    rows = _exchange(["ray", *map(str, (*a, *b))])
    return tuple((int(x), int(y)) for x, y in (row.split(",") for row in rows))


@lru_cache(maxsize=128)
def vision(kind: str, suit: str, custom: bool) -> int:
    # Unknown names use the core's default rule. Keep whitespace out of the protocol.
    def token(value: str) -> str:
        return value if value and value.isascii() and value.isalpha() else "_"

    return int(_exchange(["vision", token(kind), token(suit), str(int(custom))])[0])


def generate(
    board: "Board", index: int, fallback: bool, terrain: "Random", deployment: "Random"
) -> tuple[list[Cell], list[Cell]] | None:
    """Supply the versioned Python random streams without changing saved seeds."""
    size = 1024
    land = _words(terrain, size)
    spawn = _words(deployment, 64)
    while True:
        data = _exchange(["generate", str(index), str(int(fallback)), *land, "|", *spawn])
        if data != ["more"]:
            break
        land.extend(_words(terrain, size))
        spawn.extend(_words(deployment, 64))
        size *= 2
    if data == ["retry"]:
        return None
    rows = iter(data)
    ground = tuple(_GROUND)
    objects = tuple(_OBJECT)
    for p in _CELLS:
        kind, height, road = map(int, next(rows).split(":"))
        board[p] = ground[kind]
        board.heights[p] = height
        if road:
            board.roads.add(p)
    for _ in range(int(next(rows))):
        cell, anchor, kind = map(int, next(rows).split(":"))
        name = objects[kind]
        assert name is not None
        board.objects[_CELLS[cell]] = name
        board.anchors[_CELLS[cell]] = _CELLS[anchor]
    for _ in range(int(next(rows))):
        a, b = map(int, next(rows).split(":"))
        board.fences.add((_CELLS[a], _CELLS[b]))
    cells = [_CELLS[int(i)] for i in rows]
    if len(cells) != 16:
        raise ValueError("Invalid Rust deployment")
    return cells[:8], cells[8:]


@lru_cache(maxsize=8192)
def attack(
    source: str, target: str, base: int, guard: bool, diff: int, power: int
) -> tuple[int, int]:
    hit, raw = _exchange(
        [
            "attack",
            _GROUND[source],
            _GROUND[target],
            str(base),
            str(int(guard)),
            str(diff),
            str(power),
        ]
    )
    return int(hit), int(raw)


@lru_cache(maxsize=8192)
def mitigate(
    raw: int,
    resistance: int,
    penetration: int,
    durability: int,
    remaining: int,
    shield: int,
    blunt: bool,
) -> tuple[int, int, int]:
    args = raw, resistance, penetration, durability, remaining, shield, int(blunt)
    hp, wear, blocked = _exchange(["mitigate", *map(str, args)])
    return int(hp), int(wear), int(blocked)


@lru_cache(maxsize=8192)
def attack_value(*values: int) -> float:
    return float(_exchange(["value", *map(str, values)])[0])


def report(values: list[int]) -> list[str]:
    return _exchange(["report", *map(str, values)])


def initiative(values: list[int]) -> list[tuple[int, int]]:
    rows = _exchange(["initiative", *map(str, values)])
    return [(int(i), int(score)) for i, score in (r.split(",") for r in rows)]


def targets(values: list[int]) -> list[int]:
    return list(map(int, _exchange(["targets", *map(str, values)])))


@lru_cache(maxsize=8192)
def forecast(*values: int) -> tuple[int, int, int, int]:
    hit, block, raw, prevented = _exchange(["forecast", *map(str, values)])
    return int(hit), int(block), int(raw), int(prevented)


@lru_cache(maxsize=12)
def tone(hz: int, rate: int, channels: int) -> bytes:
    mono = bytes.fromhex("".join(_exchange(["tone", str(hz), str(rate)])))
    return b"".join(mono[i : i + 2] * channels for i in range(0, len(mono), 2))


def settings(muted: bool, speed: int, embers: bool, keys: list[int]) -> str | None:
    fields = ["settings", str(muted).lower(), str(speed), str(embers).lower(), *map(str, keys)]
    result = _exchange(fields)
    return result[0] if result else None


@lru_cache(maxsize=16)
def points(height: int) -> tuple[Cell, ...]:
    rows = _exchange(["points", str(height)])
    return tuple((int(x), int(y)) for x, y in (row.split(",") for row in rows))


def pick(board: dict[Cell, str], mouse: tuple[float, float]) -> Cell | None:
    result = _request(board, "pick", (0, 0), 0, [str(v) for v in mouse])
    return _CELLS[int(result[0])] if result else None


def _words(rng: "Random", count: int) -> list[str]:
    import struct

    return [str(n) for (n,) in struct.iter_unpack("<I", rng.randbytes(4 * count))]


def classic(rng: "Random") -> tuple[dict[Cell, str], list[Cell], list[Cell]]:
    words = _words(rng, 1024)
    while True:
        data = _exchange(["classic", *words])
        if data != ["more"]:
            break
        words.extend(_words(rng, len(words)))
    ground = tuple(_GROUND)
    tiles = {p: ground[int(t)] for p, t in zip(_CELLS, data[:320], strict=True)}
    starts = [_CELLS[int(i)] for i in data[320:]]
    return tiles, starts[:6], starts[6:]
