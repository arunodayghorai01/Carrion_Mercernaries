"""Hex facing, links and shared reaction rules. No UI or independent rolls."""

from typing import TYPE_CHECKING

from carrion.combat import native
from carrion.combat.battlefield import ray
from carrion.combat.duel import Cell, Duel, Fighter, adjacent, distance, exertion, step_cost
from carrion.combat.gear import FRONT, REAR, SIDE, Approach, Forecast

if TYPE_CHECKING:
    from carrion.combat.skirmish import Battle

DIRECTIONS = ("E", "SE", "SW", "W", "NW", "NE")


def ring(p: Cell) -> tuple[Cell, ...]:
    x, y = p
    r = x + y % 2
    return ((x + 1, y), (r, y + 1), (r - 1, y + 1), (x - 1, y), (r - 1, y - 1), (r, y - 1))


def direction(p: Cell, target: Cell) -> int:
    return ring(p).index(ray(p, target)[1])


def angle(source: Cell, defender: Fighter) -> str:
    return approach(source, defender).name


def approach(source: Cell, defender: Fighter) -> Approach:
    if defender.facing is None or source == defender.pos:
        return FRONT
    delta = (direction(defender.pos, source) - defender.facing) % 6
    return REAR if delta == 3 else SIDE if delta in (2, 4) else FRONT


def attack_value(shot: Forecast, target: Fighter, linked: bool = False) -> float:
    """Evaluate hit, block, kill and morale outcomes before committing a roll."""
    arc = shot.approach
    if native.enabled:
        return native.attack_value(
            shot.hit,
            shot.block,
            shot.normal.hp,
            shot.normal.wear,
            shot.blocked.hp,
            shot.blocked.wear,
            target.hp,
            arc.morale_loss + arc.morale_gain,
            int(linked and arc == REAR),
        )
    value = 0.0
    for impact, chance in ((shot.normal, 100 - shot.block), (shot.blocked, shot.block)):
        outcome = 0.2 * impact.wear
        if impact.hp:
            outcome += min(target.hp, impact.hp)
            if impact.hp >= target.hp:
                outcome += 5
            else:
                outcome += (arc.morale_loss + arc.morale_gain) / 10
                if linked and arc == REAR:
                    outcome += 1
        value += outcome * chance * shot.hit / 10000
    return value


def links(b: "Battle", visible: set[int] | None = None) -> dict[tuple[int, int], str]:
    result = {}
    if not b.tactics:
        return result
    for side in (0, 1):
        ids = [
            k
            for k in b.living(side)
            if (visible is None or k in visible)
            and not b.units[k].routed
            and not b.units[k].disrupted
        ]
        for n, i in enumerate(ids):
            a = b.units[i]
            for j in ids[n + 1 :]:
                other = b.units[j]
                if a.facing != other.facing or other.pos not in adjacent(a.pos, b.tiles):
                    continue
                if a.wall and other.wall:
                    result[i, j] = "Spear Line"
                elif a.shield and other.shield:
                    result[i, j] = "Shield Wall"
    return result


def exits(b: "Battle", start: Cell, end: Cell, known: list[int]) -> list[int]:
    if b.pinned:
        return []
    result = []
    for k in b.order:
        if k not in known:
            continue
        f = b.units[k]
        if (
            f.on_field
            and not f.routed
            and not f.reacted
            and f.weapon != "Bow"
            and not f.stamina_block("strike")
            and start in adjacent(f.pos, b.tiles)
            and start != end  # Circling also leaves a threatened hex.
        ):
            result.append(k)
    return result


def risks(b: "Battle", path: list[Cell]) -> list[tuple[int, int]]:
    known = b.known(b.side[b.actor])
    start = b.active.pos
    for n, end in enumerate(path, 1):
        reactors = exits(b, start, end, known)
        if reactors:
            return [(n, k) for k in reactors]
        start = end
    return []


def move_step(b: "Battle", end: Cell) -> int | None:
    """Resolve voluntary departures, pay once and resolve overlapping entry walls."""
    a = b.active
    start = a.pos
    fleeing = a.routed
    last = None
    for k in exits(b, start, end, b.enemies):
        f = b.units[k]
        before = a.hp
        duel = Duel([f, a], ap=4, round=b.round, tiles=b.tiles, external_turns=True)
        duel.rng = b.rng
        if not duel.play("strike"):
            continue
        f.reacted = True
        if (
            a.bleeding
            and duel.impact
            and duel.impact.hp
            and any("Bleeding:" in line for line in duel.log)
        ):
            b.bleeder[b.actor] = k
        b.record_hit(k, b.actor, before - a.hp, "Opportunity")
        b.log.extend(duel.log)
        b.counter_contacts.append((k, start, False, duel.impact, before - a.hp))
        b.reactions.append((k, "Opportunity", before - a.hp))
        b.log.append(f"{f.callsign} / Opportunity / {a.callsign} -{before - a.hp} HP")
        last = k
        if not a.hp or (a.routed and not fleeing):
            break
    if last is not None:
        b.pinned = True
        b.log.append(f"{a.callsign} / Opportunity stopped movement at {start}")
        return last
    b.ap[b.actor] -= step_cost(b.tiles, start, end)
    a.adjust_stamina(-exertion(start, [end], b.tiles), b.log)
    a.pos = end
    if b.tactics:
        a.facing = direction(start, end)
    last = None
    for k in (b.order if b.tactics else b.enemies):
        f = b.units[k]
        if (
            b.side[k] == b.side[b.actor]
            or not f.on_field
            or f.routed
            or not f.wall
            or f.stamina_block("reaction")
            or distance(start, f.pos) <= 1
            or f.pos not in adjacent(end, b.tiles)
        ):
            continue
        before = a.hp
        duel = b.pair(k)
        duel.spearwall(a, f, start)
        if duel.impact:
            duel.impact_morale(f, a, False, False, 0)
        b.log.extend(duel.log)
        b.record_hit(k, b.actor, before - a.hp, "Spearwall")
        b.counter_contacts.append((k, end, True, duel.impact, before - a.hp))
        b.reactions.append((k, "Spearwall", before - a.hp))
        last = k
        if not b.tactics or not a.hp or a.pos != end or a.routed:
            break
    return last
