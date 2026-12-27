"""End-to-end restart boundaries, battle records and saved controls."""

import pygame as pg
import pytest

from carrion.ai.duelist import decide
from carrion.combat.skirmish import Battle, Command, Fighter
from carrion.ui.controls import BACK, SKIRMISH_MENU, Settings
from carrion.ui.skirmish import View
from carrion.ui.title import Title
from main import new_duel


def key(code: int) -> pg.event.Event:
    return pg.event.Event(pg.KEYDOWN, key=code)


def team(n: int) -> list[Fighter]:
    return [
        Fighter((0, 0), ("Swordsman", "Archer", "Spearman", "Axeman")[i % 4], callsign="Twin")
        for i in range(n)
    ]


def test_duel_report_and_fresh_rematch():
    setup = [Fighter((7, 7)), Fighter((12, 7), "Axeman")]
    g = new_duel(setup, 3)
    with pytest.raises(ValueError):
        g.results()
    while not g.over:
        assert g.play(*decide(g))
    r = g.results()
    assert r.outcome == "Defeat" and r.rows[0].fatal_hit.cause == "Cleave"
    assert r.rows[1].damage == setup[0].hp and r.rows[1].kills == 1
    assert not g.play("rest") and g.results() == r
    fresh = new_duel(setup, 3)
    assert not fresh.log and not fresh.hits and fresh.ap == 8 and fresh.round == 1
    assert all(f.hp == f.stats.hp and f.stamina == f.max_stamina for f in fresh.fighters)
    fresh.round = 100
    fresh.turn = 1 - fresh.opener
    fresh.fighters[fresh.opener].bleeding = 1
    assert fresh.play("wait")
    assert fresh.results().outcome == "Draw" and not fresh.hits


@pytest.mark.parametrize("tactics", [False, True])
def test_delegation_pause_replay_and_restart(tactics, monkeypatch):
    monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    pg.font.init()
    setup = team(6), team(8)
    b = Battle(3, rosters=setup, preset="Greenfields", tactics=tactics)
    v = View(b)
    v.muted = True
    v.inspect = 0
    v.assign("advance")
    v.handle(key(pg.K_d), (0, 0))
    assert not v.auto and not v.orders.jobs
    v.handle(key(pg.K_v), (0, 0))
    paused = False
    for _ in range(2500):
        if b.over:
            break
        for side in (0, 1):
            known = b.known(side)
            assert [j for j in range(len(b.units)) if b.known_enemy(side, j)] == known
        if v.offer_end:
            v.handle(key(pg.K_ESCAPE), (0, 0))
        v.update(1)
        if v.delay and not paused and b.commands[-1].action in ("strike", "skill"):
            paused = True
            v.handle(key(pg.K_p), (0, 0))
            before = v.delay, len(b.commands)
            v.update(5)
            assert before == (v.delay, len(b.commands))
            v.handle(key(pg.K_f), (0, 0))
            v.handle(key(pg.K_p), (0, 0))
    assert paused and b.over and v.journal_lines == b.log
    v.update(2)
    v.draw((0, 0))
    report = b.results()
    assert [r.id for r in report.rows] == list(range(14))
    assert [sum(report.counts(s)) for s in (0, 1)] == [6, 8]
    assert [r.kills for r in report.rows] == b.kills
    assert [r.damage for r in report.rows] == b.damage
    assert sum(b.damage) == sum(f.stats.hp - f.hp for f in b.units)
    assert not b.play(Command(b.actor, "rest"))
    assert v.handle(key(pg.K_r), (0, 0)) == "restart"
    fresh = v.restart(b.seed)
    expected = Battle(b.seed, rosters=setup, preset=b.preset, tactics=True)
    assert fresh.b.units == expected.units and fresh.b.ap == expected.ap
    assert fresh.b.order == expected.order and fresh.b.tiles == expected.tiles
    assert fresh.b.tactics and fresh.speed == 2 and fresh.muted
    assert not (fresh.spectator or fresh.auto or fresh.orders.history or fresh.orders.jobs)
    assert not (fresh.delay or fresh.paused or fresh.notes or fresh.b.hits or fresh.b.commands)
    assert not (fresh.b.log or fresh.b.bleeder or fresh.b.visited or fresh.b.reactions)
    # Historical command streams must replay under their original rules.
    replay = fresh.b if tactics else Battle(b.seed, rosters=setup, preset=b.preset, tactics=False)
    for c in b.commands:
        assert replay.play(c)
    assert replay.results() == report and replay.hits == b.hits
    assert replay.log == b.log


