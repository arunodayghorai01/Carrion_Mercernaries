"""WORLD-01. One tick is one hour. Each road joins two named towns."""

from dataclasses import dataclass
from heapq import heappop, heappush

TOWNS = ("Dunmere", "Greyford", "Highwatch", "Eastbank", "Saltwick", "Ashmill")
# endpoints, hours, toll
ROADS = (
    (0, 1, 6, 0),
    (1, 2, 5, 0),
    (2, 3, 7, 0),
    (1, 3, 6, 12),
    (3, 4, 6, 0),
    (4, 5, 7, 0),
    (5, 0, 5, 0),
    (1, 5, 5, 0),
)


def route(start: int, end: int, free: bool = False) -> tuple[int, int, tuple[int, ...]]:
    if not (0 <= start < len(TOWNS) and 0 <= end < len(TOWNS)):
        raise ValueError("Unknown settlement")
    queue = [(0, 0, (start,))]
    seen = set()
    while queue:
        hours, cost, path = heappop(queue)
        town = path[-1]
        if town == end:
            return hours, cost, path
        if town in seen:
            continue
        seen.add(town)
        for a, b, time, toll in ROADS:
            if town in (a, b) and not (free and toll):
                heappush(queue, (hours + time, cost + toll, (*path, b if town == a else a)))
    raise ValueError("No road")


@dataclass
class Journey:
    town: int = 0
    hour: int = 8
    food: int = 36
    gold: int = 120
    stops: tuple[int, ...] = ()
    progress: int = 0
    halt: bool = False

    def depart(self, end: int, free: bool = False) -> bool:
        if self.stops or end == self.town:
            return False
        hours, cost, path = route(self.town, end, free)
        if cost > self.gold or hours > self.food:
            return False
        self.stops = path[1:]
        return True

    def redirect(self, end: int, free: bool = False) -> bool:
        """Replan from either end of the current leg, retaining its paid toll."""
        if not self.progress:
            hours, cost, path = route(self.town, end, free)
            if hours > self.food or cost > self.gold:
                return False
            self.stops = path[1:]
        else:
            a, b = self.town, self.stops[0]
            length = route(a, b)[0]
            options = []
            for origin, via, done in ((a, b, self.progress), (b, a, length - self.progress)):
                hours, cost, path = route(via, end, free)
                remaining = length - done + hours
                if remaining <= self.food and cost <= self.gold:
                    options.append((remaining, cost, origin, done, path))
            if not options:
                return False
            _, _, self.town, self.progress, self.stops = min(options)
        self.halt = False
        return True

    def tick(self) -> None:
        if not self.stops:
            return
        hours, toll, _ = route(self.town, self.stops[0])
        if not self.progress:
            self.gold -= toll
        self.hour += 1
        self.food -= 1
        self.progress += 1
        if self.progress == hours:
            self.town = self.stops[0]
            self.stops = () if self.halt else self.stops[1:]
            self.halt = False
            self.progress = 0

    def provision(self) -> bool:
        if self.stops or self.food >= 36:
            return False
        if self.gold >= 10:
            self.gold -= 10
        else:
            self.hour += 12
        self.food = min(36, self.food + 18)
        return True
