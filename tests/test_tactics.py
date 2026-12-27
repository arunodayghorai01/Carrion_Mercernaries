from copy import deepcopy

import pygame as pg

from carrion.ai.orders import Orders
from carrion.combat.battlefield import Board, edge
from carrion.combat.duel import Fighter, forecast
from carrion.combat.skirmish import Battle, Command
from carrion.combat.tactics import angle, links, move_step, ring, risks
from carrion.ui.battlefields import Selection
from carrion.ui.skirmish import View


def field(kind: str = "Swordsman", *, shields: bool = False, tactics: bool = True) -> Battle:
    def team() -> list[Fighter]:
        return [Fighter((0, 0), kind), Fighter((0, 0), kind)]

    foes = team()
    if shields:
        foes = [Fighter((0, 0), kind, weapon="Short sword", offhand="Iron") for _ in range(2)]
    b = Battle(12, rosters=(team(), foes), tactics=tactics)
    b.tiles = Board("Greenfields")
    b.actor = 0
    b.order = [0, 3, 1, 2]
    for f, p in zip(b.units, [(8, 8), (9, 8), (7, 7), (8, 7)], strict=True):
        f.pos = p
    return b


def test_arcs_all_rotations_and_actual_rolls():
    for facing in range(6):
        for n, (arc, block, aim) in enumerate(
            zip(
                ["Front", "Front", "Side", "Rear", "Side", "Front"],
                [30, 30, 15, 0, 15, 30],
                [85, 85, 90, 95, 90, 85],
                strict=True,
            )
        ):
            b = field(shields=True)
            a, d = b.units[:2]
            d.facing = facing
            a.pos = ring(d.pos)[(facing + n) % 6]
            b.units[2].pos, b.units[3].pos = (2, 3), (17, 6)
            assert angle(a.pos, d) == arc
            shot = forecast(a, d, tiles=b.tiles)
            assert (shot.block, shot.hit) == (block, aim)
            b.rng.seed(n)
            rng = deepcopy(b.rng)
            hit = rng.randint(1, 100) <= shot.hit
            blocked = hit and block > 0 and rng.randint(1, 100) <= block
            expected = shot.blocked if blocked else shot.normal
            before = d.hp, d.shield
            assert b.play(Command(0, "strike", 1))
            assert d.facing == facing
            assert (before[0] - d.hp, before[1] - d.shield) == (
                (expected.hp, expected.shield) if hit else (0, 0)
            )
            d.shield = 0
            assert not forecast(a, d, tiles=b.tiles).block


def test_ranged_cover_and_rear_arc():
    b = field(shields=True)
    a = Fighter((5, 8), "Archer")
    d = b.units[1]
    b.tiles.fences.add(edge((8, 8), d.pos))
    assert forecast(a, d, tiles=b.tiles).block == 30
    d.facing = 0
    shot = forecast(a, d, tiles=b.tiles)
    assert (shot.hit, shot.block, shot.cover.penalty) == (30, 0, 10)


def test_pivot_formation_break_and_reform():
    b = field("Spearman")
    assert links(b)[0, 2] == "Shield Wall"
    assert not b.play(Command(0, "pivot", cell=(9, 8)))
    assert b.play(Command(0, "pivot", cell=(7, 8)))
    assert b.ap[0] == 7 and (0, 2) not in links(b)
    assert b.play(Command(0, "pivot", cell=(9, 8)))
    assert links(b)[0, 2] == "Shield Wall"
    b.units[2].shield = 0
    assert (0, 2) not in links(b)
    b.units[2].wall = True
    assert b.play(Command(0, "wall"))
    assert links(b)[0, 2] == "Spear Line"
    b.units[2].morale = 0
    assert (0, 2) not in links(b)
    b.units[2].morale = 75
    assert links(b)[0, 2] == "Spear Line"
    b.units[2].hp = 0
    assert (0, 2) not in links(b)


def test_departure_order_cost_and_one_per_cycle():
    b = field()
    b.units[3].pos = (8, 9)
    dest = (7, 7)
    b.units[2].pos = (4, 4)
    path = b.paths()[dest]
    assert risks(b, path) == [(1, 3), (1, 1)]
    assert b.play(Command(0, "move", cell=dest))
    assert [k for k, _, _ in b.reactions] == [3, 1]
    assert b.ap[0] == 8 and b.active.pos == (8, 8) and b.pinned
    for k in (1, 3):
        f = b.units[k]
        assert f.reacted and f.stamina == f.max_stamina - f.effort("strike")
    assert not b.play(Command(0, "move", cell=dest))
    assert not risks(b, [dest])
    assert b.play(Command(0, "wait"))
    assert not b.units[3].reacted and b.units[1].reacted