def test_bleed_and_pursuit_results():
    pg.font.init()
    b = Battle(3, rosters=(team(1), team(1)))
    b.actor = 0
    b.units[1].hp = b.units[1].bleeding = 1
    b.bleeder[1] = 0
    assert b.play(Command(0, "wait"))
    row = b.results().rows[1]
    assert row.fatal_hit.source == 0 and row.fatal_hit.cause == "Bleeding"
    b = Battle(4, rosters=(team(1), team(1)))
    b.units[1].morale = 2
    v = View(b)
    assert v.offer_end
    v.handle(key(pg.K_RETURN), (0, 0))
    assert b.results().counts(1) == (0, 0, 1)
    assert b.results().rows[1].condition == "Allowed to flee"
    assert "pursuit called off" in v.journal_lines[-1] and not b.hits


def test_keys_save_restart_and_bad_file(tmp_path, monkeypatch):
    pg.font.init()
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    menu = Title(paused=Settings(speed=4, muted=True))
    click = pg.event.Event(pg.MOUSEBUTTONDOWN, button=1)
    for index in (1, 3, 6):
        menu.handle(click, menu.boxes()[index].center)
    for code in (pg.K_r, pg.K_g):
        menu.handle(key(code), (0, 0))
        assert menu.capture == "rest"
    menu.handle(key(pg.K_h), (0, 0))
    assert not menu.capture
    menu.handle(click, menu.boxes()[8].center)
    menu.handle(click, BACK.center)
    assert menu.page == "settings"
    settings = Settings.load()
    assert settings == menu.settings and settings.action(pg.K_t) is None
    assert settings.action(pg.K_h) == "rest" and settings.action(pg.K_2) == "strike"
    v = View(Battle(4), settings)
    v.b.actor = 0
    assert v.handle(click, SKIRMISH_MENU.center) == "pause"
    assert not v.b.commands
    v.handle(key(pg.K_h), (0, 0))
    assert v.b.commands[-1].action == "rest"
    assert v.restart(5).settings == settings
    (tmp_path / "CarrionCompany" / "settings.json").write_text("{broken")
    assert Settings.load() == Settings()


@pytest.mark.parametrize("tactics", [False, True])
def test_six_vs_eight_hidden_actors_do_not_change_intel(tactics, monkeypatch):
    from carrion.combat.awareness import preview
    from carrion.combat.battlefield import Board

    monkeypatch.delenv("CARRION_TEST_AUTOBATTLE", raising=False)
    pg.font.init()

    def probe(location, name):
        b = Battle(3, rosters=(team(6), team(8)), preset="Greenfields", tactics=tactics)
        b.tiles = Board("Greenfields")
        allies, enemies = b.living(0), b.living(1)
        for n, index in enumerate(allies):
            b.units[index].pos = (2, 4 + n)
        for n, index in enumerate(enemies):
            b.units[index].pos = (18, 3 + n)
        hidden = enemies[-1]
        b.units[hidden].pos = location
        b.units[hidden].callsign = name
        b.actor = allies[0]
        b.order = [*allies, *enemies]
        assert not b.known(0)
        v = View(b)
        v.muted = True
        assert not v.shown(hidden) and v.target(v.point(location)) is None
        destination = (3, 4)
        pos = v.point(destination)
        v.handle(key(pg.K_1), pos)
        assert v.mode == "move_mode"
        plan = preview(b, v.paths[destination])
        v.draw(pos)
        frame = pg.image.tobytes(v.screen, "RGB")
        choice = b.decide()
        v.handle(key(pg.K_ESCAPE), pos)
        b.actor = hidden
        b.order = [hidden, *allies, *enemies[:-1]]
        v = View(b)
        v.muted = True
        v.issue(Command(hidden, "wait"))
        assert b.commands and name not in v.message and name not in str(v.journal_lines)
        return plan, frame, choice, v.message, v.journal_lines

    assert probe((18, 13), "Hidden West") == probe((19, 14), "Hidden East")


