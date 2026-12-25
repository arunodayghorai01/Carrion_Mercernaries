from pathlib import Path

import pygame as pg

from carrion.audio.combat import ROOT, WEAPON, CombatAudio
from carrion.combat.duel import Fighter
from carrion.combat.gear import WEAPONS, Impact


def test_bank_and_variations():
    assert WEAPON.keys() == WEAPONS.keys()
    cues = set(WEAPON.values()) | {
        "wood",
        "iron",
        "clash",
        "plate",
        "mail",
        "arrow",
        "break",
        "step",
        "flesh",
        "death",
        "pain",
    }
    for cue in cues:
        clips = [(ROOT / f"{cue}_{i}.wav").read_bytes() for i in range(4)]
        assert len(set(clips)) == 4
        assert all(c.startswith(b"RIFF") and len(c) > 4096 for c in clips)


def test_layers_and_mutes(monkeypatch):
    played = []

    class Sample:
        def __init__(self, path):
            self.name = Path(path).stem

        def set_volume(self, volume):
            assert 0 < volume < 1

        def play(self):
            played.append(self.name)

    monkeypatch.setattr(pg.mixer, "Sound", Sample)
    monkeypatch.setattr(pg.mixer, "get_init", lambda: (44100, -16, 2))
    bank = CombatAudio()
    a = Fighter((0, 0))
    b = Fighter((1, 0), suit="Plate")
    bank.attack(a, b, Impact(1, 3, 0), 0.5, 1)
    bank.advance(0.4, False)
    assert played == ["claymore_0"]
    bank.advance(0.6, False)
    assert played[1:] == ["plate_0", "clash_0", "pain_0"]
    bank.attack(a, b, Impact(b.hp, 3, 0), 0.5, 1)
    bank.advance(1, False)
    assert played[-4:] == ["claymore_1", "plate_1", "clash_1", "death_0"]
    bank.attack(a, b, None, 0.4, 1)
    bank.advance(1, True)
    bank.advance(1, False)
    assert len(played) == 8


def test_arrow_and_shield_break():
    audio = CombatAudio()
    a = Fighter((0, 0), "Archer")
    b = Fighter((2, 0), "Peasant")
    audio.attack(a, b, Impact(0, 0, b.shield), 0.6, 1)
    assert [cue for _, cue in audio.pending] == ["bow", "wood", "break"]
    audio.pending.clear()
    audio.attack(a, b, None, 0.6, 1, intercepted=True)
    assert [cue for _, cue in audio.pending] == ["bow", "arrow"]


def test_movement_only_plays_boot_steps():
    from carrion.combat.battlefield import Board
    from carrion.combat.skirmish import Battle, Command
    from carrion.ui.skirmish import View

    pg.font.init()
    b = Battle(7, rosters=([Fighter((0, 0))], [Fighter((0, 0))]))
    b.tiles = Board("Greenfields")
    b.actor = 0
    b.units[0].pos, b.units[1].pos = (7, 7), (13, 7)
    assert b.active.suit == "Chainmail"
    view = View(b)
    view.issue(Command(0, "move", cell=(9, 7)))
    assert [cue for _, cue in view.audio.pending] == ["step", "step"]


def test_accelerated_steps_do_not_stack(monkeypatch):
    monkeypatch.setattr(pg.mixer, "get_init", lambda: (44100, -16, 2))
    audio = CombatAudio()
    audio.cache.update({("step", n): None for n in range(4)})
    audio.pending = [(0, "step"), (0.19, "step"), (0.38, "step"), (0.57, "step")]
    audio.advance(0.25, False, 0.06)
    audio.advance(0.4, False, 0.04)
    assert audio.take["step"] == 1
    audio.advance(0.6, False, 0.25)
    assert audio.take["step"] == 2


def test_output_loss_and_reconnect(monkeypatch):
    audio = CombatAudio()
    played = []

    class Device:
        def play(self):
            raise pg.error("Audio device disconnected")

    class Restored:
        def play(self):
            played.append("restored")

    monkeypatch.setattr(pg.mixer, "get_init", lambda: (44100, -16, 2))
    audio.cache["clash", 0] = Device()
    audio.pending = [(0, "clash"), (1, "clash"), (2, "clash")]
    audio.advance(0, False)
    assert not audio.cache
    monkeypatch.setattr(pg.mixer, "get_init", lambda: None)
    audio.advance(1, False)
    assert audio.pending == [(2, "clash")]
    monkeypatch.setattr(pg.mixer, "get_init", lambda: (44100, -16, 2))
    audio.cache["clash", 1] = Restored()
    audio.advance(2, False)
    assert played == ["restored"]
