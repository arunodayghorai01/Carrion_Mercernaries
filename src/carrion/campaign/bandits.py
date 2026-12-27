"""Deterministic patrols. Positions are travel hours from the first town."""

from dataclasses import dataclass, field
from math import dist

from carrion.combat.duel import Fighter
from carrion.combat.skirmish import Battle

from .company import CANDIDATES, FOUNDERS, Company
from .contracts import SASH_LEADER
from .overland import TICKS, XY, Point, bank, clear_view, road_point, sight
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


# Schema 22 stores row-major indices for the 960 x 576 regional map.
MAP_COLUMNS, MAP_ROWS, CELL_SIZE, MAP_TOP = 20, 12, 48, 64
MAP_CELLS = MAP_COLUMNS * MAP_ROWS


@dataclass
class Patrols:
    defeated: set[Gang] = field(default_factory=set)
    contact: Gang | None = None
    passed: bool = False

    avoided: set[Gang] = field(default_factory=set)

    sightings: dict[Gang, int] = field(default_factory=dict)
    explored: set[int] = field(default_factory=set)

    def observe(self, point: Point, tick: int) -> None:
        # Regional memory is independent of live patrol visibility.
        x, y = point
        col = min(MAP_COLUMNS - 1, max(0, int(x // CELL_SIZE)))
        row = min(MAP_ROWS - 1, max(0, int((y - MAP_TOP) // CELL_SIZE)))
        self.explored.add(col + MAP_COLUMNS * row)
        for gang in self.visible(point, tick / TICKS):
            self.sightings[gang] = tick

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

    def camp_risks(self, point: Point, start: int) -> list[tuple[int, Gang] | None]:
        hours = (6 - start) % 24 or 24
        mid = start + hours // 2
        risks = []
        for begin, end in ((start, mid), (mid, start + hours)):
            risks.append(
                next(
                    (
                        (hour, gang)
                        for hour in range(begin + 1, end + 1)
                        for gang in GANGS
                        if gang not in self.defeated
                        and gang.sees(point, hour)
                        and bank(point) * bank(gang.location(hour)) >= 0
                        and dist(point, gang.location(hour)) <= gang.radius(hour) * 0.45
                    ),
                    None,
                )
            )
        return risks

    def field_rest(self, point: Point, t: Journey, c: Company) -> str:
        hours = (6 - t.hour) % 24 or 24
        if self.contact or t.stops or c.camp is not None or hours < 3 or t.food < c.meals()[0]:
            return "Need three hours and supplies for camp"
        c.check_duties(c.duties)
        start = t.hour
        risks = self.camp_risks(point, start)
        for i, risk in enumerate(risks):
            if risk and "Watch" not in c.duties[i]:
                t.hour, self.contact = risk
                c.duties = [{}, {}]
                c.settle(t)
                return f"Camp interrupted by {self.contact.name}"
            t.hour = start + (hours // 2 if i == 0 else hours)
            c._complete_watch(t, i, t.hour)
        c.duties = [{}, {}]
        c.settle(t)
        return "Dawn / Guards kept camp hidden" if any(risks) else "Dawn / Camp packed"

    def tick(self, t: Journey) -> None:
        if self.contact or not t.stops:
            return
        a, b = t.town, t.stops[0]
        self.observe(road_point(a, b, t.progress), t.hour * TICKS)
        t.tick()
        self.observe(
            road_point(a, b, t.progress) if t.progress else XY[t.town], t.hour * TICKS
        )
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
            self.sightings.pop(gang, None)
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
                (SASH_LEADER, "Ember", "Brand"),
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
