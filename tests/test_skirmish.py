from copy import deepcopy

import pygame as pg

from carrion.combat.duel import BOARD, Fighter, forecast, routes
from carrion.combat.skirmish import Battle, Command, generate
from carrion.ui.morale import flag_width
from carrion.ui.skirmish import View, pick, point


def scripted_battle(seed: int, **kwargs) -> Battle:
    """Pin actors for scenarios that exercise a specific sequence of commands."""
    battle = Battle(seed, **kwargs)
    battle.order = list(range(len(battle.units)))
    battle.actor = 0
    return battle


def test_terrain_and_deployment():
    for seed in range(100):
        tiles, l, r = generate(seed)
        assert len(tiles) == 320 and len(set(l + r)) == 14
        connected = routes(Fighter(l[0]), tiles, set())
        assert set(l + r) <= connected.keys()
        assert len(connected) == sum(t != "Rock" for t in tiles.values())
        assert (tiles, l, r) == generate(seed)
    assert all(pick(point(p)) == p for p in BOARD)


def test_skip_and_reject():
    b = scripted_battle(1)
    b.units[0].hp = 0
    b.actor = 3
    b.advance()
    assert b.actor == 1 and not b.over
    before = deepcopy(b.units)
    assert not b.play(Command(1, "strike", 0))
    assert not b.play(Command(1, "strike", 3))
    assert not b.play(Command(2, "wait"))
    assert not b.play(Command(1, "move", cell=b.units[2].pos))
    assert before == b.units and not b.commands
    b.units[2].hp = 0
    assert b.over


def test_damage_death_and_log_replay():
    b = Battle(13)
    while not b.over:
        assert b.play(b.decide())
    other = Battle(13)
    for c in b.commands:
        assert other.play(c)
    assert other.units == b.units and other.log == b.log
    assert sum(b.kills) == sum(not f.hp for f in b.units)
    assert sum(b.damage) == sum(f.stats.hp - f.hp for f in b.units)


def test_ai_series():
    for seed in range(100):
        b = Battle(seed, "Swordsman")
        while not b.over:
            assert b.play(b.decide()), seed
            alive = [f.pos for f in b.units if f.on_field]
            assert len(set(alive)) == len(alive)
        assert b.round <= 100, seed


def test_morale_and_retreat():
    b = Battle(8)
    b.tiles = dict.fromkeys(BOARD, "Grass")
    b.active.pos = (9, 8)
    a = b.active
    a.hp = 1
    a.health_check(b.log)
    a.health_check(b.log)
    assert a.morale == 50
    a.spirit(-100, "test", b.log)
    assert a.resolve == "Routed" and flag_width(a.morale) > flag_width(75) > flag_width(100)
    assert b.play(b.decide()) and b.actor == b.order[1]
    a.spirit(120, "test", b.log)
    assert a.resolve == "Confident" and a.morale == 100


def test_target_cancel_and_stats():
    pg.font.init()
    b = scripted_battle(7)
    b.tiles = dict.fromkeys(BOARD, "Grass")
    for i, p in enumerate([(5, 5), (7, 5), (1, 1), (8, 5)]):
        b.units[i].pos = p
    b.units[3].armour = 0
    v = View(b)
    v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_3), (0, 0))
    energy = b.active.stamina
    assert v.mode == "skill"
    v.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=3), (0, 0))
    assert b.active.stamina == energy
    assert v.mode == "" and b.ap[0] == 8 and b.active.ready_round == 1
    shots = [forecast(b.active, b.units[j], skill=True, tiles=b.tiles) for j in (1, 3)]
    assert shots[0].normal != shots[1].normal
    v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_3), (0, 0))
    v.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), point((8, 5)))
    assert b.commands == [Command(0, "skill", 3)] and b.ap == [4, 8, 8, 8]
    assert b.units[1].hp == b.units[1].stats.hp


def test_speed_and_pause():
    games = []
    for speed in (1, 2, 4):
        v = View(Battle(17))
        v.auto = {0, 2}
        v.speed = speed
        v.paused = True
        v.update(1)
        assert not v.b.commands
        v.paused = False
        while not v.b.over:
            if v.offer_end:
                v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE), (0, 0))
            v.update(0.1)
        games.append(v.b.log)
    assert games[0] == games[1] == games[2]


def test_wall_deterrence_and_morale_effects():
    b = scripted_battle(10)
    b.tiles = dict.fromkeys(BOARD, "Grass")
    a, enemy, partner, other = b.units
    a.pos, enemy.pos, partner.pos, other.pos = (4, 4), (6, 4), (1, 1), (14, 9)
    enemy.wall = True
    assert (5, 4) in b.paths() and (5, 4) not in b.paths(True)
    normal = forecast(a, enemy, tiles=b.tiles).hit
    a.morale = 25
    assert forecast(a, enemy, tiles=b.tiles).hit == normal - 10
    b.actor = 3
    b.advance()
    assert b.ap[0] == 7
    assert b.play(Command(0, "move", cell=(5, 4)))
    assert any("Spearwall" in line for line in b.log)


