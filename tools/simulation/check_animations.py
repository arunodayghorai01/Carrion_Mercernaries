"""Replay six seeded skirmishes and sample attack, movement and reaction frames."""

import os
from collections import Counter
from pathlib import Path

os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
import pygame as pg

from carrion.combat.battlefield import PRESETS
from carrion.combat.duel import Fighter
from carrion.combat.skirmish import Battle
from carrion.ui.skirmish import View


def team(n: int) -> list[Fighter]:
    kinds = ("Swordsman", "Spearman", "Axeman", "Archer", "Peasant")
    return [Fighter((0, 0), kinds[i % 5]) for i in range(n)]


def main() -> None:
    pg.init()
    pg.display.set_mode((1280, 720))
    stats = Counter()
    samples = set()
    output = os.getenv("CARRION_FRAMES")
    for seed, preset in enumerate((*PRESETS, "Classic")):
        battle = Battle(seed, rosters=(team(6), team(8)), preset=preset, tactics=True)
        view = View(battle)
        view.spectator = True
        view.illuminate()
        while not battle.over:
            command = battle.decide()
            actor = battle.active
            key = (actor.weapon + " " if command.target is not None else "") + command.action
            n = len(battle.commands)
            view.issue(command)
            assert len(battle.commands) == n + 1 and n < 5000
            stats[key] += 1
            for _, kind, _ in battle.reactions:
                stats["reaction " + kind] += 1
            if battle.interception:
                stats["cover"] += 1
                key += " cover"
            elif command.target is not None:
                target = battle.units[command.target]
                old = view.before[command.target]
                if not target.hp:
                    key += " kill"
                elif target.hp == old.hp:
                    key += " zero HP"
            if key not in samples:
                samples.add(key)
                for j, phase in enumerate((0.1, 0.4, 0.6, 0.85)):
                    view.delay = view.duration * (1 - phase)
                    view.draw((0, 0))
                    if output and key == "Claymore strike":
                        x, y = view.point(actor.pos)
                        rect = pg.Rect(x - 110, y - 90, 220, 160).clamp(view.screen.get_rect())
                        pg.image.save(view.screen.subsurface(rect), Path(output) / f"fight{j}.png")
            view.delay = 0
        print(seed, len(battle.commands), flush=True)
    print(stats, len(samples), "sample types")
    pg.quit()


if __name__ == "__main__":
    main()
