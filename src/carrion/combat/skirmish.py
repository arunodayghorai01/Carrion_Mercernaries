"""Seeded initiative. Roster IDs follow interleaved deployment order."""

from copy import copy
from dataclasses import dataclass
from random import Random

from carrion.ai.positioning import defensive_move, exposure, firing_lane, thrust_position
from carrion.combat import battlefield, native
from carrion.combat import tactics as tactical
from carrion.combat.battlefield import Board, generate_field, vision
from carrion.combat.duel import (
    BOARD,
    STAGES,
    Cell,
    Duel,
    Fighter,
    adjacent,
    cost,
    distance,
    exertion,
    forecast,
    opening_order,
    routes,
)
from carrion.combat.gear import Cover, Forecast, Impact
from carrion.combat.results import Hit, Report, report

LIMIT = 8
DISENGAGE_DISTANCE = 4
EDGES = frozenset(p for p in BOARD if p[0] in (0, 19) or p[1] in (0, 15))
NAMES = (
    ("Aldric", "Edda", "Torren", "Hilda", "Bran", "Runa", "Edric", "Gwen"),
    ("Varro", "Orin", "Kest", "Soren", "Mara", "Rolf", "Ivar", "Kara"),
)
Rosters = tuple[list[Fighter], list[Fighter]]


def generate(seed: int) -> tuple[dict[Cell, str], list[Cell], list[Cell]]:
    rng = Random(f"map:{seed}")
    if native.enabled:
        return native.classic(rng)
    cells = sorted(BOARD)
    for _ in range(12):
        tiles = dict(
            zip(
                cells,
                rng.choices(
                    ["Grass", "Woods", "Mud", "Ridge", "Water", "Rock"],
                    weights=[59, 12, 7, 9, 5, 8],
                    k=len(cells),
                ),
                strict=True,
            )
        )
        free = [p for p in cells if tiles[p] != "Rock"]
        if not free:
            continue
        seen = {free[0]}
        stack = [free[0]]
        while stack:
            for q in adjacent(stack.pop(), tiles):
                if q not in seen:
                    seen.add(q)
                    stack.append(q)
        if len(seen) == len(free) and all(
            sum(p in seen for p in cells if p[0] in zone and 4 <= p[1] <= 11) >= 8
            for zone in (range(3, 6), range(14, 17))
        ):
            break
    else:
        tiles = dict.fromkeys(cells, "Grass")

    def starts(x: int, n: int) -> list[Cell]:
        return rng.sample(
            [p for p in cells if x <= p[0] < x + 3 and 4 <= p[1] <= 11 and tiles[p] != "Rock"], n
        )

    return tiles, starts(3, 6), starts(14, 8)


@dataclass(frozen=True)
class Command:
    actor: int
    action: str
    target: int | None = None
    cell: Cell | None = None


