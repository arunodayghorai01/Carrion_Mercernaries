from dataclasses import dataclass, field
from heapq import heappop, heappush
from random import Random

Cell = tuple[int, int]
BOARD = {(x, y) for y in range(16) for x in range(20)}
ROCKS = {
    (2, 1),
    (6, 5),
    (4, 2),
    (4, 4),
    (1, 5),
    (7, 1),
    (11, 2),
    (14, 3),
    (17, 1),
    (16, 6),
    (10, 5),
    (9, 9),
    (5, 9),
    (3, 11),
    (2, 14),
    (7, 13),
    (11, 12),
    (15, 10),
    (18, 9),
    (14, 14),
    (17, 13),
    (12, 10),
    (18, 5),
    (2, 7),
}


def adjacent(p: Cell):
    x, y = p
    for a in (-1, 1):
        for q in [(x + a, y), (x, y + a), (x + 2 * (y % 2) - 1, y + a)]:
            if q in BOARD and q not in ROCKS:
                yield q


@dataclass(frozen=True)
class Unit:
    hp: int
    armour: int
    damage: int
    reach: int


UNITS = {
    "Peasant": Unit(9, 1, 3, 1),
    "Swordsman": Unit(10, 2, 4, 1),
    "Spearman": Unit(10, 1, 3, 2),
    "Axeman": Unit(12, 0, 5, 1),
    "Archer": Unit(8, 0, 3, 4),
}


@dataclass(frozen=True)
class Skill:
    name: str
    ap: int
    minimum: int
    reach: int
    aim: int
    power: int
    effect: str


SKILLS = {
    "Peasant": Skill(
        "Shield Bash", 4, 1, 1, 0, -1, "-1 base damage. On hit, enemy loses 2 AP next turn."
    ),
    "Swordsman": Skill("Feint", 4, 1, 1, 15, 0, "+15 accuracy. Bypasses guard."),
    "Spearman": Skill("Long Thrust", 4, 2, 3, 0, 1, "+1 base damage. Reaches three hexes."),
    "Axeman": Skill("Cleave", 6, 1, 1, -10, 3, "+3 base damage. -10 accuracy."),
    "Archer": Skill("Aimed Shot", 6, 2, 6, 15, 1, "+15 accuracy and +1 base damage."),
}

COST = {"Grass": 2, "Woods": 3, "Mud": 3, "Ridge": 3, "Water": 4}
EFFECT = {
    "Grass": "Open ground",
    "Woods": "-15 enemy aim, -1 damage",
    "Ridge": "High ground",
    "Water": "Low ground, -10 aim",
    "Mud": "-5 aim",
    "Rock": "Impassable",
}


