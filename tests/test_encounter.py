import json
from dataclasses import replace
from pathlib import Path

import pygame as pg
import pytest

from carrion.campaign.bandits import GANGS
from carrion.campaign.company import issue
from carrion.campaign.encounter import deploy
from carrion.campaign.snapshot import decode
from carrion.ui.atlas import Atlas

V1 = Path(__file__).parent / "fixtures/blackwater-v1.json"


def contact():
    state = decode(V1.read_text(encoding="utf8"))
    assert state.company.battles == 0 and not state.company.recovering
    state.company.hired.append("beric")
    state.company.formation.append("beric")
    state.company.owners.update(issue(("beric",)))
    state.patrols.contact = GANGS[0]
    return state


@pytest.mark.parametrize("lost", [True, False])
def test_recruit_rest_and_idempotent_reward(lost):
    state = contact()
    encounter, battle = deploy(state)
    gold = state.trip.gold
    ines = battle.units[next(i for i, k in encounter.slots if k == "ines")]
    assert ines.callsign == "Ines Vale"
    if lost:
        ines.lost = True
    else:
        ines.hp = 0
    for unit, side in zip(battle.units, battle.side, strict=True):
        if side == 1:
            unit.hp = 0
    report = battle.results()
    assert report.outcome == "Victory"
    before = state.encode()
    with pytest.raises(ValueError):
        encounter.apply(state, replace(report, seed=0))
    assert state.encode() == before
    encounter.apply(state, report)
    saved = state.encode()
    assert json.loads(saved)["schema"] == 28
    loaded = decode(saved)
    assert not encounter.apply(loaded, report)
    assert loaded.encode() == saved
    assert loaded.trip.gold == gold + GANGS[0].reward
    assert loaded.company.available == ("founder-1", "founder-2", "founder-3", "beric")
    assert loaded.company.wages == 10
    assert loaded.company.loyalty("ines") == int(not lost)
    for _ in range(3):
        replay = decode(loaded.encode())
        assert not encounter.apply(replay, report)
        assert replay.encode() == saved
    loaded.patrols.contact = GANGS[1]
    next_encounter, _ = deploy(loaded)
    assert next_encounter.slots[3:] == ((6, "beric"),)
    next_encounter.apply(loaded, None)
    assert loaded.trip.gold == gold + GANGS[0].reward - 20
    loaded.company.rest(loaded.trip)
    assert loaded.company.recovering == ["ines"]
    while loaded.trip.stops:
        loaded.trip.tick()
    loaded.company.rest(loaded.trip)
    assert loaded.company.available == ("founder-1", "founder-2", "founder-3", "ines", "beric")


def test_defeat_and_invalid_recovery_data():
    state = contact()
    encounter, battle = deploy(state)
    for unit, side in zip(battle.units, battle.side, strict=True):
        if side == 0:
            unit.hp = 0
    encounter.apply(state, battle.results())
    assert not state.company.available
    assert not state.patrols.defeated
    state.patrols.contact = GANGS[1]
    with pytest.raises(ValueError, match="No ready"):
        deploy(state)
    atlas = Atlas()
    atlas.company = state.company
    atlas.patrols = state.patrols
    atlas.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_f), (0, 0))
    atlas.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), (300, 390))
    assert not atlas.fight
    atlas.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_e), (0, 0))
    assert not atlas.patrols.contact
    for invalid in (["unknown"], ["ines", "ines"]):
        data = json.loads(state.encode())
        data["company"]["recovering"] = invalid
        with pytest.raises(ValueError):
            decode(json.dumps(data))


def test_mixed_casualties_keep_identity_across_slot_changes():
    state = contact()
    encounter, battle = deploy(state)
    for slot, key in encounter.slots:
        if key == "founder-1":
            battle.units[slot].hp = 0
        if key == "ines":
            battle.units[slot].lost = True
    for unit, side in zip(battle.units, battle.side, strict=True):
        if side:
            unit.hp = 0
    encounter.apply(state, battle.results())
    loaded = decode(state.encode())
    assert loaded.company.recovering == ["founder-1", "ines"]
    loaded.patrols.contact = GANGS[1]
    second, battle = deploy(loaded)
    assert tuple(key for _, key in second.slots) == ("founder-2", "founder-3", "beric")
    assert battle.units[second.slots[0][0]].kind == "Spearman"
    second.apply(loaded, None)
    while loaded.trip.stops:
        loaded.trip.tick()
    loaded.company.rest(loaded.trip)
    assert len(loaded.company.available) == 5


