"""World coordinates, continuous cross-country orders and local sight."""

from dataclasses import dataclass
from math import ceil, dist, sin

from .travel import Journey, route

Point = tuple[float, float]
XY = ((118, 332), (418, 266), (635, 146), (825, 315), (720, 527), (327, 513))
STEP = 1.0
TICKS = 40
WOODS = (
    (60, 171),
    (260, 367),
    (396, 384),
    (773, 126),
    (897, 446),
    (78, 552),
    (444, 98),
    (466, 445),
    (852, 578),
    (744, 223),
    (145, 228),
    (695, 356),
)
PEAKS = ((479, 222), (1750, 376), (810, 1320), (47, 952), (830, 123), (1431, 175))


def crosses(p: Point, q: Point, center: Point, rx: float, ry: float) -> bool:
    """Closest point on the segment in unit ellipse coordinates."""
    x, y = (p[0] - center[0]) / rx, (p[1] - center[1]) / ry
    dx, dy = (q[0] - p[0]) / rx, (q[1] - p[1]) / ry
    length = dx * dx + dy * dy
    f = min(1.0, max(0.0, -(x * dx + y * dy) / length)) if length else 0
    return (x + dx * f) ** 2 + (y + dy * f) ** 2 < 1


def blocked(p: Point, q: Point) -> bool:
    return any(crosses(p, q, (x / 2, y / 2), 24, 15) for x, y in PEAKS)


def clear_view(p: Point, q: Point) -> bool:
    if dist(p, q) <= 15:
        return True
    return not blocked(p, q) and not any(crosses(p, q, tree, 34, 20) for tree in WOODS)


def river(y: float) -> float:
    return 1136 + 70 * sin(y / 112) + 24 * sin(y / 48)


def bank(p: Point) -> float:
    return p[0] - river(2 * p[1]) / 2


def vertex(a: int, b: int, i: int) -> Point:
    if a > b:
        return vertex(b, a, 48 - i)
    if i == 0:
        return XY[a]
    if i == 48:
        return XY[b]
    x, y = XY[a]
    u, v = XY[b]
    return x + (u - x) * i / 48 + 9 * sin(i * 0.261799), y + (v - y) * i / 48 + 13 * sin(
        i * 0.392699
    )


def interpolate(p: Point, q: Point, f: float) -> Point:
    return p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f


def road_point(a: int, b: int, progress: float) -> Point:
    phase = 48 * progress / route(a, b)[0]
    i = min(47, int(phase))
    return interpolate(vertex(a, b, i), vertex(a, b, i + 1), phase - i)


def sight(hour: float, base: int) -> float:
    return base * (1 if 6 <= hour % 24 < 19 else 0.6)


def _trail(start: Point, end: Point) -> list[Point]:
    """Follow the bank around bends and use public bridges when changing sides."""
    if abs(bank(end)) < 14:
        return []

    def land(p: Point, q: Point) -> list[Point]:
        n = max(1, ceil(dist(p, q) / 8))
        out = []
        for i in range(1, n + 1):
            x, y = interpolate(p, q, i / n)
            edge = river(2 * y) / 2
            out.append((min(x, edge - 14) if bank(q) < 0 else max(x, edge + 14), y))
        out[-1] = q
        return out

    if bank(start) * bank(end) >= 0:
        return land(start, end)
    bridges = []
    for a, b in ((1, 2), (5, 4)):
        points = [vertex(a, b, i) for i in range(49)]
        left = max(i for i, p in enumerate(points) if bank(p) <= -16)
        right = min(i for i, p in enumerate(points) if bank(p) >= 16)
        bridge = points[left : right + 1]
        bridges.append(bridge if bank(start) < 0 else bridge[::-1])
    span = min(bridges, key=lambda pts: dist(start, pts[0]) + dist(end, pts[-1]))
    return land(start, span[0]) + span[1:] + land(span[-1], end)


def trail(start: Point, end: Point) -> list[Point]:
    path = _trail(start, end)
    previous = start
    for point in path:
        if blocked(previous, point) and not blocked(previous, previous):
            return []
        previous = point
    return path


@dataclass
class March:
    pos: Point
    path: list[Point]
    town: int | None = None
    ticks: int = 0

    def order(self, end: Point, town: int | None = None) -> bool:
        path = trail(self.pos, end)
        if not path:
            return False
        self.path = path
        self.town = town
        return True

    def tick(self, t: Journey) -> None:
        if not self.path:
            return
        if not t.food:
            t.hour += 6
            t.food += 4
        self.ticks += 1
        left = STEP
        while self.path and left > 0:
            d = dist(self.pos, self.path[0])
            if d > left:
                self.pos = interpolate(self.pos, self.path[0], left / d)
                break
            left -= d
            self.pos = self.path.pop(0)
        if self.ticks == TICKS or (not self.path and self.town is not None):
            self.ticks = 0
            t.hour += 1
            t.food -= 1