def test_death_cancels_later_reactions():
    b = field()
    b.units[3].pos = (8, 9)
    b.rng.seed(1)
    b.active.hp = 1
    b.active.shield = b.active.armour = 0
    assert b.play(Command(0, "move", cell=(7, 8)))
    assert not b.units[0].hp and b.units[0].pos == (8, 8)
    assert b.kills[3] == 1 and b.damage[3] == 1
    assert not b.units[1].reacted and len(b.reactions) == 1


def test_overlapping_walls_stop_on_push():
    for seed, count in [(1, 2), (2, 1)]:
        b = field("Spearman")
        b.rng.seed(seed)
        b.units[1].pos = (10, 8)
        b.units[3].pos = (9, 7)
        b.units[1].wall = b.units[3].wall = True
        assert b.play(Command(0, "move", cell=(9, 8)))
        assert [k for k, _, _ in b.reactions] == [3, 1][:count]
        assert b.ap[0] == 6 and b.units[0].stamina == 86
        assert b.units[1].stamina == 90 - (5 if count == 2 else 0)
        assert b.units[0].pos == (8, 8)


def test_controls_and_fog():
    pg.init()
    selection = Selection(4)
    selection.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_F2), (0, 0))
    assert not hasattr(selection, "tactics")
    assert selection.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN), (0, 0)) == "deploy"
    b = field()
    b.units[3].pos = (19, 15)
    v = View(b)
    key = pg.event.Event(pg.KEYDOWN, key=pg.K_q)
    v.handle(key, (0, 0))
    v.draw(v.point((7, 8)))
    assert b.ap[0] == 8 and b.active.facing == 0
    v.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), v.point((7, 8)))
    assert b.active.facing == 3 and b.ap[0] == 7
    v.delay = 0
    v.mode = "move_mode"
    pos = v.point((7, 8))
    v.draw(pos)
    before = pg.image.tobytes(v.screen, "RGB")
    b.units[3].pos = (18, 15)
    v.draw(pos)
    assert before == pg.image.tobytes(v.screen, "RGB")
    assert v.shade is not None
    v.refresh()
    assert v.shade is None


def check_village_targets(b, size):
    from unittest.mock import Mock

    view = View(deepcopy(b))
    view.muted = True
    view.label = Mock(wraps=view.label)
    battle = view.b
    history = list(battle.commands)
    rng = battle.rng.getstate()
    actor = battle.actor
    resources = battle.ap[actor], battle.active.stamina

    def scaled(point):
        physical = round(point[0] * size[0] / 1280), round(point[1] * size[1] / 720)
        pos = physical[0] * 1280 // size[0], physical[1] * 720 // size[1]
        return physical, pos

    def mouse(point, button=1):
        physical, pos = scaled(point)
        for event in (pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP):
            view.input_event(pg.event.Event(event, button=button, pos=physical), pos)

    assert (5, 12) in battle.tiles.objects
    for target, expected in ((1, "45% hit"), (5, "Line blocked")):
        mouse((590, 650))
        assert view.mode == "strike"
        x, y = view.point(battle.units[target].pos)
        _, pos = scaled((x, y))
        assert view.target(pos) == target
        view.label.reset_mock()
        view.draw(pos)
        assert any(
            battle.units[target].callsign in str(call.args[0]) and expected in str(call.args[0])
            for call in view.label.call_args_list
        )
        mouse((x, y), 3)
        assert not view.mode and battle.commands == history
        assert (battle.ap[actor], battle.active.stamina) == resources
        assert battle.rng.getstate() == rng
    mouse((590, 650))
    mouse(view.point((5, 12)))
    assert battle.commands == history and view.mode == "strike"
    mouse(view.point(battle.units[1].pos))
    assert battle.commands == history + [Command(actor, "strike", 1)]


def test_mixed_tactics_6v8_speed_replay():
    pg.init()

    def run(speed: int) -> tuple:
        def team(n: int) -> list[Fighter]:
            return [
                Fighter((0, 0), ("Swordsman", "Archer", "Spearman", "Axeman")[k % 4])
                for k in range(n)
            ]

        b = Battle(3, rosters=(team(6), team(8)), preset="Crow's End Village", tactics=True)
        v = View(b)
        v.speed = speed
        v.muted = True
        for i in b.living(0):
            if i == 0:
                continue
            v.inspect = i
            if i == 4:
                v.assign("protect", 2)
            else:
                v.assign("advance")
        manual = False
        reviewed = False
        for _ in range(6000):
            if speed == 1 and not reviewed and not v.delay and len(b.commands) == 119:
                assert b.round == 6 and b.actor == 2
                for size in ((800, 450), (1280, 720)):
                    check_village_targets(b, size)
                reviewed = True
            if b.over:
                break
            if v.offer_end:
                v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN), (0, 0))
            elif not v.delay and not v.automatic:
                assert b.actor == 0
                if not manual:
                    v.issue(Command(0, "pivot", cell=ring(b.active.pos)[1]))
                    manual = True
                else:
                    v.inspect = 0
                    v.assign("advance")
            v.update(0.2)
        assert speed != 1 or reviewed
        assert manual and b.over and b.round <= 100
        return b.commands, b.units, b.damage, b.kills, b.log, b.rng.getstate()

    assert run(1) == run(2) == run(4)