def test_bleeding_casualty_is_skipped():
    b = scripted_battle(30)
    b.units[1].hp = b.units[1].bleeding = 1
    b.bleeder[1] = 0
    assert b.play(Command(0, "wait"))
    assert b.actor == 2 and b.kills[0] == 1 and b.damage[0] == 1 and not b.over
    assert b.units[3].morale < 75
    assert b.units[2].morale > 75


def test_archer_retreats_before_shooting():
    b = Battle(4)
    b.tiles = dict.fromkeys(BOARD, "Grass")
    b.actor = 2
    for f, p in zip(b.units, [(1, 1), (6, 6), (5, 6), (17, 12)], strict=True):
        f.pos = p
    assert b.decide().action == "strike"  # Avoid an available opportunity strike.
    b.units[1].reacted = True
    c = b.decide()
    assert c.action == "move" and b.play(c)
    assert b.decide().action in ("strike", "skill")


def test_squad_editor_independent_loadouts():
    from carrion.ui.squads import Setup

    leader = Fighter((1, 1))
    s = Setup(leader)
    click = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
    assert list(map(len, s.teams)) == [2, 2]
    for side in range(2):
        s.handle(click, s.counter(side, 1).center)
        f = s.teams[side][-1]
        s.handle(click, s.field(side, 1).center)
        edited = s.teams[side][-1]
        assert edited.weapon != f.weapon and f.callsign == edited.callsign
        s.handle(click, s.row(side, 0).center)
        s.handle(click, s.counter(side, -1).center)
        assert s.teams[side][-1] == edited
        s.resize(side, 1)
        assert len({unit.callsign for unit in s.teams[side]}) == 3
    assert leader.weapon == "Claymore"
    b = Battle(3, rosters=s.teams)
    assert b.units[2].weapon == s.teams[0][1].weapon
    b.units[2].hp = 0
    assert s.teams[0][1].hp > 0


def test_custom_sides(monkeypatch):
    monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    from carrion.ui.squads import Setup

    s = Setup(Fighter((1, 1)))
    for l, r in ((1, 1), (1, 8), (8, 1), (3, 5), (6, 8), (8, 8)):
        for side, n in enumerate((l, r)):
            while len(s.teams[side]) != n:
                s.resize(side, 1 if len(s.teams[side]) < n else -1)
        b = Battle(44, rosters=s.teams)
        assert len(b.living(0)) == l and len(b.living(1)) == r
        assert len({f.pos for f in b.units}) == l + r
        assert len(b.ap) == len(b.kills) == len(b.damage) == l + r
        v = View(b)
        v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_v), (0, 0))
        assert v.auto == set(b.living(0))
        if l + r > 4:
            v.handle(pg.event.Event(pg.MOUSEWHEEL, y=-30), (50, 40))
            assert v.target(v.portraits()[-1][1].center) == b.order[-1]
        assert sorted(b.order) == list(range(l + r))
        for i in b.order:
            assert b.actor == i
            assert b.play(Command(i, "wait"))
        assert b.round == 2
        while not b.over:
            c = b.decide()
            if c.target is not None:
                assert b.side[c.actor] != b.side[c.target]
            assert b.play(c)
        assert sum(b.kills) == sum(not f.hp for f in b.units)


def test_size_limits():
    import pytest

    from carrion.ui.squads import Setup

    s = Setup(Fighter((0, 0)))
    for _ in range(12):
        s.resize(1, 1)
        s.resize(0, -1)
    assert list(map(len, s.teams)) == [1, 8]
    with pytest.raises(ValueError):
        Battle(1, rosters=([], s.teams[1]))
    with pytest.raises(ValueError):
        Battle(1, rosters=(s.teams[0], s.teams[1] * 2))


def test_turn_queue_pinned_selection_and_round_wrap():
    from carrion.ui.skirmish import ARROWS, CURRENT

    teams = ([Fighter((0, 0)) for _ in range(5)], [Fighter((0, 0)) for _ in range(4)])
    b = scripted_battle(7, rosters=teams)
    b.actor = 7
    b.units[1].hp = 0
    v = View(b)
    assert v.order() == [7, 8, 0, 2, 3, 4, 5, 6]
    click = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
    v.handle(click, ARROWS[1].center)
    assert v.portrait_offset == 1 and v.target(CURRENT.center) == 7
    assert v.portraits()[-1][0] == 6
    v.handle(click, v.portraits()[-1][1].center)
    assert v.inspect == 6 and b.actor == 7
    v.mode = "skill"
    v.handle(click, CURRENT.center)
    assert v.inspect == 7 and not v.mode and v.portrait_offset == 0
    assert b.ap == [8] * 9 and not b.commands
    v.issue(Command(7, "wait"))
    assert v.order()[:2] == [8, 0] and v.target(CURRENT.center) == 8


