"""Time 6v8 movement previews and spectator playback on a 1080p output surface."""

import argparse
from statistics import median, quantiles
from time import perf_counter_ns
from unittest.mock import patch

import pygame as pg

from carrion.combat.duel import Fighter
from carrion.combat.skirmish import Battle
from carrion.ui.skirmish import View


def report(label: str, samples: list[float]) -> None:
    print(
        label,
        len(samples),
        "median / p95 / worst ms",
        round(median(samples), 2),
        round(quantiles(samples, n=100, method="inclusive")[94], 2),
        round(max(samples), 2),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tactics", action="store_true")
    parser.add_argument("--frames", type=int, default=180, help="Measured frames per phase")
    parser.add_argument("--hidden", action="store_true", help="Exclude visible presentation")
    args = parser.parse_args()
    if args.frames < 2:
        parser.error("At least two measured frames are required")
    pg.init()
    window = pg.display.set_mode((1920, 1080), pg.HIDDEN if args.hidden else 0)
    print(
        pg.display.get_driver(),
        pg.display.get_desktop_sizes(),
        window.get_size(),
        pg.version.ver,
        "hidden" if args.hidden else "visible",
        "tactics" if args.tactics else "standard",
    )

    def team(n: int) -> list[Fighter]:
        return [
            Fighter((0, 0), ("Swordsman", "Archer", "Spearman", "Axeman")[k % 4]) for k in range(n)
        ]

    for speed in (0, 1, 4):
        b = Battle(
            3,
            rosters=(team(6), team(8)),
            preset="Crow's End Village",
            **({"tactics": True} if args.tactics else {}),
        )
        while b.round < 2 or b.side[b.actor] or len(b.paths()) < 2 or b.active.routed:
            if b.over or not b.play(b.decide()):
                raise RuntimeError("Could not set up benchmark")
        with patch.dict("os.environ", CARRION_TEST_AUTOBATTLE="1"):
            v = View(b)
        v.muted = True
        points = [v.point(p) for p, path in v.paths.items() if path]
        v.mode = "move_mode"
        frames = []
        updates = []
        draws = []
        scales = []
        flips = []
        if speed:
            if not v.spectator:
                v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_v), (0, 0))
            v.speed = speed
            if not v.spectator:
                raise RuntimeError("Spectator controls did not activate")
        before = len(b.commands)
        for n in range(args.frames + 20):
            if b.over:
                raise RuntimeError("Battle ended before sampling completed")
            if any(e.type == pg.QUIT for e in pg.event.get()):
                return
            start = perf_counter_ns()
            if speed:
                v.update(1 / 60)
            middle = perf_counter_ns()
            v.draw(points[n % len(points)] if not speed else (0, 0))
            drawn = perf_counter_ns()
            pg.transform.smoothscale(v.screen, window.get_size(), window)
            scaled = perf_counter_ns()
            pg.display.flip()
            finished = perf_counter_ns()
            if n >= 20:
                frames.append((finished - start) / 1e6)
                draws.append((drawn - middle) / 1e6)
                scales.append((scaled - drawn) / 1e6)
                flips.append((finished - scaled) / 1e6)
                updates.append((middle - start) / 1e6)
        commands = len(b.commands) - before
        if speed and not commands:
            raise RuntimeError("No AI commands executed during playback")
        print("commands including warmup", commands)
        report(f"{speed}x" if speed else "preview", frames)
        if speed:
            report("update", updates)
        report("draw", draws)
        report("scale", scales)
        report("flip", flips)
    pg.quit()


if __name__ == "__main__":
    main()
