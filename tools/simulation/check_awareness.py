"""Run against the release with --baseline, then compare the working tree with --compare."""

import argparse
import hashlib
import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from carrion.combat.battlefield import PRESETS
from carrion.combat.duel import Fighter
from carrion.combat.skirmish import Battle

KINDS = ("Swordsman", "Archer", "Spearman", "Axeman")


def match(preset: str, seed: int, left: int, measure: bool) -> dict:
    def team(count: int) -> list[Fighter]:
        return [Fighter((0, 0), KINDS[i % 4]) for i in range(count)]

    b = Battle(seed, rosters=(team(left), team(14 - left)), preset=preset)
    counts = Counter(shots=0, covered=0, interceptions=0, rest=0, stalls=0, rejected=0)
    turn = None
    better = set()
    while not b.over:
        if len(b.commands) >= 10000:
            counts["stalls"] += 1
            break
        if measure and turn != (b.round, b.actor):
            from carrion.combat.awareness import incoming, preview

            turn = (b.round, b.actor)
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
                counts["option"] += bool(better)
                counts["armed"] += armed
        c = b.decide()
        shooter = b.active
        if c.action in ("strike", "skill") and shooter.weapon == "Bow":
            counts["shots"] += 1
            counts["covered"] += bool(b.tiles.cover(shooter.pos, b.units[c.target].pos).penalty)
        counts["rest"] += c.action == "rest"
        if not b.play(c):
            counts["rejected"] += 1
            break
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
    replay = repr((b.commands, units, b.ap, b.log, b.rng.getstate()))
    return dict(
        counts,
        map=preset,
        seed=seed,
        left_size=left,
        result=result,
        rounds=min(b.round, 100),
        digest=hashlib.sha256(replay.encode()).hexdigest(),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", action="store_true")
    parser.add_argument("--compare", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = [match(p, s, n, not args.baseline) for p in PRESETS for s in range(10) for n in (6, 8)]
    args.output.write_text(json.dumps(rows, indent=2))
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
                ]
            },
        )
    if args.compare:
        old = json.loads(args.compare.read_text())
        if len(old) != len(rows) or any(
            any(row.get(k) != v for k, v in base.items())
            for base, row in zip(old, rows, strict=True)
        ):
            raise SystemExit("Battle comparison failed")


if __name__ == "__main__":
    main()
