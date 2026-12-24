import json
from dataclasses import asdict

from carrion.combat import warden
from carrion.combat.duel import Fighter, forecast
from carrion.ui.armoury import cycle, slot


def test_reload(tmp_path, monkeypatch):
    file = tmp_path / "warden.json"
    monkeypatch.setattr(warden, "FILE", file)
    monkeypatch.setattr(warden, "current", warden.Design())
    first = Fighter((7, 7), warden.WARDEN)
    obj = asdict(warden.Design(weapon="Mace", hp=24, rage_bonus=3, antlers=False))
    file.write_text(json.dumps(obj))
    assert "reloaded" in warden.reload_design()
    second = Fighter((7, 7), warden.WARDEN)
    assert first.weapon == "Axe" and second.skill.name == "Crush"
    assert second.hp == 24 and not second.design.antlers
    second.hp = 12
    assert forecast(second, Fighter((8, 7))).raw == 7
    for key, value in [("crest", ["..."]), ("weapon", "Bow"), ("glow", "blue"), ("hp", -1)]:
        file.write_text(json.dumps({**obj, key: value}))
        assert "Kept" in warden.reload_design()
        assert warden.current == second.design


def test_warden_enemy_only():
    team = [Fighter((7, 7)), Fighter((12, 7))]
    seen = set()
    for _ in range(10):
        for i in (0, 1):
            cycle(team, slot(i, 0).center, 1)
        assert team[0].kind != warden.WARDEN
        seen.add(team[1].kind)
    assert warden.WARDEN in seen

def test_legacy_sword_preset(tmp_path):
    file = tmp_path / "warden.json"
    file.write_text(json.dumps(asdict(warden.Design(weapon="Sword", shield="Iron"))))
    design = warden.read_design(file)
    assert (design.weapon, design.shield) == ("Claymore", "None")
