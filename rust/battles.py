"""Compare complete AI battles and reports using both battlefield implementations."""

from dataclasses import asdict
from pathlib import Path
from sys import argv

from carrion.combat import native
from carrion.combat.battlefield import PRESETS, Board, edge, generate_field, ray
from carrion.combat.duel import Fighter
from carrion.combat.skirmish import Battle, generate


def play(seed: int, preset: str, use_rust: bool, tactics: bool) -> tuple:
    ray.cache_clear()
    native.enabled = use_rust

    def team(size: int) -> list[Fighter]:
        kinds = ("Swordsman", "Archer", "Spearman", "Axeman")
        return [Fighter((0, 0), kinds[i % len(kinds)]) for i in range(size)]

    battle = Battle(seed, rosters=(team(6), team(8)), preset=preset, tactics=tactics)
    while not battle.over:
        if len(battle.commands) >= 10000 or not battle.play(battle.decide()):
            raise AssertionError((seed, preset, len(battle.commands)))
    return (
        battle.commands,
        [asdict(unit) for unit in battle.units],
        battle.log,
        battle.ap,
        battle.rng.getstate(),
        asdict(battle.results()),
    )


def check_snapshot() -> None:
    native.enabled = True
    board = Board("Greenfields")
    a, b = (0, 0), (1, 0)
    assert native.cover(board, a, b) == ("", 0)
    board.fences.add(edge(a, b))
    assert native.cover(board, a, b) == ("Fence", 10)
    board.heights[a] = 1
    assert native.cover(board, a, b) == ("Fence", 5)
    board.objects[b] = "Wreck"
    assert native.cover(board, a, b) == ("Wreck", 10)
    board.fences.clear()
    board.objects.clear()
    board.heights[a] = 0
    assert b not in native.routes(board, a, 1, 10, False, set())
    board.roads.update((a, b))
    assert b in native.routes(board, a, 1, 10, False, set())
    board[b] = "Rock"
    assert b not in native.routes(board, a, 1, 10, False, set())


def check_maps() -> None:
    for seed in range(20):
        for preset in PRESETS:
            native.enabled = False
            reference, left, right = generate_field(seed, preset)
            native.enabled = True
            actual, a, b = generate_field(seed, preset)
            if (reference, vars(reference), left, right) != (actual, vars(actual), a, b):
                raise AssertionError((seed, preset, "map or deployment mismatch"))
    for seed in range(100):
        native.enabled = False
        expected = generate(seed)
        native.enabled = True
        if generate(seed) != expected:
            raise AssertionError((seed, "classic map mismatch"))
    print("200 maps and deployment pairs matched", flush=True)


if __name__ == "__main__":
    if len(argv) > 1:
        native.executable = Path(argv[1])
    check_snapshot()
    check_maps()
    for tactics in (False, True):
        for seed, preset in enumerate((*PRESETS, "Classic")):
            expected = play(seed, preset, False, tactics)
            actual = play(seed, preset, True, tactics)
            if actual != expected or native._worker is None:
                raise AssertionError((seed, preset, tactics, "battle parity failed"))
            print(seed, preset, tactics, len(actual[0]), flush=True)
