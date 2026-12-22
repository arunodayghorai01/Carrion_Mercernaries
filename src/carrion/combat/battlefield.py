"""Seeded skirmish boards. Classic battles continue to use the old surface map."""

import itertools
from functools import lru_cache
from random import Random

from carrion.combat import native
from carrion.combat.duel import BOARD, COST, Cell, Fighter, adjacent, distance
from carrion.combat.gear import Cover

PRESETS = (
    "Merchant's Road",
    "Greenfields",
    "Blackwood Forest",
    "Crow's End Village",
    "Golden Harvest",
)
MODES = (*PRESETS, "Random", "Classic")
VERSION = 1
SOLID = {"Tree", "House", "Cart", "Rock"}
SIGHT = {"Peasant": 6, "Swordsman": 7, "Spearman": 7, "Axeman": 6, "Archer": 9}
ARMOUR_SIGHT = {"Unarmoured": 1, "Chainmail": -1, "Brigandine": -1, "Plate": -2}


def vision(f: Fighter) -> int:
    if native.enabled:
        return native.vision(f.kind, f.suit, bool(f.design))
    return SIGHT.get(f.kind, 8 if f.design else 7) + ARMOUR_SIGHT.get(f.suit, 0)


def edge(a: Cell, b: Cell) -> tuple[Cell, Cell]:
    return (a, b) if a < b else (b, a)