def test_blocked_exit_bow_exhaustion_and_fences():
    b = field()
    b.units[3].stamina = 0
    dest = (7, 8)
    assert risks(b, [dest]) == [(1, 1)]
    b.tiles.fences.add(edge(b.active.pos, b.units[1].pos))
    assert not risks(b, [dest])
    b.tiles.fences.clear()
    b.units[1] = Fighter((9, 8), "Archer")
    assert not risks(b, [dest])


def test_two_attackers_and_turning_defender():
    b = field()
    b.units[2].pos = (10, 8)
    d = b.units[1]
    assert [angle(b.units[i].pos, d) for i in (0, 2)] == ["Front", "Rear"]
    b.actor = 1
    assert b.play(Command(1, "pivot", cell=(10, 8)))
    assert [angle(b.units[i].pos, d) for i in (0, 2)] == ["Rear", "Front"]


def test_directional_power_and_morale_only_on_wounds():
    for facing, raw, gain, loss in [(3, 4, 4, 8), (1, 5, 6, 13), (0, 6, 9, 23)]:
        b = field()
        a, d = b.units[:2]
        d.facing = facing
        shot = forecast(a, d, tiles=b.tiles)
        assert shot.raw == raw and 0 < shot.normal.hp < raw
        hp = d.hp
        g = b.pair(1)
        g.rng.seed(0)
        assert g.play("strike")
        assert hp - d.hp == shot.normal.hp
        assert (a.morale, d.morale) == (75 + gain, 75 - loss)
        assert d.disrupted == (facing == 0)

    for facing, seed in [(0, 23), (1, 2)]:
        b = field(shields=True)
        a, d = b.units[:2]
        d.facing = facing
        g = b.pair(1)
        g.rng.seed(seed)
        assert g.play("strike")
        assert d.hp == d.stats.hp and not d.disrupted
        assert a.morale == 75 and d.morale == (78 if seed == 2 else 75)


def test_high_ground_stacks_before_rounding_and_armour():
    b = field("Spearman")
    a, d = b.units[:2]
    d.facing = 0
    b.tiles.heights[a.pos] = 1
    # 3 * 2.25 = 6.75, rounding the height first would incorrectly give 8.
    assert forecast(a, d, tiles=b.tiles).raw == 7
    a.pos = (7, 8)
    b.tiles.heights[a.pos] = 1
    assert forecast(a, d, skill=True, tiles=b.tiles).raw == 9
    d.guard = True
    assert forecast(a, d, skill=True, tiles=b.tiles).raw == 6
    d.guard = False
    d.facing = None
    assert forecast(a, d, skill=True, tiles=b.tiles).raw == 6


def test_bow_rear_uses_cover_and_breaks_shield_wall_until_activation():
    b = field(shields=True)
    b.units[0] = Fighter((6, 8), "Archer")
    a, d = b.units[:2]
    a.tactical = True
    a.facing = 0
    b.units[2].pos = (3, 3)
    b.units[3].pos = (10, 8)
    d.facing = b.units[3].facing = 0
    b.tiles.fences.add(edge((8, 8), d.pos))
    assert links(b)[1, 3] == "Shield Wall"
    shot = forecast(a, d, skill=True, tiles=b.tiles)
    assert (shot.hit, shot.raw, shot.block) == (80, 6, 0)
    b.rng.seed(0)
    assert b.play(Command(0, "skill", 1))
    assert d.hp == d.stats.hp - shot.normal.hp and d.shield > 0
    assert d.disrupted and (1, 3) not in links(b)
    assert b.play(Command(0, "wait"))
    assert b.actor == 3 and d.disrupted
    assert b.play(Command(3, "wait"))
    assert b.actor == 1 and not d.disrupted and links(b)[1, 3] == "Shield Wall"


def test_rear_opportunity_disrupts_and_charges_morale_once():
    b = field()
    b.units[3].pos = (15, 10)
    a, d = b.units[:2]
    a.facing = 3
    b.rng.seed(0)
    assert b.play(Command(0, "move", cell=(7, 8)))
    assert a.disrupted and b.reactions == [(1, "Opportunity", a.stats.hp - a.hp)]
    assert (d.morale, a.morale) == (84, 52)