class Battle:
    def __init__(
        self,
        seed: int,
        kind: str = "Spearman",
        kit: tuple[str, str, str] = ("", "", ""),
        *,
        rosters: Rosters | None = None,
        preset: str = "Classic",
        tactics: bool = False,
    ):
        self.tactics = tactics
        self.pinned = False
        self.counter_contacts: list[tuple[int, Cell, bool, Impact | None, int]] = []
        self.reactions: list[tuple[int, str, int]] = []
        self.seed = seed
        self.tiles, left, right = (
            generate(seed) if preset == "Classic" else generate_field(seed, preset)
        )
        self.generator_version = battlefield.VERSION if isinstance(self.tiles, Board) else 0
        self.preset = getattr(self.tiles, "preset", "Classic")
        self.last_seen: list[dict[int, Cell]] = [{}, {}]
        self.contact = False
        self.last_impact: Impact | None = None
        self.interception: Cover | None = None
        self.rng = Random(f"combat:{seed}")
        if rosters is None:
            rosters = (
                [Fighter((0, 0), kind, *kit), Fighter((0, 0), "Archer")],
                [Fighter((0, 0), "Spearman"), Fighter((0, 0), "Axeman")],
            )
        if len(rosters) != 2 or any(not 1 <= len(team) <= LIMIT for team in rosters):
            raise ValueError("Each side needs 1 to 8 fighters")
        if len(rosters[0]) > len(left):
            extra = [
                p
                for p in sorted(BOARD)
                if 3 <= p[0] <= 5 and 4 <= p[1] <= 11 and p not in left and self.tiles[p] != "Rock"
            ]
            left.extend(Random(f"reserves:{seed}").sample(extra, LIMIT - len(left)))
        self.starting_kits = tuple(
            tuple((f.callsign, f.kind, f.weapon, f.suit, f.offhand) for f in team)
            for team in rosters
        )
        self.units: list[Fighter] = []
        self.side: list[int] = []
        for rank in range(max(map(len, rosters))):
            for side, team in enumerate(rosters):
                if rank >= len(team):
                    continue
                src = team[rank]
                f = Fighter((left, right)[side][rank], src.kind, src.weapon, src.suit, src.offhand)
                f.callsign = src.callsign or NAMES[side][rank]
                f.tactical = True
                if tactics:
                    f.facing = 3 * side
                self.units.append(f)
                self.side.append(side)
        self.order = opening_order(self.units, seed)
        self.actor = self.order[0]
        self.round = 1
        self.ap = [8] * len(self.units)
        self.damage = [0] * len(self.units)
        self.hits: list[Hit] = []
        self.kills = [0] * len(self.units)
        self.bleeder: dict[int, int] = {}
        self.log: list[str] = []
        self.commands: list[Command] = []
        self.visited: set[Cell] = set()
        self.last_origin: dict[int, Cell] = {}
        self.focus: dict[int, int] = {}

    def visible(self, side: int) -> set[Cell]:
        if not isinstance(self.tiles, Board):
            return BOARD
        return set().union(
            *(
                self.tiles.sight(f.pos, vision(f))
                for i, f in enumerate(self.units)
                if f.on_field and self.side[i] == side
            )
        )

    def known(self, side: int) -> list[int]:
        if not isinstance(self.tiles, Board):
            return self.living(1 - side)
        eyes = [self.units[i] for i in self.living(side)]
        return [
            j
            for j in self.living(1 - side)
            if any(self.units[j].pos in self.tiles.sight(f.pos, vision(f)) for f in eyes)
        ]

    def clear_attack(self, j: int, origin: Cell | None = None) -> bool:
        if not isinstance(self.tiles, Board):
            return True
        a = self.active
        pos = origin or a.pos
        target = self.units[j].pos
        # Hypothetical firing positions may see further than the current scout network.
        # Only use known occupants when planning a move. Revalidate after moving.
        if origin is not None:
            team = self.side[self.actor]
            ids = self.living(team) + self.known(team)
            occupied = {self.units[k].pos for k in ids if k != self.actor}
        else:
            occupied = {f.pos for f in self.units if f.on_field and f is not a}
        if a.weapon == "Bow":
            occupied.difference_update(self.units[k].pos for k in self.living(self.side[self.actor]))
        return distance(pos, target) <= vision(a) and self.tiles.clear(
            pos,
            target,
            units=occupied,
            melee=a.weapon != "Bow",
        )

    def living(self, side: int) -> list[int]:
        return [
            i for i in range(len(self.units)) if self.side[i] == side and self.units[i].on_field
        ]

    @property
    def over(self) -> bool:
        return not self.living(0) or not self.living(1) or self.round > 100

    @property
    def can_end_battle(self) -> bool:
        if self.over:
            return False
        allies = self.living(0)
        if self.known(0) != self.living(1):
            return False
        return all(
            self.units[j].routed
            and all(
                distance(self.units[j].pos, self.units[i].pos) >= DISENGAGE_DISTANCE for i in allies
            )
            for j in self.living(1)
        )

    def lose_routed(self, i: int, reason: str) -> None:
        f = self.units[i]
        f.wall = f.guard = False
        f.lost = True
        self.ap[i] = 0
        self.log.append(f"{f.callsign} lost / {reason}")

    @property
    def enemies(self) -> list[int]:
        return self.living(1 - self.side[self.actor])

    @property
    def active(self) -> Fighter:
        return self.units[self.actor]

    def pressed(self, pos: Cell) -> bool:
        return any(
            self.side[i] != self.side[self.actor] and f.on_field and distance(pos, f.pos) == 1
            for i, f in enumerate(self.units)
        )

    def forecast(self, a: Fighter, target: Fighter, origin: Cell | None = None,
                 *, skill: bool = False) -> Forecast:
        return forecast(a, target, origin, skill=skill, tiles=self.tiles,
                        pressured=a.weapon == "Bow" and self.pressed(origin or a.pos))

    def pair(self, j: int) -> Duel:
        g = Duel(
            [self.active, self.units[j]],
            ap=self.ap[self.actor],
            round=self.round,
            tiles=self.tiles,
            external_turns=True,
            pressured=self.active.weapon == "Bow" and self.pressed(self.active.pos),
        )
        g.rng = self.rng
        return g

    def paths(self, safe: bool = False, full: bool = False) -> dict[Cell, list[Cell]]:
        if self.pinned:
            return {self.active.pos: []}
        known = self.known(self.side[self.actor])
        danger = (
            {
                q
                for j in known
                if self.units[j].wall
                for q in adjacent(self.units[j].pos, self.tiles)
            }
            if safe
            else set()
        )
        return routes(
            self.active,
            self.tiles,
            {self.units[k].pos for k in self.living(self.side[self.actor]) + known},
            9999 if full else self.ap[self.actor],
            danger,
        )

    def known_enemy(self, side: int, j: int) -> bool:
        """Single-target equivalent of membership in known(side), with no stale cache."""
        if not isinstance(j, int) or not 0 <= j < len(self.units):
            return False
        if self.side[j] != 1 - side or not self.units[j].on_field:
            return False
        if not isinstance(self.tiles, Board):
            return True
        target = self.units[j].pos
        return any(
            target in self.tiles.sight(f.pos, vision(f))
            for i, f in enumerate(self.units)
            if self.side[i] == side and f.on_field
        )

    def allowed(self, j: int, skill: bool) -> bool:
        if (
            self.over
            or not self.known_enemy(self.side[self.actor], j)
            or self.active.routed
            or not self.clear_attack(j)
        ):
            return False
        if skill:
            return not self.pair(j).skill_block()
        return (
            self.ap[self.actor] >= 4
            and not self.active.stamina_block("strike")
            and distance(self.active.pos, self.units[j].pos) <= self.active.arm.reach
        )

    def results(self) -> Report:
        if not self.over:
            raise ValueError("Battle still in progress")
        return report(self.units, self.side, self.hits, self.round, self.seed)

    def record_hit(self, source: int | None, victim: int, lost: int, cause: str) -> None:
        if lost > 0:
            self.hits.append(
                Hit(self.round, source, victim, cause, lost, not self.units[victim].hp)
            )
            if source is not None:
                self.damage[source] += lost

    def casualty(self, j: int, killer: int | None) -> None:
        dead = self.units[j]
        self.ap[j] = 0
        dead.wall = False
        self.log.append(f"{self.units[j].callsign} fell")
        if killer is not None:
            self.kills[killer] += 1
        friends = self.living(self.side[j])
        foes = self.living(1 - self.side[j])
        for i in friends:
            f = self.units[i]
            f.spirit(-20 if distance(f.pos, dead.pos) <= 4 else -10, "ally fell", self.log)
            if len(friends) == 1:
                f.once(-15, "last survivor", self.log)
            if len(foes) > len(friends):
                f.once(-8, "outnumbered", self.log)
        for i in foes:
            if killer is not None and i != killer:
                self.units[i].spirit(6, "ally kill", self.log)
            if len(foes) > len(friends):
                self.units[i].once(5, "numerical advantage", self.log)

    def resolve_routes(self) -> None:
        for i, f in enumerate(self.units):
            if not f.on_field:
                continue
            if not f.routed:
                f.milestones.discard("routed")
                continue
            if "routed" not in f.milestones:
                f.milestones.add("routed")
                self.log.append(f"{f.callsign} routed at {f.pos}")
            f.wall = f.guard = False
            if f.pos in EDGES:
                self.lose_routed(i, f"fled the field at {f.pos}")

    def check_lines(self) -> None:
        self.resolve_routes()
        for i, f in enumerate(self.units):
            if not f.on_field:
                continue
            near = [
                j for j in self.living(1 - self.side[i]) if distance(f.pos, self.units[j].pos) == 1
            ]
            if len(near) > 1:
                f.once(-12, "surrounded", self.log)
            for k in self.living(self.side[i]):
                if k == i:
                    continue
                ally = self.units[k]
                if distance(f.pos, ally.pos) <= 3 and any(
                    distance(ally.pos, self.units[j].pos) == 1
                    for j in self.living(1 - self.side[i])
                ):
                    f.once(3, "ally engaged", self.log)
                if ally.routed:
                    f.once(-10, "ally broke", self.log)

        self.resolve_routes()

    def advance(self) -> None:
        self.pinned = False
        self.visited.clear()
        while not self.over:
            self.actor = self.order[(self.order.index(self.actor) + 1) % len(self.order)]
            i = self.actor
            if i == self.order[0]:
                self.round += 1
            if self.over:
                return
            f = self.active
            if not f.on_field:
                continue
            f.guard = f.wall = False
            f.reacted = False
            if f.bleeding:
                f.hp -= 1
                f.bleeding -= 1
                f.spirit(-3, "bleeding", self.log)
                f.health_check(self.log)
                killer = self.bleeder.get(i)
                self.record_hit(killer, i, 1, "Bleeding")
                self.log.append(f"{self.units[i].callsign} bled for 1 HP")
                if not f.hp:
                    if killer is not None and self.units[killer].on_field:
                        self.units[killer].spirit(12, "kill", self.log)
                    self.casualty(i, killer)
                    continue
            self.check_lines()
            if not f.on_field or self.over:
                continue
            self.ap[i] = f.activate(self.log)
            f.staggered = False
            self.log.append(f"Round {self.round} / {self.units[i].callsign} acts")
            return

    def play(self, c: Command) -> bool:
        i = self.actor
        if self.over or c.actor != i:
            return False
        a = self.active
        action = c.action
        if (c.cell is not None) != (action in ("move", "pivot")) or (c.target is not None) != (
            action in ("strike", "skill")
        ):
            return False
        if action == "end_battle":
            if not self.can_end_battle:
                return False
            self.commands.append(c)
            self.counter_contacts = []
            self.last_impact = None
            self.interception = None
            for j in self.living(1):
                self.units[j].allowed_to_flee = True
                self.lose_routed(j, "allowed to flee")
            self.log.append("Victory / pursuit called off")
            return True
        escaping = a.routed
        escape = self.escape_path() if escaping else []
        if escaping and c != self.escape_command(escape):
            return False
        if action in ("strike", "skill"):
            if c.target is None or not self.allowed(c.target, action == "skill"):
                return False
            j = c.target
        elif action == "pivot":
            if (
                not self.tactics
                or self.ap[i] < 1
                or a.wall
                or c.cell not in tactical.ring(a.pos)
                or tactical.direction(a.pos, c.cell) == a.facing
            ):
                return False
            j = self.enemies[0]
        elif action in ("move", "guard", "wall", "wait", "rest"):
            j = self.enemies[0]
        else:
            return False
        previous = [f.hp for f in self.units]
        known_before = set(self.known(self.side[i]))
        if action == "move":
            origin = a.pos
            path = escape if escaping else self.paths().get(c.cell)
            if not path:
                return False
            self.reactions = []
            self.counter_contacts = []
            for step in path:
                if any(f.on_field and f.pos == step for f in self.units):
                    if step == path[0]:
                        return False
                    break
                stop = tactical.move_step(self, step)
                if stop is not None:
                    j = stop
                g = self.pair(j)
                if stop is not None or set(self.known(self.side[i])) - known_before:
                    break
            self.visited.add(origin)
            self.last_origin[i] = origin
        elif action == "pivot":
            g = self.pair(j)
            a.facing = tactical.direction(a.pos, c.cell)
            self.ap[i] -= 1
            self.reactions = []
            self.log.append(f"{a.callsign} turned {tactical.DIRECTIONS[a.facing]}")
        else:
            g = self.pair(j)
            before = self.units[j].bleeding
            if not g.play(action):
                return False
            self.reactions = []
            self.ap[i] = g.ap
            if self.tactics and action in ("strike", "skill"):
                a.facing = tactical.direction(a.pos, self.units[j].pos)
            if self.units[j].bleeding > before or (
                self.units[j].bleeding == 3
                and g.impact
                and g.impact.hp
                and any("Bleeding:" in line for line in g.log)
            ):
                self.bleeder[j] = i
            if action in ("strike", "skill"):
                self.focus[self.side[i]] = j
        if action != "move":
            self.counter_contacts = []
        self.last_impact = g.impact if c.target is not None else None
        self.interception = g.interception
        self.contact = action == "move" and bool(set(self.known(self.side[i])) - known_before)
        if isinstance(self.tiles, Board):
            for side in (0, 1):
                self.last_seen[side].update({k: self.units[k].pos for k in self.known(side)})
        self.commands.append(c)
        self.log.append(
            f"{self.units[i].callsign} / {action}"
            + (
                f" / {self.units[j].callsign}"
                if c.target is not None
                else f" / {a.pos}"
                if action == "move"
                else ""
            )
        )
        self.log.extend(
            line.replace("You  /", self.units[i].callsign + "  /")
            for line in g.log
            if not line.startswith("You   /")
        )
        for victim, killer in ((i, j), (j, i)):
            lost = previous[victim] - self.units[victim].hp
            if action != "move":
                cause = a.skill.name if action == "skill" else a.weapon
                self.record_hit(killer, victim, lost, cause)
            if lost and not self.units[victim].hp:
                self.casualty(victim, killer)
        self.check_lines()
        road_step = self.ap[i] == 1 and isinstance(self.tiles, Board) and len(self.paths()) > 1
        pivot_left = self.tactics and self.ap[i] == 1 and not a.wall and not a.routed
        if not self.over and (
            not a.on_field or (self.ap[i] < 2 and not road_step and not pivot_left) or escaping
        ):
            self.ap[i] = 0
            self.advance()
        return True

    def escape_path(self) -> list[Cell]:
        start = self.active.pos
        if start in EDGES:
            return []
        for safe in (True, False):
            paths = self.paths(safe, full=True)
            exits = EDGES.intersection(paths)
            if not exits:
                continue

            def rank(p: Cell, paths=paths) -> tuple[int, int, Cell]:
                gap = min(
                    (distance(p, self.units[j].pos) for j in self.known(self.side[self.actor])),
                    default=0,
                )
                return cost(start, paths[p], self.tiles), -gap, p

            path = paths[min(exits, key=rank)]
            while path and (
                cost(start, path, self.tiles) > self.ap[self.actor]
                or exertion(start, path, self.tiles) > self.active.stamina
            ):
                path.pop()
            if path:
                return path
        return []

    def flee(self) -> Command:
        return self.escape_command(self.escape_path())

    def escape_command(self, path: list[Cell]) -> Command:
        if path:
            return Command(self.actor, "move", cell=path[-1])
        return Command(self.actor, "wait")

    def safe_approach(self, path: list[Cell]) -> bool:
        """Do not undo a move this activation or provoke a known free attack."""
        return self.visited.isdisjoint(path) and not tactical.risks(self, path)

    def better_angle(self, j: int, special: bool) -> Cell | None:
        """Take one safe step only if the same shot remains affordable and improves."""
        a, target = self.active, self.units[j]
        current = self.forecast(a, target, skill=special)
        if not current.cover.penalty:
            return None
        ap = a.skill.ap if special else 4
        action = "skill" if special else "strike"
        minimum, reach = (a.skill.minimum, a.skill.reach) if special else (1, a.arm.reach)
        best = (tactical.attack_value(current, target) if self.tactics else current.hit, 0)
        choice = None
        for pos in sorted(adjacent(a.pos, self.tiles)):
            travel = cost(a.pos, [pos], self.tiles)
            if self.ap[self.actor] < travel + ap:
                continue
            d = distance(pos, target.pos)
            if not minimum <= d <= reach:
                continue
            if not self.clear_attack(j, pos):
                continue
            moved = copy(a)
            moved.stamina -= exertion(a.pos, [pos], self.tiles)
            if moved.stamina_block(action):
                continue
            shot = self.forecast(moved, target, pos, skill=special)
            score = (tactical.attack_value(shot, target) if self.tactics else shot.hit, -travel)
            if (
                shot.cover.penalty < current.cover.penalty
                and score > best
                and self.safe_approach([pos])
                and self.paths(True).get(pos) == [pos]
                and self.paths().get(pos) == [pos]
            ):
                best, choice = score, pos
        return choice

    def paced_attack(self, target: int, special: bool) -> Command:
        """Keep a melee reserve if a cheaper strike avoids a severe fatigue stage."""
        a = self.active
        if special and a.weapon != "Bow":
            remaining = a.stamina - a.effort("skill")
            basic = a.stamina - a.effort("strike")
            if any(
                remaining * 100 <= limit * a.max_stamina < basic * 100 for limit, _ in STAGES[:2]
            ) and self.allowed(target, False):
                foe = self.units[target]
                hit = self.forecast(a, foe, skill=True)
                if hit.normal.hp < foe.hp:
                    special = False
        return Command(self.actor, "skill" if special else "strike", target)

    def standard_attack(self, targets: list[int]) -> Command | None:
        a = self.active
        for j in targets:
            options = [special for special in (False, True) if self.allowed(j, special)]
            if options:

                def score(special: bool, j: int = j) -> float:
                    hit = self.forecast(a, self.units[j], skill=special)
                    price = a.effort("skill" if special else "strike")
                    return hit.hit * (hit.normal.hp + hit.normal.wear / 4 + 1) - price * (
                        3 if a.fatigue.ap < 8 else 1
                    )

                special = max(options, key=score)
                return self.paced_attack(j, special)
        return None

    def tactical_attack(self, targets: list[int]) -> Command | None:
        """Rank legal attacks against visible enemies for both enemy and delegated AI."""
        linked = {k for pair in tactical.links(self, set(targets)) for k in pair}
        choices = []
        for j in targets:
            for special in (False, True):
                if not self.allowed(j, special):
                    continue
                action = "skill" if special else "strike"
                shot = self.forecast(self.active, self.units[j], skill=special)
                score = tactical.attack_value(shot, self.units[j], j in linked)
                price = self.active.effort(action)
                score -= price * (0.03 if self.active.fatigue.ap < 8 else 0.01)
                choices.append((score, -j, special))
        if not choices:
            return None
        _, neg, special = max(choices)
        return self.paced_attack(-neg, special)

    def decide(self) -> Command:
        command = self.autonomous()
        return self.tactical_choice(command) if self.tactics else command

    def tactical_choice(self, command: Command, *, keep_post: bool = False) -> Command:
        """Face approaching threats or spend surplus AP to outflank a defender."""
        a, i = self.active, self.actor
        if not self.tactics or a.routed or a.wall:
            return command
        known = self.known(self.side[i])
        if command.action in ("guard", "wait", "wall") and known:
            threat = min(known, key=lambda j: distance(a.pos, self.units[j].pos))
            pos = self.units[threat].pos
            reserve = {"guard": 2, "wait": 0, "wall": 6}[command.action]
            if self.ap[i] > reserve and tactical.angle(pos, a) != "Front":
                return Command(
                    i, "pivot", cell=tactical.ring(a.pos)[tactical.direction(a.pos, pos)]
                )
        if keep_post or command.action not in ("strike", "skill") or a.weapon == "Bow":
            return command
        j = command.target
        target = self.units[j]
        if tactical.angle(a.pos, target) == "Rear":
            return command
        from carrion.combat.awareness import preview

        skill = command.action == "skill"
        minimum, reach = (a.skill.minimum, a.skill.reach) if skill else (1, a.arm.reach)
        direct = self.forecast(a, target, skill=skill)
        linked = any(i in pair for pair in tactical.links(self, set(self.living(self.side[i]))))
        enemy_linked = any(j in pair for pair in tactical.links(self, set(known)))
        best = tactical.attack_value(direct, target, enemy_linked) + (0.5 if linked else 0)
        result = command
        for p, path in self.paths().items():
            if (
                not path
                or not minimum <= distance(p, target.pos) <= reach
                or tactical.angle(p, target) == "Front"
            ):
                continue
            if not self.clear_attack(j, p) or not self.safe_approach(path):
                continue
            plan = preview(self, path)
            if plan.wall is not None or plan.actions[a.skill.name if skill else "Strike"]:
                continue
            moved = copy(a)
            moved.stamina = plan.stamina
            score = tactical.attack_value(
                self.forecast(moved, target, p, skill=skill), target, enemy_linked
            ) - 0.25 * (self.ap[i] - plan.ap)
            if score > best:
                best = score
                result = Command(i, "move", cell=p)
        return result

    def autonomous(self) -> Command:
        i = self.actor
        a = self.active
        if a.routed:
            return self.flee()
        if a.stamina < max(16, a.effort("strike")) or (
            a.stamina * 100 <= 23 * a.max_stamina
            and not any(self.allowed(j, False) for j in self.enemies)
        ):
            return Command(i, "rest")

        def priority(j: int) -> int:
            b = self.units[j]
            return (
                b.hp * 2
                + b.armour // 5
                + distance(a.pos, b.pos) * 2
                + b.morale // 20
                - 4 * (b.fatigue.ap <= 6)
                - 5 * (j == self.focus.get(self.side[i]))
                - 4 * (b.weapon == "Bow")
            )

        if native.enabled:
            known = self.known(self.side[i])
            values = [len(known)]
            for j in known:
                foe = self.units[j]
                penalty = (
                    self.tiles.cover(a.pos, foe.pos).penalty
                    if isinstance(self.tiles, Board) and a.weapon == "Bow" else 0
                )
                values.extend((
                    j, foe.hp, foe.armour, distance(a.pos, foe.pos), foe.morale,
                    int(foe.fatigue.ap <= 6), int(j == self.focus.get(self.side[i])),
                    int(foe.weapon == "Bow"), penalty,
                ))
            targets = native.targets(values)
        else:
            targets = sorted(self.known(self.side[i]), key=priority)
            if isinstance(self.tiles, Board) and a.weapon == "Bow":
                targets.sort(
                    key=lambda j: priority(j) + self.tiles.cover(a.pos, self.units[j].pos).penalty // 5
                )
        if isinstance(self.tiles, Board) and not targets:
            if a.wall:
                return Command(i, "wait")
            paths = self.paths(True, True)
            memory = self.last_seen[self.side[i]]
            seen = self.visible(self.side[i])
            goals = [p for p in memory.values() if p not in seen]
            if not goals:
                goals = [
                    (16 if not self.side[i] else 3, 7),
                    (10, 3),
                    (10, 12),
                    (3 if not self.side[i] else 16, 8),
                ]
                goals = [goals[((self.round - 1) // 5 + i // 2) % 4]]
            goal = min(
                paths,
                key=lambda p: (
                    min(distance(p, q) for q in goals),
                    cost(a.pos, paths[p], self.tiles),
                ),
            )
            shortened = False
            for p in reversed(paths[goal]):
                if (
                    cost(a.pos, paths[p], self.tiles) <= self.ap[i]
                    and self.paths().get(p) == paths[p]
                    and self.safe_approach(paths[p])
                ):
                    # Shorten scouting marches before exhaustion while out of contact.
                    left = a.stamina - exertion(a.pos, paths[p], self.tiles)
                    if left * 100 <= STAGES[1][0] * a.max_stamina:
                        shortened = True
                        continue
                    return Command(i, "move", cell=p)
            return Command(i, "wait" if shortened or self.ap[i] < 2 else "guard")
        choice = self.tactical_attack(targets) if self.tactics else self.standard_attack(targets)
        if (post := defensive_move(self, targets, choice)) is not None:
            return Command(i, "move", cell=post)
        if (
            a.weapon == "Bow"
            and not isinstance(self.tiles, Board)
            and not self.visited
            and self.ap[i] >= 6
            and min(distance(a.pos, self.units[j].pos) for j in targets) == 1
        ):
            safe = self.paths(True)
            candidates = [
                p
                for p, path in safe.items()
                if cost(a.pos, path, self.tiles) <= self.ap[i] - 4
                and self.paths().get(p) == path
                and not tactical.risks(self, path)
            ]

            def gap(p: Cell) -> int:
                return min(distance(p, self.units[j].pos) for j in targets)

            if candidates and gap(dest := max(candidates, key=gap)) > 1:
                return Command(i, "move", cell=dest)
        if choice is not None:
            if (post := thrust_position(self, choice)) is not None:
                return Command(i, "move", cell=post)
            if not self.visited and a.weapon == "Bow" and isinstance(self.tiles, Board):
                dest = self.better_angle(choice.target, choice.action == "skill")
                if dest is not None:
                    return Command(i, "move", cell=dest)
            return choice
        target = self.units[targets[0]]
        ally_id = min(
            (
                k
                for k in self.living(self.side[i])
                if k != i and self.units[k].weapon == "Bow" and not self.units[k].routed
            ),
            key=lambda k: distance(self.units[k].pos, target.pos),
            default=None,
        )
        ally = self.units[ally_id] if ally_id is not None else None
        if (
            a.weapon == "Spear"
            and not self.pair(targets[0]).wall_block()
            and 2 <= distance(a.pos, target.pos) <= 3
            and ally is not None
            and distance(a.pos, ally.pos) <= 3
        ):
            return Command(i, "wall")
        if not a.wall:
            paths = self.paths(True, True)
            lane = firing_lane(self, ally_id, targets) if ally_id is not None else set()

            def rank(p: Cell) -> tuple[int, int, int, bool]:
                d = distance(p, target.pos)
                penalty = 0
                if (
                    isinstance(self.tiles, Board)
                    and d <= a.arm.reach
                    and not self.clear_attack(targets[0], p)
                ):
                    penalty = 30
                if a.weapon == "Bow":
                    penalty += 4 * max(0, 3 - min(distance(p, self.units[j].pos) for j in targets))
                elif ally is not None and distance(ally.pos, target.pos) <= 5:
                    penalty += distance(ally.pos, p)
                return (
                    max(0, d - a.arm.reach) * 8 + penalty,
                    cost(a.pos, paths[p], self.tiles) * 4 + exertion(a.pos, paths[p], self.tiles),
                    exposure(self, paths[p], targets)
                    if self.tactics and d <= a.arm.reach + 1
                    else 0,
                    p in lane,
                )

            goal = min(paths, key=rank)
            for p in reversed(paths[goal]):
                if (
                    cost(a.pos, paths[p], self.tiles) <= self.ap[i]
                    and self.paths().get(p) == paths[p]
                    and self.safe_approach(paths[p])
                ):
                    return Command(i, "move", cell=p)
        return Command(i, "guard" if self.ap[i] >= 2 else "wait")
