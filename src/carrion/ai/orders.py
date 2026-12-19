"""Player orders at command boundaries. Unassigned AI remains Battle.decide()."""

from dataclasses import dataclass
from typing import Literal

from carrion.combat.awareness import MovePreview, preview
from carrion.combat.battlefield import Board, ray, vision
from carrion.combat.duel import Cell, cost, distance, forecast
from carrion.combat.skirmish import Battle, Command

Job = Literal["manual", "auto", "hold", "protect", "advance"]


@dataclass(frozen=True)
class Assignment:
    decision: int
    actor: int
    job: Job
    target: int | None = None
    anchor: Cell | None = None


class Orders:
    def __init__(self) -> None:
        self.auto: set[int] = set()
        self.jobs: dict[int, Assignment] = {}
        self.history: list[Assignment] = []
        self.reasons: dict[int, str] = {}

    def assign(self, b: Battle, i: int, job: Job, target: int | None = None) -> None:
        allies = b.living(0)
        if i not in allies or job not in ("manual", "auto", "hold", "protect", "advance"):
            raise ValueError("Choose a living ally and a valid order")
        if (job == "protect" and (target not in allies or target == i)) or (
            job != "protect" and target is not None
        ):
            raise ValueError("Protect requires a different living teammate")
        change = Assignment(
            len(b.commands), i, job, target, b.units[i].pos if job == "hold" else None
        )
        self.history.append(change)
        self.reasons.pop(i, None)
        self.jobs.pop(i, None)
        if job == "manual":
            self.auto.discard(i)
        else:
            self.auto.add(i)
            if job != "auto":
                self.jobs[i] = change

    def reconcile(self, b: Battle) -> list[str]:
        """Called after each resolved command, including deaths and exits."""
        messages = []
        for i, order in list(self.jobs.items()):
            if not b.units[i].on_field:
                del self.jobs[i]
                self.reasons.pop(i, None)
            elif order.target is not None and not b.units[order.target].on_field:
                self.assign(b, i, "auto")
                reason = f"{b.units[order.target].callsign} left the field"
                self.reasons[i] = reason
                messages.append(f"{b.units[i].callsign} / Protect cleared / {reason}")
        self.auto.intersection_update(b.living(0))
        return messages

    def choose(self, b: Battle) -> Command:
        i = b.actor
        order = self.jobs.get(i)
        if not order or b.active.routed:
            return b.decide()
        command, reason = ordered_action(b, order)
        self.reasons[i] = reason
        return command


def best_attack(b: Battle, targets: list[int]) -> Command | None:
    a = b.active
    choices = []
    for j in targets:
        for special in (False, True):
            if b.allowed(j, special):
                shot = forecast(a, b.units[j], skill=special, tiles=b.tiles)
                score = shot.hit * (shot.normal.hp + shot.normal.wear / 4 + 1)
                choices.append((score, -j, special))
    if not choices:
        return None
    _, neg, special = max(choices)
    return Command(b.actor, "skill" if special else "strike", -neg)


def firing_lane(b: Battle, ward: int, targets: list[int]) -> set[Cell]:
    """Keep existing clear bow lines open, ignoring the protector's starting tile."""
    ally = b.units[ward]
    if ally.weapon != "Bow" or not isinstance(b.tiles, Board):
        return set()
    occupied = {b.units[k].pos for k in b.living(0) + targets if k != b.actor}
    lane = set()
    for j in targets:
        pos = b.units[j].pos
        if distance(ally.pos, pos) <= min(vision(ally), ally.skill.reach) and b.tiles.clear(
            ally.pos, pos, units=occupied
        ):
            lane.update(ray(ally.pos, pos)[1:-1])
    return lane


def ordered_action(b: Battle, order: Assignment) -> tuple[Command, str]:
    a, i = b.active, b.actor
    targets = b.known(0)
    threats = [j for j in targets if not b.units[j].routed]
    ap = b.ap[i]
    attack = best_attack(b, targets)
    if a.stamina < max(16, a.effort("strike")) and not attack:
        return Command(i, "rest"), "Low stamina"
    if order.job == "advance":
        if attack:
            return attack, "Target in reach"
        if not targets:
            return b.decide(), "Scouting / no enemy in sight"

    def defend(reason: str) -> tuple[Command, str]:
        nearest = min((distance(a.pos, b.units[j].pos) for j in threats), default=999)
        if not a.wall_budget(ap) and 2 <= nearest <= 3:
            return Command(i, "wall"), "Bracing against approach"
        if attack:
            return attack, reason
        if a.stamina * 100 <= 23 * a.max_stamina:
            return Command(i, "rest"), "Recovering stamina"
        return Command(i, "guard" if ap >= 2 and not a.stamina_block("guard") else "wait"), reason

    if order.anchor == a.pos:
        return defend("Holding position")
    if a.wall:
        return defend("Braced until next turn")
    paths = b.paths()
    options: dict[Cell, MovePreview] = {}
    for p, path in paths.items():
        if path and (plan := preview(b, path)).wall is None:
            options[p] = plan

    def danger(plan: MovePreview) -> int:
        return sum(100 - c.penalty for c in plan.shots.values())

    def move(p: Cell, reason: str) -> tuple[Command, str]:
        return Command(i, "move", cell=p), reason

    if order.anchor is not None:
        route = b.paths(True, True).get(order.anchor, [])
        for n in range(len(route), 0, -1):
            p = route[n - 1]
            if p in options and paths[p] == route[:n]:
                return move(p, "Returning to post")
        return defend("Return route blocked")

    if order.target is not None:
        ward = b.units[order.target].pos
        lane = firing_lane(b, order.target, targets)
        enemy = min(
            (b.units[j].pos for j in threats), key=lambda p: distance(p, ward), default=None
        )

        def screen(p: Cell) -> tuple[int, int, int]:
            gap = distance(p, ward)
            # Leave a clear shot even if the nearest open post is a hex farther away.
            return (max(0, gap - 2) + int(p in lane), gap, distance(p, enemy) if enemy else 0)

        better = [p for p in options if screen(p) < screen(a.pos)]
        if better:
            dest = min(
                better,
                key=lambda p: (
                    screen(p),
                    not options[p].can_attack,
                    danger(options[p]),
                    -options[p].ap,
                    p,
                ),
            )
            return move(dest, "Screening ally")
        return defend("Approach blocked" if distance(a.pos, ward) > 1 else "Covering ally")

    def gap(p: Cell) -> int:
        return min(distance(p, b.units[j].pos) for j in targets)

    candidates = [p for p, plan in options.items() if plan.can_attack or gap(p) < gap(a.pos)]
    if candidates:

        def rank(p: Cell) -> tuple[bool, int, int, int, Cell]:
            plan = options[p]
            return (not plan.can_attack, danger(plan) + gap(p) * 35, -plan.ap, -plan.stamina, p)

        return move(min(candidates, key=rank), "Closing on target")
    # Take a detour around an obstacle only along a legal, affordable prefix.
    routes = b.paths(True, True)
    goal = min(routes, key=lambda p: (gap(p), cost(a.pos, routes[p], b.tiles)))
    for n in range(len(routes[goal]), 0, -1):
        p = routes[goal][n - 1]
        if p in options and paths[p] == routes[goal][:n]:
            return move(p, "Detouring around obstacle")
    return defend("No safe advance")