def test_portrait_centres_zoom_without_spending_ap():
    from carrion.ui.skirmish import CURRENT

    b = scripted_battle(42)
    v = View(b)
    v.handle(pg.event.Event(pg.MOUSEWHEEL, y=5), v.point(b.units[1].pos))
    v.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), CURRENT.center)
    assert v.inspect == b.actor and v.target(v.point(b.active.pos)) == b.actor
    assert not b.commands and b.ap[0] == 8


def test_routed_exit_on_all_four_edges():
    for start, edge in [((1, 7), (0, 7)), ((18, 7), (19, 7)), ((9, 1), (9, 0)), ((9, 14), (9, 15))]:
        b = scripted_battle(1)
        b.tiles = dict.fromkeys(BOARD, "Grass")
        a = b.active
        a.pos = start
        a.morale = 9
        hp = a.hp
        v = View(b)
        assert not b.play(Command(0, "guard"))
        v.issue(b.decide())
        assert a.lost and a.hp == hp and a.resolve == "Lost"
        assert a.pos[0] == edge[0] if start[0] in (1, 18) else a.pos[1] == edge[1]
        assert b.actor == 1 and b.living(0) == [2] and not b.over
        assert not b.allowed(0, False) and 0 not in v.order()
        assert not any(b.damage) and not any(b.kills)
        assert v.target(v.point(a.pos)) is None
        assert any("lost" in line for line in b.log)
        a.spirit(100, "rally", b.log)
        assert a.lost and a.morale == 9
        for _ in range(3):
            assert b.play(Command(b.actor, "wait"))
        assert b.actor == 1


def test_edge_requires_route_and_can_end_battle():
    b = Battle(2, rosters=([Fighter((0, 0))], [Fighter((0, 0))]))
    b.tiles = dict.fromkeys(BOARD, "Grass")
    a = b.active
    a.pos = (0, 6)
    a.morale = 10
    b.check_lines()
    assert a.on_field and not b.over
    a.spirit(-1, "test", b.log)
    b.check_lines()
    assert b.over and a.lost and b.living(1) == [1] and sum(b.kills) == 0


def test_trapped_routed_fighter_and_empty_exit():
    from carrion.combat.duel import adjacent

    b = scripted_battle(3)
    a = b.active
    a.pos = (6, 6)
    a.morale = 1
    b.tiles = dict.fromkeys(BOARD, "Grass")
    for p in adjacent(a.pos, b.tiles):
        b.tiles[p] = "Rock"
    assert b.decide() == Command(0, "wait")
    assert b.play(b.decide()) and a.on_field and a.routed
    a.pos = (0, 7)
    b.active.pos = (1, 7)
    b.check_lines()
    assert a.lost and a.pos in b.paths()
    assert b.play(Command(1, "move", cell=a.pos))


def retreat_scenario():
    b = scripted_battle(42)
    b.tiles = dict.fromkeys(BOARD, "Grass")
    for i, f in enumerate(b.units):
        f.pos = [(3, 4), (7, 4), (3, 12), (8, 12)][i]
        if b.side[i]:
            f.morale = 5
    return b


def test_end_offer_checks_every_pair_and_replays():
    b = retreat_scenario()
    end = Command(0, "end_battle")
    assert b.can_end_battle
    b.units[3].pos = (6, 12)
    assert not b.can_end_battle and not b.play(end)
    b.units[3].pos = (8, 12)
    b.units[1].morale = 10
    assert not b.can_end_battle and not b.play(end)
    b.units[1].morale = 5
    assert b.play(end) and b.over and not b.living(1)
    assert sum(b.kills) == sum(b.damage) == 0
    assert all(b.units[j].allowed_to_flee for j in (1, 3))
    replay = retreat_scenario()
    for c in b.commands:
        assert replay.play(c)
    assert replay.units == b.units and replay.log == b.log


def test_pursuit_modal_pauses_and_rearms():
    from carrion.ui.skirmish import END_BUTTON, PURSUE_BUTTON

    b = retreat_scenario()
    v = View(b)
    v.auto = {0, 2}
    v.update(1)
    assert v.offer_end and not b.commands
    click = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
    v.handle(click, PURSUE_BUTTON.center)
    assert not v.offer_end and not b.over
    v.issue(Command(0, "move", cell=(4, 4)))
    v.update(1)
    assert not b.can_end_battle
    v.issue(Command(0, "move", cell=(3, 4)))
    v.update(1)
    assert v.offer_end
    v.handle(click, END_BUTTON.center)
    assert b.over and not v.offer_end
