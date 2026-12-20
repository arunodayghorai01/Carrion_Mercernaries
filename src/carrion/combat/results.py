"""Immutable battle results. List indices are deployment IDs, even for duplicate names."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from carrion.combat.duel import Fighter


@dataclass(frozen=True)
class Hit:
    round: int
    source: int | None
    victim: int
    cause: str
    damage: int
    fatal: bool


@dataclass(frozen=True)
class Result:
    id: int
    side: int
    name: str
    outcome: str
    hp: int
    damage: int
    kills: int
    condition: str
    fatal_hit: Hit | None


@dataclass(frozen=True)
class Report:
    outcome: str
    rounds: int
    seed: int
    rows: tuple[Result, ...]

    def counts(self, side: int) -> tuple[int, int, int]:
        outcomes = [r.outcome for r in self.rows if r.side == side]
        return outcomes.count("Survived"), outcomes.count("Fallen"), outcomes.count("Lost")


def report(
    units: Sequence["Fighter"], sides: Sequence[int], hits: Sequence[Hit], turn: int, seed: int
) -> Report:
    damage = [0] * len(units)
    kills = [0] * len(units)
    deaths = {}
    for hit in hits:
        if hit.fatal:
            deaths[hit.victim] = hit
        if hit.source is not None:
            damage[hit.source] += hit.damage
            kills[hit.source] += hit.fatal
    rows = tuple(
        Result(
            i,
            sides[i],
            f.callsign or f.kind,
            "Fallen" if not f.hp else "Lost" if f.lost else "Survived",
            f.hp,
            damage[i],
            kills[i],
            "Allowed to flee"
            if f.allowed_to_flee
            else "Routed off map"
            if f.lost
            else "Routed"
            if f.routed and f.hp
            else f.status,
            deaths.get(i),
        )
        for i, f in enumerate(units)
    )
    remaining = {r.side for r in rows if r.outcome == "Survived"}
    outcome = (
        "Draw" if turn > 100 or len(remaining) != 1 else ("Victory" if 0 in remaining else "Defeat")
    )
    return Report(outcome, min(turn, 100), seed, rows)
