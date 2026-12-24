"""Read-only skirmish projections using the active side's current knowledge."""

from __future__ import annotations

from copy import copy
from dataclasses import dataclass
from typing import TYPE_CHECKING

from carrion.combat import tactics
from carrion.combat.battlefield import Board, vision
from carrion.combat.duel import Cell, adjacent, cost, distance, exertion, routes
from carrion.combat.gear import Cover

if TYPE_CHECKING:
    from carrion.combat.skirmish import Battle


@dataclass(frozen=True)
class MovePreview:
    steps: int
    ap: int
    stamina: int
    fatigue: str
    wall: int | None
    shots: dict[int, Cover]
    actions: dict[str, str]
    can_attack: bool
    opportunity: tuple[int, ...] = ()


def incoming(b: Battle, cell: Cell) -> dict[int, Cover]:
    """Potential bow lines including Long Shot, independent of enemy turn budgets."""
    side = b.side[b.actor]
    known = b.known(side)
    occupied = {b.units[k].pos for k in b.living(side) if k != b.actor}
    return bow_lines(b, cell, known, occupied)


def bow_lines(b: Battle, cell: Cell, known: list[int], occupied: set[Cell]) -> dict[int, Cover]:
    """Reuse the same visible occupants across candidate hexes within a decision."""
    shots = {}
    for k in known:
        f = b.units[k]
        if f.routed or f.weapon != "Bow":
            continue
        span = distance(f.pos, cell)
        if span > f.arm.reach and not f.skill.minimum <= span <= f.skill.reach:
            continue
        if isinstance(b.tiles, Board):
            if span > vision(f) or not b.tiles.clear(f.pos, cell, units=occupied):
                continue
            shots[k] = b.tiles.cover(f.pos, cell)
        else:
            shots[k] = Cover()
    return shots


def wall_zones(b: Battle) -> dict[Cell, list[int]]:
    zones: dict[Cell, list[int]] = {}
    for k in b.known(b.side[b.actor]):
        f = b.units[k]
        if f.wall and not f.stamina_block("reaction"):
            for p in adjacent(f.pos, b.tiles):
                zones.setdefault(p, []).append(k)
    return zones


def preview(b: Battle, path: list[Cell]) -> MovePreview:
    """Project a non-empty Battle.paths() route through the first known reaction."""
    zones = wall_zones(b)
    actor = b.active
    previous = actor.pos
    wall = None
    risks = tactics.risks(b, path)
    opportunity = ()
    for n, p in enumerate(path, 1):
        if risks and n == risks[0][0]:
            opportunity = tuple(k for _, k in risks)
            path = path[:n-1]
            break
        wall = next((k for k in zones.get(p, []) if distance(previous, b.units[k].pos) > 1), None)
        if wall is not None:
            path = path[:n]
            break
        previous = p
    moved = copy(actor)
    moved.pos = path[-1] if path else actor.pos
    moved.stamina -= exertion(actor.pos, path, b.tiles)
    ap = b.ap[b.actor] - cost(actor.pos, path, b.tiles)
    if ap == 1:
        side = b.side[b.actor]
        occupied = {b.units[k].pos for k in b.living(side) + b.known(side) if k != b.actor}
        if not b.tactics and (
            not isinstance(b.tiles, Board) or len(routes(moved, b.tiles, occupied, 1)) <= 1
        ):
            ap = 0
    strike = "Needs 4 AP" if ap < 4 else moved.stamina_block("strike")
    skill = moved.skill_budget(ap, b.round)
    actions = {
        "Strike": strike,
        moved.skill.name: skill,
        "Guard": "Needs 2 AP" if ap < 2 else moved.stamina_block("guard"),
    }
    if moved.weapon == "Spear":
        actions["Spearwall"] = moved.wall_budget(ap)
    can_attack = False
    for k in b.known(b.side[b.actor]):
        span = distance(moved.pos, b.units[k].pos)
        if (
            (not strike and span <= moved.arm.reach)
            or (not skill and moved.skill.minimum <= span <= moved.skill.reach)
        ) and b.clear_attack(k, moved.pos):
            can_attack = True
            break
    return MovePreview(
        len(path),
        ap,
        moved.stamina,
        moved.fatigue.name,
        wall,
        incoming(b, moved.pos),
        actions,
        can_attack,
        opportunity,
    )
