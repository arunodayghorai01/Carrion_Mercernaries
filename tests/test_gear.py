from carrion.ai.duelist import decide
from carrion.combat.duel import Duel, Fighter, forecast
from carrion.combat.gear import ARMOUR, SHIELDS, WEAPONS, mitigate


def test_protection_and_wear():
    plate = ARMOUR["Plate"]
    sword = WEAPONS["Claymore"]
    fresh = mitigate(8, sword, plate, 100, 0)
    worn = mitigate(8, sword, plate, 30, 0)
    broken = mitigate(8, sword, plate, 0, 0)
    assert fresh.hp < worn.hp < broken.hp == 8
    mace = mitigate(8, WEAPONS["Mace"], plate, 100, 0)
    assert mace.hp > fresh.hp and mace.wear == 2 * fresh.wear
    assert mitigate(8, sword, plate, 1, 0).wear == 1


def test_broken_shield_and_overflow():
    a, b = Fighter((7, 7)), Fighter((8, 7), "Peasant")
    b.shield = 1
    g = Duel([a, b], seed=2)
    before = forecast(a, b)
    assert before.blocked.hp == 3
    g.play("strike")
    assert g.impact == before.blocked and b.shield == 0 and b.hp == 6
    assert forecast(a, b).block == 0 and "Shield broken" in g.log[-1]
    g.play("wait")
    assert not g.play("skill") and g.ap == 8


def test_equipped_weapon_controls_range_and_skill():
    f = Fighter((7, 7), weapon="Bow", offhand="Iron")
    assert f.shield == 0 and f.skill.name == "Long Shot"
    assert Duel([f, Fighter((12, 7))]).play("skill")


def test_every_loadout():
    for weapon in WEAPONS:
        for armour in ARMOUR:
            for shield in SHIELDS:
                a = Fighter((7, 7), "Peasant", weapon, armour, shield)
                b = Fighter((12, 7), "Axeman", "Mace", armour, "Iron")
                g = Duel([a, b], seed=52)
                for _ in range(150):
                    if g.over:
                        break
                    assert g.play(*decide(g))
                    assert min(a.shield, a.armour, b.shield, b.armour) >= 0
                assert g.over and min(a.hp, b.hp) == 0


def test_claymore_takes_both_hands():
    for shield in SHIELDS:
        fighter = Fighter((7, 7), "Swordsman", offhand=shield)
        assert fighter.weapon == "Claymore" and fighter.two_handed
        assert fighter.offhand == "None" and fighter.shield == 0
        assert fighter.skill.name == "Feint"
