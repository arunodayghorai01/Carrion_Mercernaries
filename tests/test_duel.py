from copy import deepcopy

from carrion.ai.duelist import decide
from carrion.combat.duel import BOARD, ROCKS, TILES, UNITS, Duel, Fighter, cost
from main import pick, point


def test_field():
    assert len(BOARD) == 320 and len(ROCKS) == 24
    g = Duel()
    assert set(g.paths()) == BOARD - ROCKS - {g.fighters[1].pos}
    for p in BOARD:
        assert pick(point(p)) == p
    old = deepcopy(g)
    for target in [(4, 2), (12, 7), (19, 15)]:
        assert g.play("move", target) is None
    assert not g.play("strike")
    assert g == old


def test_victory_replay():
    def replay():
        g = Duel(
            [
                Fighter((7, 7), suit="Unarmoured", offhand="None"),
                Fighter((12, 7), suit="Unarmoured", offhand="None"),
            ]
        )
        events = [g.play("wait")]
        assert g.turn == 1
        events.append(g.play(*decide(g)))
        for _ in range(2):
            events.append(g.play("strike"))
        while g.turn:
            events.append(g.play(*decide(g)))
        events.append(g.play("strike"))
        assert g.over and g.fighters[0].hp == 2
        assert not g.play("wait")
        return events

    assert replay() == replay()


def test_defeat():
    g = Duel()
    for _ in range(16):
        if g.over:
            break
        assert g.play(*decide(g)) if g.turn else g.play("wait")
    assert g.over and not g.fighters[0].hp


def test_guard():
    g = Duel([Fighter((7, 7), weapon="Short sword", offhand="Iron"), Fighter((8, 7))])
    g.fighters[1].pos = (8, 7)
    g.play("guard")
    g.play("strike")
    assert g.fighters[0].armour == 44 and g.fighters[0].hp == 9
    g.play("strike")
    assert g.fighters[0].hp == 9 and g.fighters[0].shield == 10


def test_all_matchups_finish():
    for left in UNITS:
        for right in UNITS:
            g = Duel([Fighter((7, 7), left), Fighter((12, 7), right)])
            for _ in range(100):
                if g.over:
                    break
                assert g.play(*decide(g)), (left, right)
            assert min(f.hp for f in g.fighters) == 0, (left, right)


def test_terrain():
    assert cost((7, 7), [(7, 6), (7, 7)]) == 5
    for a, b, expected in [((12, 6), (12, 7), 6), ((7, 7), (7, 6), 3)]:
        game = Duel([Fighter(a), Fighter(b)])
        assert game.play("strike")[-1] == expected
    g = Duel()
    for q, path in g.paths().items():
        assert all(TILES[p] != "Rock" for p in path)
        assert not path or path[-1] == q


def test_range():
    for kind in UNITS:
        reach = Fighter((7, 7), kind).arm.reach
        game = Duel([Fighter((7, 7), kind), Fighter((8 + reach, 7))])
        assert not game.play("strike")
        game.fighters[1].pos = (7 + reach, 7)
        assert game.play("strike")


def test_all_terrain_pairs():
    from carrion.combat.duel import attack, entry

    types = ["Water", "Grass", "Woods", "Mud", "Ridge"]
    costs = [[4, 4, 6, 6, 6], [4, 2, 3, 3, 6], [4, 2, 3, 3, 6], [4, 2, 3, 3, 6], [4, 2, 3, 3, 3]]
    chances = [
        [75, 65, 50, 65, 65],
        [95, 85, 70, 85, 75],
        [95, 85, 70, 85, 75],
        [90, 80, 65, 80, 70],
        [95, 95, 80, 95, 85],
    ]
    powers = [[4, 4, 3, 4, 4], [6, 4, 3, 4, 4], [6, 4, 3, 4, 4], [6, 4, 3, 4, 4], [6, 6, 5, 6, 4]]
    for i, a in enumerate(types):
        for j, b in enumerate(types):
            assert entry(a, b) == costs[i][j]
            assert attack(a, b, 4) == (chances[i][j], powers[i][j])
    assert attack("Ridge", "Grass", 3) == (95, 5)
    assert attack("Ridge", "Woods", 5, True) == (80, 4)


def test_miss_preserves_guard():
    game = Duel([Fighter((7, 7)), Fighter((8, 7), weapon="Short sword", offhand="Iron")], seed=19)
    game.fighters[1].guard = True
    assert game.play("strike")[-1] is None
    assert (
        game.ap == 4
        and game.fighters[1].guard
        and game.fighters[1].armour == 45
        and game.fighters[1].shield == 14
    )


def test_climb_budget():
    game = Duel([Fighter((12, 7)), Fighter((7, 7))])
    game.ap = 5
    assert not game.play("move", (12, 6))
    game.ap = 8
    assert game.play("move", (12, 6))
    assert game.ap == 2


def test_skill_damage_and_cooldown():
    # Swordsman ignores guard but still spends the defender's armour.
    g = Duel([Fighter((7, 7)), Fighter((8, 7))])
    g.fighters[1].guard = True
    assert g.play("skill")[-1] == 4
    assert (g.fighters[1].armour, g.fighters[1].hp) == (41, 8)
    assert not g.play("skill")
    g.play("wait")
    g.play("wait")
    assert not g.play("skill")
    g.play("wait")
    g.play("wait")
    assert g.play("skill")


def test_class_skills():
    for kind, reach, damage, ap in [
        ("Peasant", 1, 2, 4),
        ("Axeman", 1, 8, 2),
        ("Archer", 6, 4, 2),
        ("Spearman", 3, 4, 4),
    ]:
        g = Duel([Fighter((7, 7), kind), Fighter((7 + reach, 7))])
        assert g.play("skill")[-1] == damage
        assert g.ap == ap
        g.play("wait")
        assert g.ap == (6 if kind == "Peasant" else 8)


def test_skill_miss_and_illegal_range():
    g = Duel([Fighter((7, 7), "Peasant"), Fighter((9, 7))], seed=19)
    assert not g.play("skill")
    assert g.ap == 8 and g.fighters[0].ready_round == 1
    g.fighters[1].pos = (8, 7)
    assert g.play("skill")[-1] is None
    assert g.ap == 4 and not g.fighters[1].staggered
    assert not g.play("skill")
