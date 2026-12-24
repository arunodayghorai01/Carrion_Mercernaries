from dataclasses import dataclass, field
from heapq import heappop, heappush
from random import Random

from carrion.combat import native, warden
from carrion.combat.gear import (
    ARMOUR,
    BOSS,
    DEFAULTS,
    FRONT,
    REAR,
    SHIELDS,
    WEAPONS,
    Approach,
    Cover,
    Forecast,
    Impact,
    mitigate,
)
from carrion.combat.results import Hit, Report, report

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


def adjacent(p: Cell, tiles=None):
    x, y = p
    for a in (-1, 1):
        for q in [(x + a, y), (x, y + a), (x + 2 * (y % 2) - 1, y + a)]:
            if q in BOARD and (q not in ROCKS if tiles is None else tiles[q] != "Rock"):
                if hasattr(tiles, "fences") and (min(p, q), max(p, q)) in tiles.fences:
                    continue
                yield q


@dataclass(frozen=True)
class Unit:
    hp: int


BOSS_STATS = Unit(18)
UNITS = {
    "Peasant": Unit(9),
    "Swordsman": Unit(10),
    "Spearman": Unit(10),
    "Axeman": Unit(12),
    "Archer": Unit(8),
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
    "Mace": Skill("Crush", 6, 1, 1, 0, 2, "+2 base damage. Blunt hits wear armour twice as fast."),
    "Peasant": Skill(
        "Shield Bash", 4, 1, 1, 0, -1, "-1 base damage. On hit, enemy loses 2 AP next turn."
    ),
    "Swordsman": Skill("Feint", 4, 1, 1, 15, 0, "+15 accuracy. Bypasses guard."),
    "Spearman": Skill("Long Thrust", 4, 2, 3, 0, 1, "+1 base damage. Reaches three hexes."),
    "Axeman": Skill("Cleave", 6, 1, 1, -10, 3, "+3 damage, -10 aim. 25-50% dismemberment."),
    "Archer": Skill("Long Shot", 6, 2, 6, 0, 1, "90% base aim. +1 base damage."),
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


def step_cost(tiles: dict[Cell, str], a: Cell, b: Cell) -> int:
    return tiles.step(a, b) if hasattr(tiles, "step") else entry(tiles[a], tiles[b])


def height(tiles: dict[Cell, str], p: Cell) -> int:
    return tiles.heights[p] if hasattr(tiles, "heights") else LEVEL.get(tiles[p], 0)


def cost(start: Cell, route: list[Cell], tiles=TILES) -> int:
    total = 0
    for p in route:
        total += step_cost(tiles, start, p)
        start = p
    return total


def exertion(start: Cell, route: list[Cell], tiles=TILES) -> int:
    total = 0
    roads = getattr(tiles, "roads", ())
    objects = getattr(tiles, "objects", {})
    for end in route:
        price = 2 if start in roads and end in roads else TERRAIN_STA[tiles[end]]
        price += {"Shrub": 2, "Wreck": 4}.get(objects.get(end), 0)
        diff = height(tiles, end) - height(tiles, start)
        total += price * 2 if diff > 0 else (price * 3 + 2) // 4 if diff < 0 else price
        start = end
    return total


TERRAIN_STA = {"Grass": 4, "Ridge": 4, "Water": 10, "Mud": 8, "Woods": 6}
RESERVES = {
    "Peasant": (80, 30),
    "Swordsman": (100, 60),
    "Spearman": (100, 55),
    "Axeman": (120, 50),
    "Archer": (90, 65),
    BOSS: (140, 75),
    warden.WARDEN: (160, 85),
}
LOAD = {
    "Unarmoured": (0, 0),
    "Gambeson": (5, 2),
    "Leather": (8, 4),
    "Chainmail": (15, 8),
    "Brigandine": (20, 12),
    "Plate": (30, 18),
    "None": (0, 0),
    "Wood": (5, 2),
    "Iron": (10, 5),
}
ATTACK_STA = {"Claymore": 8, "Short sword": 8, "Spear": 10, "Axe": 14, "Mace": 15, "Bow": 6}
SKILL_STA = {
    "Shield Bash": 12,
    "Feint": 10,
    "Long Thrust": 14,
    "Spearwall": 18,
    "Cleave": 21,
    "Long Shot": 12,
    "Crush": 24,
}


@dataclass(frozen=True)
class Fatigue:
    name: str
    aim: int
    damage: int
    ap: int


STAGES = (
    (8, Fatigue("Collapsing", 33, 28, 4)),
    (23, Fatigue("Exhausted", 18, 18, 6)),
    (48, Fatigue("Fatigued", 8, 8, 7)),
    (73, Fatigue("Winded", 3, 0, 8)),
    (100, Fatigue("Fresh", 0, 0, 8)),
)


def attack(
    source: str,
    target: str,
    base: int,
    guard: bool = False,
    diff: int | None = None,
    *,
    power_percent: int = 100,
) -> tuple[int, int]:
    if diff is None:
        diff = LEVEL[source] - LEVEL[target]
    if native.enabled:
        return native.attack(source, target, base, guard, diff, power_percent)
    chance = (
        85
        + 10 * ((diff > 0) - (diff < 0))
        - {"Mud": 5, "Water": 10}.get(source, 0)
        - 15 * (target == "Woods")
    )
    # Round once after combining elevation and incoming angle.
    damage = (base * power_percent * (3 if diff > 0 else 2) + 100) // 200
    return chance, max(0, damage - (target == "Woods") - 3 * guard)


def distance(a, b):
    x = a[0] - a[1] // 2 - b[0] + b[1] // 2
    y = a[1] - b[1]
    return max(abs(x), abs(y), abs(x + y))


@dataclass
class Fighter:
    pos: Cell
    kind: str = "Swordsman"
    weapon: str = ""
    suit: str = ""
    offhand: str = ""
    shield: int = field(init=False)
    hp: int = field(init=False)
    armour: int = field(init=False)

    stamina: int = field(init=False)
    max_stamina: int = field(init=False)
    base_resolve: int = field(init=False)
    initiative: int = field(init=False, default=0)
    initiative_roll: int = field(init=False, default=0)
    facing: int | None = field(init=False, default=None)
    reacted: bool = field(init=False, default=False)
    disrupted: bool = field(init=False, default=False)

    @property
    def fatigue(self) -> Fatigue:
        return next(
            stage for limit, stage in STAGES if self.stamina * 100 <= limit * self.max_stamina
        )

    def effort(self, action: str) -> int:
        if action == "strike":
            return ATTACK_STA[self.weapon]
        if action == "skill":
            return SKILL_STA[self.skill.name]
        return {"guard": 4, "wall": SKILL_STA["Spearwall"], "reaction": 5}.get(action, 0)

    def stamina_block(self, action: str) -> str:
        if action in ("skill", "wall") and self.stamina * 100 < 8 * self.max_stamina:
            return "Exhausted - rest first"
        price = self.effort(action)
        return f"Needs {price} STA" if price > self.stamina else ""

    def skill_budget(self, ap: int, round_number: int) -> str:
        if self.arm.style == "Peasant" and not self.shield:
            return "Shield Bash needs an intact shield"
        if round_number < self.ready_round:
            return f"Ready in round {self.ready_round}"
        if ap < self.skill.ap:
            return f"Needs {self.skill.ap} AP"
        return self.stamina_block("skill")

    def wall_budget(self, ap: int) -> str:
        if self.weapon != "Spear":
            return "Requires spear"
        if self.wall:
            return "Braced"
        if ap < 6:
            return "Needs 6 AP"
        if self.stamina < self.effort("wall") + self.effort("reaction"):
            return "Needs 23 STA incl. reserve"
        return self.stamina_block("wall")

    def adjust_stamina(self, change: int, log: list[str]) -> None:
        old = self.stamina
        stage = self.fatigue
        self.stamina = min(self.max_stamina, old + change)
        assert self.stamina >= 0
        if old != self.stamina and (change > 0 or stage != self.fatigue):
            log.append(
                f"{self.callsign or self.kind} / {self.stamina - old:+} STA / {self.fatigue.name}"
            )

    @property
    def load_penalty(self) -> int:
        return LOAD[self.suit][1] + LOAD[self.offhand][1]

    def activate(self, log: list[str]) -> int:
        self.disrupted = False
        self.adjust_stamina(10, log)
        return max(
            2,
            self.fatigue.ap
            - 2 * self.staggered
            - 2 * self.dismembered
            - int(self.tactical and self.resolve == "Wavering"),
        )

    design: warden.Design | None = field(init=False, default=None)

    @property
    def boss(self):
        return self.kind in (BOSS, warden.WARDEN)

    @property
    def bonus(self):
        return self.design.rage_bonus if self.design else 2

    @property
    def two_handed(self) -> bool:
        return self.weapon in ("Claymore", "Bow")

    def __post_init__(self):
        if self.kind == warden.WARDEN:
            self.design = warden.current
        self.hp = self.stats.hp
        w, s, h = (
            (self.design.weapon, self.design.armour, self.design.shield)
            if self.design
            else DEFAULTS[self.kind]
        )
        if self.boss:
            self.weapon, self.suit, self.offhand = w, s, h
        self.weapon = self.weapon or w
        self.suit = self.suit or s
        self.offhand = "None" if self.two_handed else self.offhand or h
        self.armour = ARMOUR[self.suit].durability
        self.shield = SHIELDS[self.offhand].durability
        reserve, self.base_resolve = RESERVES[self.kind]
        self.max_stamina = reserve - LOAD[self.suit][0] - LOAD[self.offhand][0]
        self.stamina = self.max_stamina

    @property
    def arm(self):
        return WEAPONS[self.weapon]

    @property
    def stats(self):
        if self.design:
            return Unit(self.design.hp)
        return BOSS_STATS if self.kind == BOSS else UNITS[self.kind]

    @property
    def enraged(self) -> bool:
        return self.boss and 0 < self.hp <= self.stats.hp // 2

    morale: int = 75
    tactical: bool = False
    lost: bool = False
    allowed_to_flee: bool = False

    @property
    def on_field(self) -> bool:
        return self.hp > 0 and not self.lost

    @property
    def routed(self) -> bool:
        return self.tactical and self.on_field and self.morale < 10

    milestones: set[str] = field(default_factory=set)
    callsign: str = ""

    @property
    def resolve(self) -> str:
        if self.lost:
            return "Lost"
        if self.routed:
            return "Routed"
        return next(
            name
            for threshold, name in [
                (90, "Confident"),
                (70, "Steady"),
                (50, "Concerned"),
                (30, "Shaken"),
                (10, "Wavering"),
                (0, "Broken"),
            ]
            if self.morale >= threshold
        )

    def once(self, delta: int, reason: str, log: list[str]) -> None:
        if reason not in self.milestones:
            self.milestones.add(reason)
            self.spirit(delta, reason, log)

    def health_check(self, log: list[str]) -> None:
        if self.hp and self.hp * 2 < self.stats.hp:
            self.once(-10, "below half HP", log)
            if self.hp * 4 < self.stats.hp:
                self.once(-15, "below quarter HP", log)

    def spirit(self, delta: int, reason: str, log: list[str]) -> None:
        if self.lost:
            return
        old = self.morale
        self.morale = min(100, max(0, old + delta))
        if old != self.morale:
            log.append(
                f"{self.callsign or self.kind} morale {self.morale - old:+} / {reason} / {self.morale}"
            )

    guard: bool = False
    ready_round: int = 1
    staggered: bool = False
    wall: bool = False
    bleeding: int = 0
    dismembered: bool = False

    @property
    def steel(self) -> bool:
        return self.armour > 0 and self.suit in ("Chainmail", "Brigandine", "Plate")

    @property
    def status(self) -> str:
        return "  /  ".join(
            filter(
                None,
                [
                    "Spearwall" if self.wall else "",
                    f"Bleed {self.bleeding}" if self.bleeding else "",
                    "Arm lost" if self.dismembered else "",
                ],
            )
        )

    @property
    def skill(self) -> Skill:
        return SKILLS[self.arm.style]


def opening_order(fighters: list[Fighter], seed: int) -> list[int]:
    rng = Random(f"initiative:{seed}")
    ids = list(range(len(fighters)))
    for f in fighters:
        f.initiative_roll = rng.randint(0, 10)
        if native.enabled:
            continue
        f.initiative = f.base_resolve - f.load_penalty + (f.morale - 75) // 5 + f.initiative_roll
    rng.shuffle(ids)
    if native.enabled:
        values = [len(ids)]
        for i in ids:
            f = fighters[i]
            values.extend((i, f.base_resolve, f.load_penalty, f.morale, f.initiative_roll, f.stamina))
        order = native.initiative(values)
        for i, score in order:
            fighters[i].initiative = score
        return [i for i, _ in order]
    return sorted(ids, key=lambda i: (fighters[i].initiative, fighters[i].stamina), reverse=True)


def preview(
    a: Fighter, b: Fighter, origin: Cell | None = None, *, skill: bool = False, tiles=TILES
) -> tuple[int, int]:
    if a.weapon == "Bow":
        shot = forecast(a, b, origin, skill=skill, tiles=tiles)
        return shot.hit, shot.raw
    return _attack_values(a, b, origin or a.pos, skill, tiles)[:2]


def _attack_values(
    a: Fighter, b: Fighter, pos: Cell, skill: bool, tiles: dict[Cell, str]
) -> tuple[int, int, Approach]:
    arc = FRONT
    if b.facing is not None:
        from carrion.combat.tactics import approach

        arc = approach(pos, b)
    diff = height(tiles, pos) - height(tiles, b.pos)
    bow = a.weapon == "Bow"
    base = a.arm.damage + a.bonus * a.enraged - (bow and distance(pos, b.pos) == 1)
    guard = b.guard and not (skill and a.arm.style == "Swordsman")
    chance, power = attack(
        tiles[pos],
        tiles[b.pos],
        base + (a.skill.power if skill else 0),
        guard,
        diff,
        power_percent=arc.power_percent,
    )
    if bow:
        chance = (90 if skill else 40) + (10 if diff > 0 else 0)
    elif skill:
        chance = min(100, chance + a.skill.aim)
    return chance, power, arc


def forecast(
    a: Fighter, b: Fighter, origin: Cell | None = None, *, skill: bool = False, tiles=TILES,
    pressured: bool = False,
) -> Forecast:
    hit, raw, arc = _attack_values(a, b, origin or a.pos, skill, tiles)
    cover = (
        tiles.cover(origin or a.pos, b.pos)
        if a.weapon == "Bow" and hasattr(tiles, "cover")
        else Cover()
    )
    morale = (
        {"Confident": 5, "Concerned": -3, "Shaken": -5, "Wavering": -10}.get(a.resolve, 0)
        if a.tactical
        else 0
    )
    stage = a.fatigue
    block = SHIELDS[b.offhand].block if b.shield else 0
    melee = arc.melee_aim if arc != FRONT and a.weapon != "Bow" else 0
    if native.enabled:
        angle = 0 if arc == FRONT else 2 if arc == REAR else 1
        hit, block, raw, prevented = native.forecast(
            hit, raw, morale, stage.aim, stage.damage, block, angle, melee, cover.penalty
        )
    else:
        if a.tactical:
            hit = max(0, min(100, hit + morale))
        hit = max(0, hit - stage.aim)
        raw = (raw * (100 - stage.damage) + 50) // 100
        if not raw:
            block = 0
        if arc != FRONT:
            block = 0 if arc == REAR else block // 2
            hit = min(100, hit + melee)
        prevented = min(hit, cover.penalty)
        hit -= prevented
    high = close = False
    if a.weapon == "Bow":
        pos = origin or a.pos
        high = height(tiles, pos) > height(tiles, b.pos)
        close = pressured or distance(pos, b.pos) == 1
        if close:
            # Scale both thresholds so cover can only intercept otherwise viable shots.
            aimed = ((hit + prevented) * 3 + 5) // 10
            hit = (hit * 3 + 5) // 10
            prevented = aimed - hit
    normal = mitigate(raw, a.arm, ARMOUR[b.suit], b.armour, 0)
    blocked = mitigate(raw, a.arm, ARMOUR[b.suit], b.armour, b.shield)
    return Forecast(hit, block, raw, normal, blocked, cover, prevented, arc, high, close)


@dataclass
class Duel:
    fighters: list[Fighter] = field(default_factory=lambda: [Fighter((7, 7)), Fighter((12, 7))])
    turn: int = 0
    ap: int = 8
    round: int = 1
    seed: int = 3
    log: list[str] = field(default_factory=list)
    impact: Impact | None = None
    impact_arc: Approach = field(init=False, default=FRONT)
    rng: Random = field(init=False, repr=False, compare=False)

    tiles: dict[Cell, str] = field(default_factory=lambda: TILES, repr=False)
    external_turns: bool = False
    pressured: bool = False

    opener: int = field(init=False, default=0)
    hits: list[Hit] = field(default_factory=list, init=False)
    interception: Cover | None = field(init=False, default=None)

    def deploy(self) -> None:
        self.opener = self.turn = opening_order(self.fighters, self.seed)[0]

    def results(self) -> Report:
        if not self.over:
            raise ValueError("Duel still in progress")
        return report(self.fighters, (0, 1), self.hits, self.round, self.seed)

    def __post_init__(self):
        self.rng = Random(self.seed)

    @property
    def over(self):
        return min(f.hp for f in self.fighters) == 0 or self.round > 100

    def skill_block(self) -> str:
        a, b = self.fighters[self.turn], self.fighters[1 - self.turn]
        if self.over:
            return "Duel over"
        if reason := a.skill_budget(self.ap, self.round):
            return reason
        if not a.skill.minimum <= distance(a.pos, b.pos) <= a.skill.reach:
            return f"Requires range {a.skill.minimum}-{a.skill.reach}"
        return ""

    def wall_block(self) -> str:
        a = self.fighters[self.turn]
        if self.over:
            return "Duel over"
        return a.wall_budget(self.ap)

    def wound(self, a: Fighter, b: Fighter, special: bool, protected: bool) -> str:
        cleave = special and a.weapon == "Axe" and not b.dismembered
        if cleave and self.rng.randint(1, 100) <= (25 if protected else 50):
            b.dismembered = True
            b.shield = 0
            return "Dismembered: off-hand lost, -2 AP per turn"
        if (
            not special
            and a.weapon in ("Claymore", "Short sword")
            and not protected
            and self.rng.randint(1, 100) <= 10
        ):
            b.bleeding = 3
            return "Bleeding: 1 HP for 3 turns"
        return ""

    def paths(self, *, affordable: bool = False):
        a, b = self.fighters[self.turn], self.fighters[1 - self.turn]
        return routes(a, self.tiles, {b.pos}, self.ap if affordable else 9999)

    def spearwall(self, a: Fighter, b: Fighter, previous: Cell) -> tuple[str, int | None]:
        q = a.pos
        self.impact = None
        hit = self.rng.randint(1, 100) <= 90
        push = self.rng.randint(1, 100) <= 70
        damage = None
        if hit:
            shot = forecast(b, a, tiles=self.tiles)
            self.impact_arc = shot.approach
            self.impact = shot.normal
            damage = min(a.hp, self.impact.hp)
            a.hp -= damage
            a.armour -= self.impact.wear
            a.guard = False
        b.adjust_stamina(-b.effort("reaction"), self.log)
        if b.stamina_block("reaction"):
            b.wall = False
        action = "intercepted"
        if push and a.hp:
            a.pos = previous
            action = "repelled"
        outcome = f"-{damage} HP, -{self.impact.wear} armour" if hit else "miss"
        result = "killed" if not a.hp else "pushed back" if push else "held ground"
        self.log.append(f"Spearwall: {a.kind} at {q} / {outcome} / {result} at {a.pos}")
        return action, damage

    def impact_morale(
        self, attacker: Fighter, victim: Fighter, blocked: bool, arm_lost: bool, old_log: int
    ) -> None:
        assert self.impact is not None
        messages = self.log[old_log:]
        del self.log[old_log:]
        if blocked:
            victim.spirit(3, "blocked", self.log)
        if arm_lost:
            victim.spirit(-20, "arm lost", self.log)
        if self.impact.hp:
            attacker.spirit(4, "wounded enemy", self.log)
            victim.spirit(-8, "wounded", self.log)
            # Use the angle at impact, even after a Spearwall push.
            arc = self.impact_arc
            if arc != FRONT:
                reason = f"{arc.name} hit"
                attacker.spirit(arc.morale_gain, reason, self.log)
                victim.spirit(-arc.morale_loss, reason, self.log)
                if arc == REAR and victim.hp:
                    victim.disrupted = True
                    self.log.append(
                        f"{victim.callsign or victim.kind} / Formation disrupted until next activation"
                    )
            victim.health_check(self.log)
            if victim.hp and victim.hp * 4 < victim.stats.hp and self.impact.hp >= victim.hp:
                victim.once(5, "narrow escape", self.log)
        if self.impact.wear and not victim.armour:
            victim.spirit(-10, "armour broken", self.log)
            attacker.spirit(5, "broke armour", self.log)
        if self.impact.shield and not victim.shield:
            victim.spirit(-8, "shield broken", self.log)
            attacker.spirit(4, "broke shield", self.log)
        if not victim.hp:
            attacker.spirit(20 if victim.boss else 12, "kill", self.log)
        if victim.enraged:
            attacker.once(-8, "boss enraged", self.log)
        self.log.extend(messages)

    def play(self, action: str, target: Cell | None = None):
        if self.over:
            return
        i = self.turn
        a, b = self.fighters[i], self.fighters[1 - i]
        if a.stamina_block(action):
            return
        start = a.pos
        old_log = len(self.log)
        was_lost = b.dismembered
        old_hp = a.hp, b.hp
        blocked = False
        damage = 0
        route = []
        if action == "move":
            route = routes(a, self.tiles, {b.pos}, self.ap).get(target)
            if not route or cost(start, route, self.tiles) > self.ap:
                return
            self.impact = None
            for idx, q in enumerate(route):
                previous = a.pos
                self.ap -= step_cost(self.tiles, previous, q)
                a.adjust_stamina(-exertion(previous, [q], self.tiles), self.log)
                a.pos = q
                if (
                    b.wall
                    and not b.stamina_block("reaction")
                    and distance(previous, b.pos) > 1
                    and distance(q, b.pos) == 1
                    and (not hasattr(self.tiles, "fences") or b.pos in adjacent(q, self.tiles))
                ):
                    action, damage = self.spearwall(a, b, previous)
                    route = route[: idx + 1]
                    if action == "repelled":
                        route.append(previous)
                    break
        elif action == "wall":
            if self.wall_block():
                return
            a.wall = True
            self.ap -= 6
            self.log.append(f"{a.kind} braced a spearwall")

        elif action in ("strike", "skill"):
            special = action == "skill"
            if special:
                if self.skill_block():
                    return
                a.ready_round = self.round + 2
            elif distance(a.pos, b.pos) > a.arm.reach or self.ap < 4:
                return
            shot = forecast(a, b, skill=special, tiles=self.tiles, pressured=self.pressured)
            self.impact_arc = shot.approach
            self.interception = None
            damage = None
            self.impact = None
            roll = self.rng.randint(1, 100)
            move = a.skill.name if special else a.weapon
            event = f"R{self.round}  {'You' if not i else 'Enemy'}  /  {move}  /  {a.arm.family}  /  {roll} vs {shot.hit}%"
            if shot.high:
                event += " / high ground +10 pts"
            if shot.close:
                event += " / adjacent enemy -70%"
            if shot.cover.penalty:
                event += f" / {shot.cover.source} -{shot.prevented} pts"
            injury = ""
            protected = b.steel
            if roll <= shot.hit:
                blocked = shot.block > 0 and self.rng.randint(1, 100) <= shot.block
                hit = shot.blocked if blocked else shot.normal
                self.impact = hit
                if special and a.arm.style == "Peasant" and not blocked:
                    b.staggered = True
                b.guard = False
                angry = b.enraged
                b.hp = max(0, b.hp - hit.hp)
                b.armour -= hit.wear
                b.shield -= hit.shield
                if hit.hp and b.hp:
                    injury = self.wound(a, b, special, protected)
                damage = shot.raw
                event += f"   |   {shot.raw} power   -{hit.shield} shield   -{hit.wear} armour   -{old_hp[1] - b.hp} HP"
                if hit.shield and not b.shield:
                    event += "   Shield broken"
                if hit.wear and not b.armour:
                    event += "   Armour broken"
            elif shot.intercepted(roll):
                self.interception = shot.cover
                event += "   |   Arrow intercepted"
            else:
                event += "   |   Miss"
            self.log.append(event)
            if injury:
                self.log.append(f"{b.kind}   /   {injury}")
            if damage is not None and b.enraged and not angry:
                self.log.append(
                    f"{b.kind}   /   {'Fen Fury' if b.design else 'Last Levy'}   /   +{b.bonus} base damage"
                )
            self.ap -= a.skill.ap if special else 4
        elif action == "guard" and self.ap >= 2:
            a.guard = True
            self.ap = 0
        elif action in ("wait", "rest"):
            a.adjust_stamina(30 if action == "rest" else self.ap * 2, self.log)
            self.ap = 0
        else:
            return
        if price := a.effort(action):
            a.adjust_stamina(-price, self.log)
            if action == "guard":
                a.adjust_stamina(5, self.log)
            if a.wall and a.stamina_block("reaction"):
                a.wall = False
        if action in ("strike", "skill", "repelled", "intercepted") and self.impact:
            attacker, victim = (a, b) if action in ("strike", "skill") else (b, a)
            self.impact_morale(attacker, victim, blocked, b.dismembered and not was_lost, old_log)
        if not self.external_turns:
            if a.hp < old_hp[0]:
                self.hits.append(Hit(self.round, 1 - i, i, "Spearwall", old_hp[0] - a.hp, not a.hp))
            if b.hp < old_hp[1]:
                cause = a.skill.name if action == "skill" else a.weapon
                self.hits.append(Hit(self.round, i, 1 - i, cause, old_hp[1] - b.hp, not b.hp))
        if self.ap < 2 and not self.over and not self.external_turns:
            self.turn = 1 - i
            self.round += int(self.turn == self.opener)
            if self.over:
                return i, action, [start] + route, damage
            self.ap = b.activate(self.log)
            b.wall = False
            if b.bleeding:
                b.hp = max(0, b.hp - 1)
                self.hits.append(Hit(self.round, i, 1 - i, "Bleeding", 1, not b.hp))
                b.bleeding -= 1
                b.spirit(-3, "bleeding", self.log)
                b.health_check(self.log)
                self.log.append(f"{b.kind} bleeds for 1 HP. {b.bleeding} ticks left.")
            b.staggered = False
            b.guard = False
        if action in ("move", "guard", "wait", "rest"):
            self.log.append(
                f"{'Enemy' if i else 'You'}   /   {action}" + (f" to {target}" if target else "")
            )
        return i, action, [start] + route, damage


def routes(
    a: Fighter,
    tiles: dict[Cell, str],
    occupied: set[Cell],
    budget: int = 9999,
    danger: set[Cell] | None = None,
) -> dict[Cell, list[Cell]]:
    if native.enabled and len(tiles) == len(BOARD):
        return native.routes(tiles, a.pos, budget, a.stamina, a.wall, occupied | (danger or set()))
    paths = {a.pos: []}
    if a.wall:
        return paths
    queue = [(0, a.pos)]
    costs = {a.pos: 0}
    while queue:
        total, p = heappop(queue)
        if total != costs[p]:
            continue
        for q in adjacent(p, tiles):
            new = total + step_cost(tiles, p, q)
            if (
                q in occupied
                or (danger and q in danger)
                or new > budget
                or new >= costs.get(q, 9999)
            ):
                continue
            if budget != 9999 and exertion(a.pos, paths[p] + [q], tiles) > a.stamina:
                continue
            paths[q] = paths[p] + [q]
            costs[q] = new
            heappush(queue, (new, q))
    return paths