def test_gear_swap_withdrawal_and_legacy_upgrade():
    state = contact()
    old = json.loads(state.encode())
    old["schema"] = 2
    old["company"].pop("owners")
    old["company"].pop("formation")
    old["company"].pop("trade_revision")
    old["company"].pop("contracts")
    old["company"].pop("camp")
    old["company"].pop("duties")
    old["company"].pop("supply")
    for key in ("standing", "heat", "reputation", "care", "rescues", "missed_pay", "control", "rival_start", "rival_phase", "passage", "residents", "relief_stock", "ration_lots"):
        old["company"].pop(key)
    old["company"].update(deadline=state.company.deadline, paid=state.company.paid)
    old["company"]["cash"].pop()
    old["company"]["stalls"].pop()
    state = decode(json.dumps(old))
    c = state.company
    assert "stowed" in c.equip("ines", "founder-1:0")
    assert c.owners["ines:2"] == "stash"
    assert c.equip("ines", "ines:2") == "Two hands required"
    c.equip("founder-1", "ines:2")
    c.equip("ines", "founder-3:1")
    encounter, battle = deploy(state)
    for slot, key in encounter.slots:
        unit = battle.units[slot]
        assert (unit.weapon, unit.suit, unit.offhand) == c.kit(key)
    encounter.apply(state, None)
    loaded = decode(state.encode()).company
    assert loaded.owners == c.owners
    assert loaded.kit("ines") == ("Claymore", "Leather", "None")
    assert loaded.kit("founder-1") == ("Spear", "Chainmail", "Wood")
    assert set(loaded.owners) == set(issue(loaded.members))
    for bad in ({"ines:2": "ines"}, {"ines:0": "ines"}, {"ines:1": "ghost"}, {"extra": "stash"}):
        data = json.loads(state.encode())
        data["company"]["owners"].update(bad)
        with pytest.raises(ValueError):
            decode(json.dumps(data))


def test_order_reserves_recovery_and_board():
    state = contact()
    legacy = json.loads(state.encode())
    legacy["schema"] = 3
    legacy["company"].pop("formation")
    legacy["company"].pop("trade_revision")
    legacy["company"].pop("contracts")
    legacy["company"].pop("camp")
    legacy["company"].pop("duties")
    legacy["company"].pop("supply")
    for key in ("standing", "heat", "reputation", "care", "rescues", "missed_pay", "control", "rival_start", "rival_phase", "passage", "residents", "relief_stock", "ration_lots"):
        legacy["company"].pop(key)
    legacy["company"].update(deadline=state.company.deadline, paid=state.company.paid)
    legacy["company"]["cash"].pop()
    legacy["company"]["stalls"].pop()
    state = decode(json.dumps(legacy))
    c = state.company
    assert tuple(c.formation) == c.members
    c.assign("beric", 0)
    c.assign("ines", None)
    c.recovering.append("founder-2")
    loaded = decode(state.encode())
    party = loaded.company
    assert party.reserves == ("ines",)
    assert party.owners == c.owners and party.wages == 10
    encounter, battle = deploy(loaded)
    assert tuple(key for _, key in encounter.slots) == ("beric", "founder-3", "founder-1")
    assert battle.units[0].callsign == "Beric Fenward"
    assert len({u.pos for u in battle.units}) == len(battle.units)
    assert all(battle.tiles[u.pos] != "Rock" for u in battle.units)
    party.assign("ines", 0)
    assert party.reserves == ("beric",)
    with pytest.raises(ValueError, match="Stale"):
        encounter.apply(loaded, None)
    party.assign("beric", None)
    assert not party.reserves
    for bad in ([], ["ines", "ines"], ["ghost"]):
        data = json.loads(state.encode())
        data["company"]["formation"] = bad
        with pytest.raises(ValueError):
            decode(json.dumps(data))


