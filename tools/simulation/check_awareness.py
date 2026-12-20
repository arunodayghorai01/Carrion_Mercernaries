"""Run against the release with --baseline, then compare the working tree with --compare."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path
from statistics import median, quantiles
from time import perf_counter_ns

from carrion.combat.battlefield import PRESETS
from carrion.combat.duel import Fighter
from carrion.combat.skirmish import Battle

KINDS = ("Swordsman", "Archer", "Spearman", "Axeman")


def match(
    preset: str,
    seed: int,
    left: int,
    measure: bool,
    *,
    right: int | None = None,
    balance: bool = False,
) -> dict:
    if balance and not measure:
        raise ValueError("Balance analysis requires activation measurements")

    def team(count: int) -> list[Fighter]:
        return [Fighter((0, 0), KINDS[i % 4]) for i in range(count)]

    right = right or 14 - left
    b = Battle(seed, rosters=(team(left), team(right)), preset=preset)
    timings = []
    first = None
    stages = Counter()
    stamina = 0.0
    counts = Counter(shots=0, covered=0, interceptions=0, rest=0, stalls=0, rejected=0)
    turn = None
    better = set()
    screened = set()
    forfeit = False
    visited = set()
    pacing: dict[str, Counter] = defaultdict(Counter)
    rested_last: set[int] = set()
    progressed = False
    while not b.over:
        if len(b.commands) >= 10000:
            counts["stalls"] += 1
            break
        if measure and turn != (b.round, b.actor):
            from carrion.combat.awareness import incoming, preview

            turn = (b.round, b.actor)
            if balance:
                progressed = False
                kit = pacing[f"{b.active.weapon}/{b.active.suit}/{b.active.offhand}"]
                kit[f"start_{b.active.fatigue.name}"] += 1
                screened = set()
                visited = {b.active.pos}
                ready = not b.active.routed and any(
                    b.allowed(j, s) for j in b.known(b.side[b.actor]) for s in (False, True)
                )
                forfeit = ready
                counts["ready"] += ready
                stages[b.active.fatigue.name] += 1
                stamina += b.active.stamina / b.active.max_stamina
            better = set()
            threats = incoming(b, b.active.pos)
            if threats and not b.active.routed:
                counts["threatened"] += 1
                armed = False
                for cell, path in b.paths().items():
                    if not path:
                        continue
                    plan = preview(b, path)
                    if plan.wall is not None:
                        continue
                    if balance and not plan.shots:
                        screened.add(cell)
                    changes = [
                        plan.shots[i].penalty - old.penalty
                        for i, old in threats.items()
                        if i in plan.shots
                    ]
                    if (
                        any(delta > 0 for delta in changes)
                        and all(delta >= 0 for delta in changes)
                        and plan.shots.keys() <= threats.keys()
                    ):
                        better.add(cell)
                        armed |= plan.can_attack
                if balance:
                    counts["escape_option"] += bool(screened)
                counts["option"] += bool(better)
                counts["armed"] += armed
        start = perf_counter_ns()
        c = b.decide()
        if balance:
            timings.append((perf_counter_ns() - start) / 1e6)
        current_round = b.round
        shooter = b.active
        if balance:
            before = shooter.fatigue.name
            reserve = shooter.stamina
        if c.action in ("strike", "skill") and shooter.weapon == "Bow":
            counts["shots"] += 1
            counts["covered"] += bool(b.tiles.cover(shooter.pos, b.units[c.target].pos).penalty)
        counts["rest"] += c.action == "rest"
        if not b.play(c):
            counts["rejected"] += 1
            break
        if balance:
            after = shooter.fatigue.name
            kit[f"{c.action}_before_{before}"] += 1
            kit[f"{c.action}_after_{after}"] += 1
            kit[f"{c.action}_net_sta"] += shooter.stamina - reserve
            progressed |= c.action in ("move", "strike", "skill", "wall")
            if c.action == "rest":
                kit["rest_without_progress"] += not progressed
                kit["consecutive_rest"] += c.actor in rested_last
            if c.action == "move":
                counts["revisit"] += shooter.pos in visited
                visited.add(shooter.pos)
                if shooter.pos in screened:
                    counts["escaped"] += 1
                    screened.clear()
            if c.action in ("strike", "skill"):
                forfeit = False
            if turn != (b.round, b.actor) or b.over:
                counts["no_attack"] += forfeit
                kit[f"end_{after}"] += 1
                if c.action == "rest":
                    rested_last.add(c.actor)
                else:
                    rested_last.discard(c.actor)
        if balance and first is None and any(f.hp == 0 for f in b.units):
            first = current_round
        if c.action == "move" and shooter.pos in better:
            counts["chosen"] += 1
            better.clear()
        counts["interceptions"] += b.interception is not None
    result = (
        "cap"
        if b.round > 100
        else "incomplete"
        if not b.over
        else "left"
        if b.living(0)
        else "right"
    )
    units = [dict(asdict(f), milestones=sorted(f.milestones)) for f in b.units]
    # Preserve the v0.0.5 digest for matches without optional facing rules.
    for unit in units:
        unit.pop("facing", None)
        unit.pop("reacted", None)
        unit.pop("disrupted", None)
    replay = repr((b.commands, units, b.ap, b.log, b.rng.getstate()))
    if balance:
        if b.over:
            result_rows = b.results().rows
            assert [r.kills for r in result_rows] == b.kills
            assert [r.damage for r in result_rows] == b.damage
            assert sum(b.damage) == sum(f.stats.hp - f.hp for f in b.units)
            assert sum(b.kills) == sum(f.hp == 0 for f in b.units)
            assert all((r.fatal_hit is not None) == (r.hp == 0) for r in result_rows)
        for f, kills in zip(b.units, b.kills, strict=True):
            bucket = pacing[f"{f.weapon}/{f.suit}/{f.offhand}"]
            bucket["kills"] += kills
            bucket["deaths"] += f.hp == 0
            bucket["exits"] += f.lost
        counts.update(
            right_size=right,
            deaths=sum(f.hp == 0 for f in b.units),
            exits=sum(f.lost for f in b.units),
        )
        extra = {
            "pacing": pacing,
            "first_death": first,
            "decision_ms": timings,
            "stages": stages,
            "stamina_sum": stamina,
        }
    else:
        extra = {}
    return dict(
        counts,
        **extra,
        map=preset,
        seed=seed,
        left_size=left,
        result=result,
        rounds=min(b.round, 100),
        digest=hashlib.sha256(replay.encode()).hexdigest(),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--balance",
        action="store_true",
        help="Include 6v6 controls, casualties, stamina and AI timings",
    )
    parser.add_argument("--baseline", action="store_true")
    parser.add_argument(
        "--seed-start", type=int, default=0, help="First of ten consecutive seeds per map"
    )
    parser.add_argument("--compare", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.balance and args.baseline:
        parser.error("--balance requires movement forecasts")
    sizes = [(6, 8), (8, 6), (6, 6)] if args.balance else [(6, 8), (8, 6)]
    rows = [
        match(p, s, n, not args.baseline, right=m, balance=args.balance)
        for p in PRESETS
        for s in range(args.seed_start, args.seed_start + 10)
        for n, m in sizes
    ]
    if args.compare and args.compare.resolve() == args.output.resolve():
        parser.error("Choose a different output file from the reference")
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(json.dumps(rows, indent=2))
    if args.balance:
        totals: dict[str, Counter] = defaultdict(Counter)
        for row in rows:
            for kit, values in row["pacing"].items():
                totals[kit].update(values)
        fields = (
            "start_Exhausted", "start_Collapsing", "end_Exhausted", "end_Collapsing",
            "rest_without_progress", "consecutive_rest", "kills", "deaths", "exits",
        )
        for kit, values in sorted(totals.items()):
            print(kit, {key: values[key] for key in fields})
        for left, right in sizes:
            group = [r for r in rows if (r["left_size"], r["right_size"]) == (left, right)]
            stages = sum((Counter(r["stages"]) for r in group), Counter())
            times = [t for r in group for t in r["decision_ms"]]
            print(f"{left}v{right}", Counter(r["result"] for r in group), stages)
            print(
                {
                    k: sum(r.get(k, 0) for r in group)
                    for k in (
                        "rounds",
                        "deaths",
                        "exits",
                        "rest",
                        "chosen",
                        "option",
                        "armed",
                        "escape_option",
                        "escaped",
                        "ready",
                        "no_attack",
                        "revisit",
                        "shots",
                        "covered",
                        "interceptions",
                    )
                }
            )
            if times and stages.total():
                print(
                    "Mean starting stamina %",
                    round(100 * sum(r["stamina_sum"] for r in group) / stages.total(), 2),
                    "AI median/p95 ms",
                    round(median(times), 3),
                    round(quantiles(times, n=100)[94], 3),
                )
    for name in (*PRESETS, "Total"):
        group = [r for r in rows if name == "Total" or r["map"] == name]
        print(
            name,
            Counter(r["result"] for r in group),
            {
                key: sum(r.get(key, 0) for r in group)
                for key in [
                    "rounds",
                    "shots",
                    "covered",
                    "interceptions",
                    "rest",
                    "stalls",
                    "rejected",
                    "threatened",
                    "option",
                    "armed",
                    "chosen",
                    "escape_option",
                    "escaped",
                    "ready",
                    "no_attack",
                    "revisit",
                ]
            },
        )
    if args.compare:
        old = json.loads(args.compare.read_text())
        if len(old) != len(rows) or any(
            any(row.get(k) != v for k, v in base.items() if k != "decision_ms")
            for base, row in zip(old, rows, strict=True)
        ):
            raise SystemExit("Battle comparison failed")


if __name__ == "__main__":
    main()
