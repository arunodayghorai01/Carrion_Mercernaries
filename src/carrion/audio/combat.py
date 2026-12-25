"""Presentation-only combat cues scheduled in animation seconds."""

from collections import defaultdict
from pathlib import Path

import pygame as pg

from carrion.combat.duel import Fighter
from carrion.combat.gear import Impact

ROOT = Path(__file__).resolve().parents[3] / "assets/audio/combat"
WEAPON = {
    "Short sword": "short_sword",
    "Claymore": "claymore",
    "Axe": "axe",
    "Mace": "mace",
    "Spear": "spear",
    "Bow": "bow",
}


class CombatAudio:
    def __init__(self) -> None:
        self.step_wait = 0.0
        self.pending: list[tuple[float, str]] = []
        self.take: dict[str, int] = defaultdict(int)
        self.cache: dict[tuple[str, int], pg.mixer.Sound | None] = {}

    def attack(
        self,
        attacker: Fighter,
        defender: Fighter,
        impact: Impact | None,
        at: float,
        duration: float,
        *,
        bash: bool = False,
        intercepted: bool = False,
    ) -> None:
        bow = attacker.weapon == "Bow"
        start = at - (0.28 * duration if bow else min(0.15, 0.22 * duration))
        self.pending.append(
            (
                max(0, start),
                "wood"
                if bash and attacker.offhand == "Wood"
                else "iron"
                if bash
                else WEAPON[attacker.weapon],
            )
        )
        if impact is None:
            if intercepted:
                self.pending.append((at, "arrow"))
            return
        if impact.shield:
            self.pending.append((at, "wood" if defender.offhand == "Wood" else "iron"))
            if impact.shield >= defender.shield:
                self.pending.append(
                    (at + 0.035, "break" if defender.offhand == "Wood" else "clash")
                )
        if impact.wear and defender.steel:
            self.pending.append((at, "mail" if defender.suit == "Chainmail" else "plate"))
            if attacker.weapon in ("Short sword", "Claymore"):
                self.pending.append((at, "clash"))
        elif impact.hp:
            self.pending.append((at, "flesh"))
        if impact.hp:
            self.pending.append((at + 0.045, "death" if impact.hp >= defender.hp else "pain"))

    def advance(self, elapsed: float, muted: bool, dt: float = 0.0) -> None:
        # Use real playback time so fast movement never stacks boot impacts.
        self.step_wait = max(0.0, self.step_wait - dt)
        due = [cue for at, cue in self.pending if at <= elapsed]
        self.pending = [(at, cue) for at, cue in self.pending if at > elapsed]
        if not pg.mixer.get_init():
            self.cache.clear()
            return
        if muted:
            return
        for cue in due:
            if cue == "step":
                if self.step_wait > 0:
                    continue
                self.step_wait = 0.24
            index = self.take[cue] % 4
            self.take[cue] += 1
            key = cue, index
            if key not in self.cache:
                try:
                    clip = pg.mixer.Sound(str(ROOT / f"{cue}_{index}.wav"))
                    clip.set_volume(
                        {"step": 0.16, "pain": 0.19, "death": 0.21, "mail": 0.19}.get(cue, 0.31)
                    )
                    self.cache[key] = clip
                except (OSError, pg.error):
                    self.cache[key] = None
            if sound := self.cache[key]:
                try:
                    sound.play()
                except pg.error:
                    # The device can disappear after get_init. Drop stale mixer objects.
                    self.cache.clear()
                    return