def verify_pursuit_report(view):
    from unittest.mock import Mock, patch

    b = view.b
    report = b.results()
    assert [row.id for row in report.rows] == list(range(14))
    assert sum(line.endswith(" fell") for line in b.log) == sum(not f.hp for f in b.units)
    assert sum(" lost / fled the field at " in line for line in b.log) == sum(
        f.lost and not f.allowed_to_flee for f in b.units
    )
    assert sum(line.endswith(" lost / allowed to flee") for line in b.log) == sum(
        f.allowed_to_flee for f in b.units
    )
    for row in report.rows:
        fighter = b.units[row.id]
        assert row.side == b.side[row.id] and row.hp == fighter.hp
        assert row.damage == b.damage[row.id] and row.kills == b.kills[row.id]
        fatal = [hit for hit in b.hits if hit.victim == row.id and hit.fatal]
        assert fatal == ([row.fatal_hit] if not fighter.hp else [])
        if fighter.lost:
            assert row.condition == ("Allowed to flee" if fighter.allowed_to_flee else "Routed off map")
    with patch.object(view, "label", Mock(wraps=view.label)) as label:
        view.report()
        cells = [call.args[0] for call in label.call_args_list]
        for side in (0, 1):
            team = [u for u, owner in zip(b.units, b.side, strict=True) if owner == side]
            alive = sum(f.on_field for f in team)
            dead = sum(not f.hp for f in team)
            gone = sum(f.lost for f in team)
            assert alive + dead + gone == len(team)
            assert report.counts(side) == (alive, dead, gone)
            assert f"{alive} survived      {dead} fallen      {gone} lost" in cells


@pytest.mark.parametrize("tactics", [False, True])
@pytest.mark.parametrize("release", [False, True])
def test_full_pursuit_choice_and_clean_restart(monkeypatch, tactics, release):
    from carrion.ui.skirmish import END_BUTTON, PURSUE_BUTTON

    monkeypatch.setenv("CARRION_TEST_AUTOBATTLE", "1")
    pg.font.init()

    def battle():
        return Battle(1, rosters=(team(6), team(8)), preset="Greenfields", tactics=tactics)

    b = battle()
    v = View(b)
    v.muted = True
    v.handle(key(pg.K_v), (0, 0))
    for _ in range(1500):
        if v.offer_end or b.over:
            break
        v.update(1)
    assert v.offer_end and b.hits and b.living(1)
    previous = list(b.hits)
    count = len(b.commands)
    fleeing = b.living(1)
    v.update(10)
    assert len(b.commands) == count and b.hits == previous
    button = END_BUTTON if release else PURSUE_BUTTON
    for kind in (pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP):
        v.input_event(pg.event.Event(kind, button=1), button.center)
    assert b.over == release
    if release:
        assert all(b.units[j].allowed_to_flee for j in fleeing)
        assert len(b.commands) == count + 1 and b.hits == previous
    else:
        assert v.pursuing and len(b.commands) == count
        for _ in range(1500):
            if b.over:
                break
            if v.offer_end:
                v.handle(key(pg.K_ESCAPE), (0, 0))
            v.update(1)
        assert b.over and not any(b.units[j].allowed_to_flee for j in fleeing)
    verify_pursuit_report(v)
    report = b.results()
    for _ in range(3):
        v.update(2)
        assert b.results() == report
    replay = battle()
    for cmd in b.commands:
        assert replay.play(cmd)
    assert replay.hits == b.hits and replay.results() == report
    fresh = v.restart(b.seed)
    assert not (fresh.pursuing or fresh.offer_end or fresh.delay or fresh.audio.pending)
    assert not (fresh.b.commands or fresh.b.hits or fresh.auto or fresh.spectator)
    assert not any(unit.allowed_to_flee for unit in fresh.b.units)
