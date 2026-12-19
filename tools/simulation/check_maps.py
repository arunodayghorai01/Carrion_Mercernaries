"""Run 100 mixed-size AI skirmishes per battlefield and list failing seeds."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from carrion.combat.battlefield import PRESETS, generate_field
from carrion.combat.skirmish import Battle, Fighter


def run(idx: int):
    preset = PRESETS[idx]
    counts = Counter()
    bad = []
    for seed in range(100):
        n, m = (2, 2) if seed < 50 else (6, 8)
        teams = tuple(
            [
                Fighter((0, 0), ("Swordsman", "Archer", "Spearman", "Axeman")[i % 4])
                for i in range(size)
            ]
            for size in (n, m)
        )
        b = Battle(seed, rosters=teams, preset=preset)
        _, left, right = generate_field(seed, preset)
        assert len(set(left + right)) == 16
        while not b.over:
            c = b.decide()
            if not b.play(c) or len(b.commands) > 6000:
                bad.append((seed, c))
                break
        if b.round > 100:
            bad.append((seed, "cap"))
        counts[
            "draw"
            if b.round > 100 or not (b.living(0) or b.living(1))
            else "ally"
            if b.living(0)
            else "enemy"
        ] += 1
    return preset, counts, bad


if __name__ == "__main__":
    with ProcessPoolExecutor(5) as pool:
        for result in pool.map(run, range(5)):
            print(result, flush=True)
            if result[2]:
                raise SystemExit(1)