@pytest.mark.parametrize("accepted", [True, False])
def test_red_sash_receipt_not_a_second_payout(accepted):
    from carrion.campaign.contracts import SASH
    from carrion.campaign.snapshot import GANG_IDS

    atlas = Atlas()
    atlas.trip.town = 3
    if accepted:
        for k in (pg.K_t, pg.K_RETURN, pg.K_RETURN, pg.K_ESCAPE, pg.K_ESCAPE):
            atlas.handle(pg.event.Event(pg.KEYDOWN, key=k), (0, 0))
        assert atlas.company.bounty.accepted == atlas.trip.hour
    state = atlas.snapshot()
    gang = GANG_IDS[SASH.target]
    state.patrols.contact = gang
    state = decode(state.encode())
    encounter, battle = deploy(state)
    for unit, side in zip(battle.units, battle.side, strict=True):
        if side:
            unit.hp = 0
    report = battle.results()
    before = state.trip.gold
    encounter.apply(state, report)
    for _ in range(2):
        state = decode(state.encode())
        assert not encounter.apply(state, report)
        assert state.trip.gold == before + gang.reward == before + SASH.reward
        assert state.company.bounty_action(state.trip, "accept") == "Unavailable"
        job = state.company.bounty
        assert job.branch == ("paid" if accepted else "unavailable")
        assert bool(job.receipt) == accepted
    inconsistent = json.loads(state.encode())
    inconsistent["patrols"]["defeated"] = []
    with pytest.raises(ValueError):
        decode(json.dumps(inconsistent))
    for key, value in [
        ("id", "bad"),
        ("issuer", "unknown"),
        ("events", job.events * 2),
        ("receipt", "fake"),
    ]:
        data = json.loads(state.encode())
        data["company"]["contracts"][SASH.key][key] = value
        with pytest.raises(ValueError):
            decode(json.dumps(data))


def test_bounty_conditions_and_alternatives():
    for action in ("refuse", "abandon"):
        a = Atlas()
        c, t = a.company, a.trip
        assert c.bounty_action(t, "accept") == "Unavailable"
        t.town = 3
        if action == "abandon":
            c.bounty_action(t, "accept")
        c.bounty_action(t, action)
        loaded = decode(a.snapshot().encode())
        assert loaded.company.bounty.branch == ("refused" if action == "refuse" else "abandoned")
        assert loaded.trip.gold == 120


def test_contradictory_report_cannot_award_or_injure():
    state = contact()
    encounter, battle = deploy(state)
    for fighter, side in zip(battle.units, battle.side, strict=True):
        if not side:
            fighter.hp = 0
    defeat = battle.results()
    assert defeat.outcome == "Defeat"
    before = state.encode()
    enemy = next(row for row in defeat.rows if row.side)
    for bad in ("Victory", "Draw"):
        with pytest.raises(ValueError):
            encounter.apply(state, replace(defeat, outcome=bad))
        assert state.encode() == before
    for change in ({"side": 0}, {"name": "Wrong slot"}, {"hp": 0}, {"id": True}):
        rows = tuple(replace(row, **change) if row == enemy else row for row in defeat.rows)
        with pytest.raises(ValueError):
            encounter.apply(state, replace(defeat, rows=rows))
        assert state.encode() == before
    encounter.apply(state, defeat)
    assert not state.company.available and not state.patrols.defeated


def test_round_cap_draw_can_settle_once():
    state = contact()
    encounter, battle = deploy(state)
    battle.round = 101
    report = battle.results()
    assert report.outcome == "Draw" and report.rounds == 100
    encounter.apply(state, report)
    saved = state.encode()
    assert not encounter.apply(state, report)
    assert saved == state.encode()


@pytest.mark.parametrize(
    "result, description",
    [("fallen", "Fell in battle"), ("escaped", "Routed off the field"), ("released", "Allowed to flee")],
)
def test_named_target_outcome_and_single_receipt(result, description):
    from carrion.campaign.contracts import SASH, SASH_LEADER
    from carrion.campaign.snapshot import GANG_IDS

    atlas = Atlas()
    atlas.trip.town = 3
    atlas.company.bounty_action(atlas.trip, "accept")
    atlas.patrols.contact = GANG_IDS[SASH.target]
    state = decode(atlas.snapshot().encode())
    encounter, battle = deploy(state)
    for fighter, side in zip(battle.units, battle.side, strict=True):
        if not side:
            continue
        if fighter.callsign == SASH_LEADER and result != "fallen":
            fighter.lost = True
            fighter.allowed_to_flee = result == "released"
        else:
            fighter.hp = 0
    report = battle.results()
    encounter.apply(state, report)
    saved = state.encode()
    for _ in range(3):
        state = decode(state.encode())
        assert state.company.bounty.target_report == description
        assert state.trip.gold == 120 + SASH.reward
        assert not encounter.apply(state, report) and state.encode() == saved
    for event in ("target:captive", "battle:2", "target:missing"):
        data = json.loads(saved)
        data["company"]["contracts"][SASH.key]["events"][-2] = event
        with pytest.raises(ValueError):
            decode(json.dumps(data))


def test_old_bounty_preserves_payment_without_inventing_target_fate():
    source = V1.with_name("blackwater-v22.json").read_text(encoding="utf8")
    assert json.loads(source)["schema"] == 22
    loaded = decode(source)
    assert loaded.company.bounty.target_report == "Earlier report unavailable"
    assert loaded.trip.gold == 155 and loaded.company.bounty.receipt
    assert decode(loaded.encode()) == loaded