@lru_cache(maxsize=100000)
def ray(a: Cell, b: Cell) -> tuple[Cell, ...]:
    """Integer cube interpolation with a canonical direction for tied edges."""
    if native.enabled:
        return native.ray(a, b)
    if b < a:
        return ray(b, a)[::-1]
    n = distance(a, b)
    if not n:
        return (a,)

    def cube(p: Cell):
        x = p[0] - p[1] // 2
        return x, p[1], -x - p[1]

    start, end = cube(a), cube(b)
    cells = []
    for k in range(n + 1):
        v = [u * (n - k) + w * k for u, w in zip(start, end, strict=True)]
        r = [(2 * x + n) // (2 * n) for x in v]
        axis = max(range(3), key=lambda j: abs(r[j] * n - v[j]))
        r[axis] -= sum(r)
        cells.append((r[0] + r[1] // 2, r[1]))
    return tuple(cells)


class Board(dict[Cell, str]):
    def __init__(self, preset: str):
        super().__init__(dict.fromkeys(sorted(BOARD), "Grass"))
        self.preset = preset
        self.heights = dict.fromkeys(self, 0)
        self.objects: dict[Cell, str] = {}
        self.anchors: dict[Cell, Cell] = {}
        self.fences: set[tuple[Cell, Cell]] = set()
        self.roads: set[Cell] = set()
        self.views: dict[tuple[Cell, int], frozenset[Cell]] = {}

    def place(self, kind: str, cells: list[Cell]) -> None:
        if (
            not cells
            or len(set(cells)) != len(cells)
            or any(p not in self or p in self.objects or p in self.roads for p in cells)
        ):
            raise ValueError("Invalid object footprint")
        for p in cells:
            self.objects[p] = kind
            self.anchors[p] = cells[0]
            if kind in SOLID:
                self[p] = "Rock"
        self.views.clear()

    def step(self, a: Cell, b: Cell) -> int:
        base = 1 if a in self.roads and b in self.roads else COST[self[b]]
        base += {"Shrub": 1, "Wreck": 2}.get(self.objects.get(b), 0)
        return base * (2 if self.heights[b] > self.heights[a] else 1)

    def cover(self, origin: Cell, target: Cell) -> Cover:
        """Partial protection on a legal bow shot. Obstruction is checked separately."""
        if native.enabled:
            source, penalty = native.cover(self, origin, target)
            return (
                Cover(source, penalty, self.heights[origin] > self.heights[target])
                if source
                else Cover()
            )
        if origin == target:
            return Cover()
        if self.objects.get(target) == "Wreck":
            source, penalty = "Wreck", 20
        elif edge(ray(origin, target)[-2], target) in self.fences:
            source, penalty = "Fence", 10
        else:
            return Cover()
        higher = self.heights[origin] > self.heights[target]
        return Cover(source, penalty // 2 if higher else penalty, higher)

    def clear(
        self, a: Cell, b: Cell, *, units: set[Cell] | None = None, melee: bool = False
    ) -> bool:
        if native.enabled and a in self and b in self:
            return native.clear(self, a, b, units, melee)
        line = ray(a, b)
        n = len(line) - 1
        if melee and any(edge(p, q) in self.fences for p, q in itertools.pairwise(line)):
            return False
        for i, p in enumerate(line[1:-1], 1):
            if p not in self or units and p in units:
                return False
            top = self.heights[p] + {"Tree": 4, "House": 4, "Cart": 2, "Rock": 2}.get(
                self.objects.get(p), 0
            )
            if top * n >= (self.heights[a] + 1) * (n - i) + (self.heights[b] + 1) * i:
                return False
        return True

    def sight(self, p: Cell, radius: int) -> frozenset[Cell]:
        key = (p, radius)
        if native.enabled and key not in self.views:
            self.views[key] = native.sight(self, p, radius)
        if key not in self.views:
            self.views[key] = frozenset(
                q for q in self if distance(p, q) <= radius and self.clear(p, q)
            )
        return self.views[key]

    def describe(self, p: Cell) -> str:
        kind = self.objects.get(p, "Road" if p in self.roads else self[p])
        name = {"House": "Ruined house", "Cart": "Covered cart", "Wreck": "Broken cart"}.get(
            kind, kind
        )
        detail = ""
        if kind == "Wreck":
            detail = " / Wreck cover"
        elif any(p in border for border in self.fences):
            detail = " / Fence edge"
        return f"{name}   /   Height {self.heights[p]:+}{detail}"


def connected(board: Board) -> bool:
    free = {p for p in board if board[p] != "Rock"}
    if not free:
        return False
    todo = [free.pop()]
    while todo:
        for q in adjacent(todo.pop(), board):
            if q in free:
                free.remove(q)
                todo.append(q)
    return not free


def generate_field(seed: int, preset: str) -> tuple[Board, list[Cell], list[Cell]]:
    if preset == "Random":
        preset = Random(f"preset:{seed}").choice(PRESETS)
    if preset not in PRESETS:
        raise ValueError("Unknown battlefield")
    for attempt in range(13):
        rng = Random(
            f"terrain:{VERSION}:{preset}:{seed}:{attempt}" if attempt < 12 else f"fallback:{preset}"
        )
        b = Board(preset)
        index = PRESETS.index(preset)
        if native.enabled:
            deployment = Random(f"deploy:{VERSION}:{preset}:{seed}")
            result = native.generate(b, index, attempt == 12, rng, deployment)
            if result is None:
                continue
            return b, *result
        y = rng.randint(6, 9)
        if index != 1:
            b.roads.update((x, y) for x in range(20))
        if index in (3, 4):
            b.roads.update((10, j) for j in range(16))
        for _ in range(6):
            center = (rng.randrange(20), rng.randrange(16))
            for p in b:
                if p not in b.roads and distance(p, center) <= 1:
                    b.heights[p] = 1
        for _ in range(8):
            p = (rng.randrange(20), rng.randrange(16))
            if p not in b.roads and not b.heights[p]:
                b[p] = rng.choice(("Water", "Mud"))
                if b[p] == "Water":
                    b.heights[p] = -1

        def obj(kind: str, x: int, row: int, width: int = 1, height: int = 1, board=b) -> None:
            cells = [(x + i, row + j) for i in range(width) for j in range(height)]
            for p in cells:
                board[p] = "Grass"
                board.heights[p] = 0
            board.place(kind, cells)

        if index in (0, 3, 4):
            obj("Cart", 6, y - 1, 2)
            obj("Wreck", 12, y + 1, 2)
            if index == 0:
                obj("House", 11, y - 4, 3, 2)
            if index == 3:
                for x in (4, 8, 11, 15):
                    for row in (y - 4, y + 2):
                        obj("House", x, row, 2, 2)
            if index == 4:
                obj("House", 6, y - 4, 3, 2)
                obj("House", 12, y + 3, 3, 2)
            for x in [5, 8, 11, 14] if index == 4 else [8, 14]:
                for row in range(y - 4, y + 5):
                    if row in (y, y + 2):
                        continue
                    a = (x, row)
                    for q in adjacent(a, b):
                        if (
                            q[0] == x + 1
                            and q[1] not in (y, y + 2)
                            and b[a] != "Rock"
                            and q not in b.roads
                            and a not in b.roads
                        ):
                            b.fences.add(edge(a, q))
        candidates = [
            p
            for p in b
            if p not in b.roads
            and p not in b.objects
            and b[p] == "Grass"
            and 0 < p[1] < 15
            and 0 < p[0] < 19
            and p[1] != y
        ]
        rng.shuffle(candidates)
        if attempt < 12:
            centers = candidates[: (12 if index == 2 else 5)]
            candidates.sort(key=lambda p: min(distance(p, c) for c in centers))
            for _ in range((19, 8, 64, 10, 12)[index]):
                b.place("Tree", [candidates.pop(0)])
            rng.shuffle(candidates)
            for _ in range(5):
                b.place("Rock", [candidates.pop()])
        else:
            b.fences.clear()
            b.place("Tree", [candidates.pop()])
        for _ in range(22):
            b.place("Shrub", [candidates.pop()])
        if not connected(b):
            continue
        zones = [
            [
                p
                for p in b
                if p[0] in zone and 3 <= p[1] <= 12 and p not in b.objects and b[p] != "Water"
            ]
            for zone in (range(1, 5), range(15, 19))
        ]
        if min(map(len, zones)) < 8:
            continue
        deploy = Random(f"deploy:{VERSION}:{preset}:{seed}")
        return b, deploy.sample(zones[0], 8), deploy.sample(zones[1], 8)
    raise ValueError("No valid battlefield")