def test_tactical_target_choice_for_both_controllers():
    b = field()
    b.ap[0] = 4
    a, front, ally, rear = b.units
    ally.pos = (4, 4)
    rear.pos = (7, 8)
    front.facing = rear.facing = 3
    assert angle(a.pos, front) == "Front" and angle(a.pos, rear) == "Rear"
    orders = Orders()
    orders.assign(b, 0, "advance")
    assert b.decide().target == orders.choose(b).target == 3
    front.hp = 1
    front.shield = 0
    assert b.decide().target == orders.choose(b).target == 1
    front.hp = front.stats.hp
    rear.pos = (19, 15)
    assert 3 not in b.known(0)
    assert b.decide().target == orders.choose(b).target == 1


def test_unshielded_flank_route_and_hold_respects_post():
    b = field()
    b.units[3].pos = (19, 15)
    b.units[2].pos = (2, 4)
    target = b.units[1]
    target.shield = 0
    target.facing = 2
    assert angle(b.active.pos, target) == "Front"
    assert b.decide().action in ("strike", "skill")
    target.reacted = True  # Circling is safe once the defender spent its attack.
    c = b.decide()
    assert c.action == "move" and angle(c.cell, target) != "Front"
    orders = Orders()
    orders.assign(b, 0, "hold")
    assert orders.choose(b).action in ("strike", "skill")
    assert b.play(c)
    assert b.decide().action in ("strike", "skill")


def test_rear_wound_breaks_spear_line_without_cancelling_brace():
    b = field("Spearman")
    a, d, ally, partner = b.units
    ally.pos = (3, 8)
    partner.pos = (10, 8)
    d.facing = partner.facing = 0
    d.wall = partner.wall = True
    assert links(b)[1, 3] == "Spear Line"
    b.rng.seed(0)
    assert b.play(Command(0, "strike", 1))
    assert d.disrupted and d.wall and (1, 3) not in links(b)
    assert "Disrupt" in forecast(a, d, tiles=b.tiles).approach.label()


def test_zero_power_flank_has_no_morale_bonus():
    b = field("Spearman")
    a, d = b.units[:2]
    d.guard = True
    b.tiles[d.pos] = "Woods"
    d.facing = 1
    assert forecast(a, d, tiles=b.tiles).normal.hp == 0
    g = b.pair(1)
    g.rng.seed(1)
    assert g.play("strike")
    assert (a.morale, d.morale) == (75, 75) and not d.disrupted


def test_enemy_circling_player_provokes_before_step():
    for tactics in (False, True):
        check_circling(tactics)


def check_circling(tactics: bool) -> None:
    for n in range(6):
        b = field(tactics=tactics)
        b.actor = 1
        b.units[2].pos, b.units[3].pos = (3, 3), (16, 8)
        defender = b.units[0]
        surrounding = ring(defender.pos)
        start = surrounding[n]
        dest = surrounding[(n + 1) % 6]
        b.active.pos = start
        assert b.paths()[dest] == [dest]
        assert risks(b, [dest]) == [(1, 0)]
        assert b.play(Command(1, "move", cell=dest))
        assert b.reactions[0][:2] == (0, "Opportunity")
        assert b.counter_contacts[0][:2] == (0, start)
        assert defender.reacted and b.units[1].pos == start and b.pinned
        assert not b.play(Command(1, "move", cell=dest))


def test_routing_enemy_stopped_by_player_even_on_miss():
    from unittest.mock import Mock

    from carrion.combat.awareness import preview

    for tactics in (False, True):
        for roll in (1, 100):
            b = field(tactics=tactics)
            b.actor = 1
            b.units[2].pos = (3, 3)
            runner = b.active
            runner.morale = 1
            start, hp = runner.pos, runner.hp
            b.rng = Mock()
            b.rng.randint.return_value = roll
            path = b.escape_path()
            assert path
            plan = preview(b, path)
            assert plan.steps == 0 and plan.opportunity == (0,)
            assert plan.ap == b.ap[1] and plan.stamina == runner.stamina
            assert b.play(b.decide())
            assert b.reactions[0][:2] == (0, "Opportunity")
            assert (runner.hp < hp) == (roll == 1)
            assert runner.pos == start and not runner.lost
            assert b.actor != 1 and not b.pinned


def test_pin_after_partial_move_preserves_other_actions():
    from carrion.combat.awareness import preview

    b = field()
    b.units[3].pos = (15, 9)
    b.units[2].pos = (3, 4)
    b.active.pos = (7, 8)
    path = [(8, 8), (8, 9)]
    assert preview(b, path).steps == 1
    assert move_step(b, path[0]) is None
    assert move_step(b, path[1]) == 1
    assert b.pinned and b.active.pos == path[0] and b.ap[0] == 6
    assert b.paths() == {path[0]: []}
    assert b.play(Command(0, "strike", 1))
    assert b.pinned
    assert b.play(Command(0, "wait")) and not b.pinned
