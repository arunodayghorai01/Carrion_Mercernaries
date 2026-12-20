"""Time 6v8 movement previews and spectator playback on a 1080p output surface."""

import argparse
from statistics import median, quantiles
from time import perf_counter_ns

import pygame as pg

from carrion.combat.duel import Fighter
from carrion.combat.skirmish import Battle
from carrion.ui.skirmish import View


def report(label: str, samples: list[float]) -> None:
    print(
        label,
        len(samples),
        "median / p95 ms",
        round(median(samples), 2),
        round(quantiles(samples, n=100, method="inclusive")[94], 2),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tactics", action="store_true")
    args = parser.parse_args()
    pg.init()
    window = pg.display.set_mode((1920, 1080))
    print(
        pg.display.get_driver(), pg.display.get_desktop_sizes(), window.get_size(), pg.version.ver
    )

    def team(n: int) -> list[Fighter]:
        return [
            Fighter((0, 0), ("Swordsman", "Archer", "Spearman", "Axeman")[k % 4]) for k in range(n)
        ]

    b = Battle(
        3,
        rosters=(team(6), team(8)),
        preset="Crow's End Village",
        **({"tactics": True} if args.tactics else {}),
    )
    while b.round < 2 or b.side[b.actor] or len(b.paths()) < 2 or b.active.routed:
        if b.over or not b.play(b.decide()):
            raise RuntimeError("Could not set up benchmark")
    v = View(b)
    v.muted = True
    points = [v.point(p) for p, path in v.paths.items() if path]
    v.mode = "move_mode"
    for speed in (0, 1, 4):
        frames = []
        updates = []
        if speed:
            if not v.spectator:
                v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_v), (0, 0))
            v.speed = speed
        for n in range(200):
            if any(e.type == pg.QUIT for e in pg.event.get()):
                return
            start = perf_counter_ns()
            if speed:
                v.update(1 / 60)
            middle = perf_counter_ns()
            v.draw(points[n % len(points)] if not speed else (0, 0))
            pg.transform.smoothscale(v.screen, window.get_size(), window)
            pg.display.flip()
            if n >= 20:
                frames.append((perf_counter_ns() - start) / 1e6)
                updates.append((middle - start) / 1e6)
        report(f"{speed}x" if speed else "preview", frames)
        if speed:
            report("update", updates)
    pg.quit()


if __name__ == "__main__":
    main()
