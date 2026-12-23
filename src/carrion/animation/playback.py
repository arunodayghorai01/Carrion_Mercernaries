"""Build presentation-only movement segments from observed contact cells."""

from copy import copy
from dataclasses import dataclass

from carrion.animation.attacks import STEP, WALL_DRIVE, WALL_RECOVERY, track
from carrion.combat.duel import Cell, Fighter
from carrion.combat.gear import Impact


@dataclass(frozen=True)
class Segment:
    start: Cell
    end: Cell
    seconds: float
    source: int | None = None
    wall: bool = False
    impact: Impact | None = None
    damage: int = 0
    contact: float = 0.0

    @property
    def hit(self) -> bool:
        return self.impact is not None

    @property
    def outcome(self) -> str:
        if not self.impact:
            return "MISS"
        if self.impact.shield:
            return f"BLOCK -{self.damage} HP" if self.damage else "BLOCK"
        return f"-{self.damage} HP" if self.damage else "0 HP"


def movement(
    origin: Cell,
    path: list[Cell],
    final: Cell,
    units: list[Fighter],
    counters: list[tuple[int, Cell, bool, Impact | None, int]],
) -> list[Segment]:
    """Pause at departures, then resolve entry walls in combat order, including pushback."""
    cells = [origin, *path]
    result = []
    index = 0
    for source, cell, wall, impact, damage in counters:
        if cell not in cells[index:]:
            return []
        while cells[index] != cell:
            result.append(Segment(cells[index], cells[index + 1], STEP))
            index += 1
        clip = track(units[source], False)
        duration = WALL_DRIVE + WALL_RECOVERY if wall else clip.seconds
        contact = WALL_DRIVE / duration if wall else clip.contact
        result.append(Segment(cell, cell, duration, source, wall, impact, damage, contact))
    if final not in cells:
        return []
    stop = cells.index(final)
    while index != stop:
        nxt = index + (1 if index < stop else -1)
        result.append(Segment(cells[index], cells[nxt], STEP))
        index = nxt
    return result


def sample(segments: list[Segment], elapsed: float) -> tuple[Segment, float]:
    for segment in segments:
        if elapsed < segment.seconds:
            return segment, max(0.0, elapsed / segment.seconds)
        elapsed -= segment.seconds
    return segments[-1], 1.0


def mover_pose(
    before: Fighter, segments: list[Segment], current: Segment, progress: float
) -> Fighter:
    """Only apply contacts already seen. Preserve the authoritative battle state."""
    pose = copy(before)
    for part in segments:
        if part is current and progress < part.contact:
            break
        if part.impact:
            pose.hp = max(0, pose.hp - part.damage)
            pose.armour = max(0, pose.armour - part.impact.wear)
            pose.shield = max(0, pose.shield - part.impact.shield)
            pose.guard = False
        if part is current:
            break
    return pose
