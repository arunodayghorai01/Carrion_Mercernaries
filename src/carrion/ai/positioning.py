"""Compare reachable positions against visible threats before committing a move."""

from __future__ import annotations

from copy import copy
from typing import TYPE_CHECKING

from carrion.combat.awareness import bow_lines, preview
from carrion.combat.battlefield import Board, ray, vision
from carrion.combat.duel import Cell, distance, forecast
from carrion.combat.tactics import angle, direction, risks

if TYPE_CHECKING:
    from carrion.combat.skirmish import Battle, Command


def firing_lane(b: Battle, ward: int, targets: list[int]) -> set[Cell]:
    """All presently clear shots, excluding the mover's original position."""
    ally = b.units[ward]
    if ally.weapon != "Bow" or ally.routed or not isinstance(b.tiles, Board):
        return set()
    occupied = {b.units[k].pos for k in b.living(b.side[b.actor]) + targets if k != b.actor}
    lane = set()
    for j in targets:
        pos = b.units[j].pos
        if distance(ally.pos, pos) <= min(vision(ally), ally.skill.reach) and b.tiles.clear(
            ally.pos, pos, units=occupied
        ):
            lane.update(ray(ally.pos, pos)[1:-1])
    return lane


def exposure(b: Battle, path: list[Cell], threats: list[int]) -> int:
    """Penalise offering a nearby melee fighter an exposed side or back."""
    if not b.tactics:
        return 0
    moved = copy(b.active)
    if path:
        moved.pos = path[-1]
        moved.facing = direction(path[-2] if len(path) > 1 else b.active.pos, moved.pos)
    return sum(
        {"Front": 0, "Side": 6, "Rear": 18}[angle(f.pos, moved)]
        for k in threats
        if (f := b.units[k]).weapon != "Bow"
        and not f.routed
        and distance(f.pos, moved.pos) <= f.arm.reach + 1
    )


def thrust_position(b: Battle, attack: Command) -> Cell | None:
    """Break a harmless adjacent spear exchange by opening Long Thrust range."""
    a = b.active
    if a.weapon != "Spear" or attack.action != "strike" or a.wall or b.visited:
        return None
    if not isinstance(b.tiles, Board):
        return None
    foe = b.units[attack.target]
    if distance(a.pos, foe.pos) != 1 or forecast(a, foe, tiles=b.tiles).raw:
        return None
    for p, path in b.paths().items():
        if len(path) != 1 or not a.skill.minimum <= distance(p, foe.pos) <= a.skill.reach:
            continue
        if not b.safe_approach(path) or not b.clear_attack(attack.target, p):
            continue
        plan = preview(b, path)
        if plan.wall is not None or plan.actions[a.skill.name]:
            continue
        moved = copy(a)
        moved.stamina = plan.stamina
        if forecast(moved, foe, p, skill=True, tiles=b.tiles).expected > 0:
            return p
    return None


def defensive_move(b: Battle, targets: list[int], attack: Command | None) -> Cell | None:
    """Seek protection once per activation. Never trade a ready attack for shelter."""
    a = b.active
    if b.visited or a.wall or not targets or not isinstance(b.tiles, Board):
        return None
    bow = a.weapon == "Bow"
    wounded = a.hp * 2 <= a.stats.hp
    threats = [j for j in targets if not b.units[j].routed]
    if not threats:
        return None
    archers = [j for j in threats if b.units[j].weapon == "Bow"]
    melee = [b.units[j] for j in threats if b.units[j].weapon != "Bow"]
    pressed = bow and any(distance(f.pos, a.pos) == 1 for f in melee)
    if not archers and not pressed:
        return None
    allies = [i for i in b.living(b.side[b.actor]) if i != b.actor]
    occupied = {b.units[k].pos for k in allies + targets}
    here = bow_lines(b, a.pos, archers, occupied)
    if not here and not pressed:
        return None
    lanes = set().union(*(firing_lane(b, i, targets) for i in allies))
    goal = b.units[targets[0]].pos
    start_gap = distance(a.pos, goal)
    start_risk = exposure(b, [], threats)
    # Prefer a clear shot from the protected side of a friendly melee screen.
    screens = (
        [b.units[k].pos for k in allies if b.units[k].weapon != "Bow" and not b.units[k].routed]
        if bow
        else []
    )
    best = None
    dest = None
    for p, path in b.paths().items():
        if not path or len(path) > 2 or p in lanes or p == b.last_origin.get(b.actor):
            continue
        gap = distance(p, goal)
        nearest = min((distance(p, f.pos) for f in melee), default=10)
        if nearest == 1 and (
            bow
            or wounded
            or any(distance(f.pos, a.pos) > 1 and distance(f.pos, p) == 1 for f in melee)
        ):
            continue
        shots = bow_lines(b, p, archers, occupied)
        if not pressed and (
            shots.keys() - here.keys() or any(c.penalty < here[j].penalty for j, c in shots.items())
        ):
            continue
        gain = sum(35 - c.penalty for c in here.values()) - sum(
            35 - c.penalty for c in shots.values()
        )
        if not pressed and gain <= 0:
            continue
        if risks(b, path):
            continue
        plan = preview(b, path)
        if plan.wall is not None:
            continue
        if attack:
            target = b.units[attack.target]
            special = attack.action == "skill"
            lo, hi = (a.skill.minimum, a.skill.reach) if special else (1, a.arm.reach)
            if (
                plan.actions[a.skill.name if special else "Strike"]
                or not lo <= distance(p, target.pos) <= hi
                or not b.clear_attack(attack.target, p)
            ):
                continue
            moved = copy(a)
            moved.stamina = plan.stamina
            if (
                forecast(moved, target, p, skill=special, tiles=b.tiles).expected
                < forecast(a, target, skill=special, tiles=b.tiles).expected
            ):
                continue
        elif not plan.can_attack and gap >= start_gap and not (wounded or pressed):
            continue
        if not plan.can_attack and gap > start_gap + 1:
            continue
        safety = gain + start_risk - exposure(b, path, threats)
        if not pressed and safety <= 0:
            continue
        screened = any(distance(p, q) == 1 and distance(q, goal) < gap for q in screens)
        score = (
            plan.can_attack,
            safety + min(nearest, 3) * 4 + 6 * screened if bow else safety - 3 * gap,
            plan.ap,
            plan.stamina,
        )
        if best is None or score > best:
            best, dest = score, p
    return dest
