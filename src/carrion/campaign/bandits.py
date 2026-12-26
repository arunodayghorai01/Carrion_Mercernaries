"""Deterministic patrols. Positions are travel hours from the first town."""

from dataclasses import dataclass, field
from math import dist

from carrion.combat.duel import Fighter
from carrion.combat.skirmish import Battle

from .company import CANDIDATES, FOUNDERS
from .overland import Point, bank, clear_view, road_point, sight
from .travel import Journey, route


@dataclass(frozen=True)
class Gang:
    name: str
    a: int
    b: int
    offset: int
    reward: int

    def location(self, hour: float) -> Point:
        return road_point(self.a, self.b, self.position(hour))

    def radius(self, hour: float) -> float:
        return sight(hour, 60 + self.reward)

    def sees(self, point: Point, hour: float) -> bool:
        return dist(point, self.location(hour)) <= self.radius(hour) and clear_view(
            point, self.location(hour)
        )

    def position(self, hour: float) -> float:
        span = route(self.a, self.b)[0] - 2
        return 1 + abs((hour + self.offset) % (2 * span) - span)


GANGS = (
    Gang("Bridge Wolves", 1, 3, 2, 30),
    Gang("Salt Knives", 5, 4, 1, 40),
    Gang("Mill Rats", 0, 5, 3, 25),
    Gang("Hill Crows", 1, 2, 1, 35),
    Gang("Red Sashes", 3, 4, 4, 35),
    Gang("Ash Hounds", 5, 1, 0, 30),
)


@dataclass
class Patrols:
    defeated: set[Gang] = field(default_factory=set)
    contact: Gang | None = None
    passed: bool = False

    avoided: set[Gang] = field(default_factory=set)

    def visible(self, point: Point, hour: float) -> list[Gang]:
        return [
            g
            for g in GANGS
            if g not in self.defeated
            and dist(point, g.location(hour)) <= sight(hour, 172)
            and clear_view(point, g.location(hour))
        ]

    def scout(self, point: Point, hour: float) -> None:
        if self.contact:
            return
        for gang in GANGS:
            if gang in self.defeated:
                continue
            if not gang.sees(point, hour):
                self.avoided.discard(gang)
                continue
            enemy = gang.location(hour)
            if (
                gang not in self.avoided
                and dist(point, enemy) <= gang.radius(hour) * 0.45
                and bank(point) * bank(enemy) >= 0
            ):
                self.contact = gang
                return

    def tick(self, t: Journey) -> None:
        if self.contact or not t.stops:
            return
        a, b = t.town, t.stops[0]
        t.tick()
        if not t.progress:
            self.passed = False
            return
        if self.passed:
            return
        for gang in GANGS:
            if gang in self.defeated or {a, b} != {gang.a, gang.b}:
                continue
            direction = 1 if gang.a == a else -1
            x = t.progress if direction == 1 else route(a, b)[0] - t.progress
            before = x - direction - gang.position(t.hour - 1)
            after = x - gang.position(t.hour)
            if before * after <= 0:
                self.contact = gang

    def resolve(self, t: Journey, outcome: str) -> str:
        gang = self.contact
        if gang is None:
            return ""
        if outcome == "Victory":
            self.defeated.add(gang)
            t.gold += gang.reward
            note = f"Road cleared. +{gang.reward} crowns"
        elif outcome == "Evade":
            t.hour += 3
            note = "Slipped past after 3 hours"
        else:
            loss = min(20, t.gold)
            t.gold -= loss
            note = f"Driven back. Lost {loss} crowns"
        self.avoided.add(gang)
        self.contact = None
        self.passed = True
        return note


def ambush(gang: Gang, hour: int, recruits: tuple[str, ...] = ()) -> Battle:
    return field_party(gang, hour, (*FOUNDERS, *recruits))


def field_party(
    gang: Gang, hour: int, keys: tuple[str, ...], kits: tuple[tuple[str, str, str], ...] = ()
) -> Battle:
    if not keys:
        raise ValueError("No ready soldiers")
    allies = []
    for index, key in enumerate(keys):
        kit = kits[index] if kits else ()
        if key in FOUNDERS:
            allies.append(Fighter((0, 0), FOUNDERS[key], *kit))
            continue
        recruit = CANDIDATES[key]
        allies.append(Fighter((0, 0), recruit.kind, *kit, callsign=recruit.name))
    foes = [
        Fighter((0, 0), kind, callsign=name)
        for kind, name in zip(
            ("Swordsman", "Archer", "Spearman"),
            (
                ("Hound", "Crow", "Fang"),
                ("Hook", "Flint", "Thorn"),
                ("Moss", "Soot", "Pike"),
                ("Rook", "Talon", "Gale"),
                ("Rust", "Ember", "Brand"),
                ("Briar", "Smoke", "Wolf"),
            )[GANGS.index(gang)],
            strict=True,
        )
    ]
    return Battle(
        1387 + hour * 10 + GANGS.index(gang),
        rosters=(allies, foes),
        preset="Merchant's Road",
        tactics=True,
    )