def terrain(p: Cell):
    x, y = p
    if p in ROCKS:
        return "Rock"
    if x == 10 + (y // 4) % 2 and y not in (3, 7, 12):
        return "Water"
    if y == 7 and 6 <= x <= 13:
        return "Grass"
    for kind, centers in [
        ("Woods", [(3, 4), (7, 6), (15, 8), (13, 2), (5, 12), (17, 14)]),
        ("Ridge", [(12, 6), (6, 9), (14, 13), (5, 1), (17, 4)]),
        ("Mud", [(9, 8), (10, 3), (14, 10), (2, 13), (8, 13)]),
    ]:
        if any(abs(x - a) + abs(y - b) <= 1 for a, b in centers):
            return kind
    return "Grass"


TILES = {p: terrain(p) for p in BOARD}


LEVEL = {"Grass": 0, "Woods": 0, "Mud": 0, "Ridge": 1, "Water": -1}


def entry(source: str, target: str) -> int:
    return COST[target] * (2 if LEVEL[target] > LEVEL[source] else 1)


def cost(start: Cell, route: list[Cell]) -> int:
    total = 0
    for p in route:
        total += entry(TILES[start], TILES[p])
        start = p
    return total


def attack(source: str, target: str, base: int, guard: bool = False) -> tuple[int, int]:
    diff = LEVEL[source] - LEVEL[target]
    chance = (
        85
        + 10 * ((diff > 0) - (diff < 0))
        - {"Mud": 5, "Water": 10}.get(source, 0)
        - 15 * (target == "Woods")
    )
    damage = (3 * base + 1) // 2 if diff > 0 else base
    return chance, max(0, damage - (target == "Woods") - 3 * guard)


def distance(a, b):
    x = a[0] - a[1] // 2 - b[0] + b[1] // 2
    y = a[1] - b[1]
    return max(abs(x), abs(y), abs(x + y))


@dataclass
class Fighter:
    pos: Cell
    kind: str = "Swordsman"
    hp: int = field(init=False)
    armour: int = field(init=False)

    def __post_init__(self):
        self.hp = self.stats.hp
        self.armour = self.stats.armour

    @property
    def stats(self):
        return UNITS[self.kind]

    guard: bool = False
    ready_round: int = 1
    staggered: bool = False

    @property
    def skill(self) -> Skill:
        return SKILLS[self.kind]


def preview(
    a: Fighter, b: Fighter, origin: Cell | None = None, *, skill: bool = False
) -> tuple[int, int]:
    pos = origin or a.pos
    base = a.stats.damage - (a.kind == "Archer" and distance(pos, b.pos) == 1)
    if not skill:
        return attack(TILES[pos], TILES[b.pos], base, b.guard)
    chance, power = attack(
        TILES[pos], TILES[b.pos], base + a.skill.power, b.guard and a.kind != "Swordsman"
    )
    return min(100, chance + a.skill.aim), power


@dataclass
class Duel:
    fighters: list[Fighter] = field(default_factory=lambda: [Fighter((7, 7)), Fighter((12, 7))])
    turn: int = 0
    ap: int = 8
    round: int = 1
    seed: int = 3
    rng: Random = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        self.rng = Random(self.seed)

    @property
    def over(self):
        return min(f.hp for f in self.fighters) == 0 or self.round > 100

    def skill_block(self) -> str:
        a, b = self.fighters[self.turn], self.fighters[1 - self.turn]
        if self.over:
            return "Duel over"
        if self.round < a.ready_round:
            return f"Ready in round {a.ready_round}"
        if self.ap < a.skill.ap:
            return f"Needs {a.skill.ap} AP"
        if not a.skill.minimum <= distance(a.pos, b.pos) <= a.skill.reach:
            return f"Requires range {a.skill.minimum}-{a.skill.reach}"
        return ""

    def paths(self):
        a, b = self.fighters[self.turn], self.fighters[1 - self.turn]
        paths = {a.pos: []}
        queue = [(0, a.pos)]
        costs = {a.pos: 0}
        while queue:
            total, p = heappop(queue)
            if total != costs[p]:
                continue
            for q in adjacent(p):
                new = total + entry(TILES[p], TILES[q])
                if q != b.pos and new < costs.get(q, 9999):
                    paths[q] = paths[p] + [q]
                    costs[q] = new
                    heappush(queue, (new, q))
        return paths

    def play(self, action: str, target: Cell | None = None):
        if self.over:
            return
        i = self.turn
        a, b = self.fighters[i], self.fighters[1 - i]
        start = a.pos
        damage = 0
        route = []
        if action == "move":
            route = self.paths().get(target)
            if not route or cost(start, route) > self.ap:
                return
            self.ap -= cost(start, route)
            a.pos = target
        elif action in ("strike", "skill"):
            special = action == "skill"
            if special:
                if self.skill_block():
                    return
                a.ready_round = self.round + 2
            elif distance(a.pos, b.pos) > a.stats.reach or self.ap < 4:
                return
            chance, damage = preview(a, b, skill=special)
            if self.rng.randint(1, 100) <= chance:
                if special and a.kind == "Peasant":
                    b.staggered = True
                b.guard = False
                b.hp = max(0, b.hp - max(0, damage - b.armour))
                b.armour = max(0, b.armour - damage)
            else:
                damage = None
            self.ap -= a.skill.ap if special else 4
        elif action == "guard" and self.ap >= 2:
            a.guard = True
            self.ap = 0
        elif action == "wait":
            self.ap = 0
        else:
            return
        if self.ap < 2 and not self.over:
            self.turn = 1 - i
            self.round += i
            self.ap = 6 if b.staggered else 8
            b.staggered = False
            b.guard = False
        return i, action, [start] + route, damage
