"""Versioned Blackwater Vale snapshots. No renderer, clock or storage dependencies."""

import json
from dataclasses import asdict, dataclass
from math import isfinite

from .bandits import GANGS, MAP_CELLS, Patrols
from .company import (
    BUNDLE_LIMIT,
    CANDIDATES,
    CAPACITY,
    FOUNDERS,
    OCCUPATION_HOURS,
    PRICES,
    RULERS,
    SIEGE_HOURS,
    TOWN_IDS,
    TRADER_CASH,
    TRADER_STOCK,
    Company,
    issue,
)
from .contracts import (
    BELL,
    FERRY,
    FORD,
    GRAIN,
    PINES,
    RING,
    SASH,
    SILK,
    WAGON,
    WEIGHTS,
    Contract,
    legacy,
    restore,
)
from .overland import TICKS, XY, March, Point
from .supply import Lane, lanes
from .travel import ROADS, TOWNS, Journey

GANG_IDS = dict(zip(("wolves", "knives", "rats", "crows", "sashes", "hounds"), GANGS, strict=True))
VERSION = {"schema": 31, "world": "blackwater-vale", "roads": 1, "rules": 1}


@dataclass
class Snapshot:
    trip: Journey
    march: March | None
    company: Company
    patrols: Patrols
    target: int
    free: bool
    waypoint: int | None

    def encode(self) -> str:
        t, p = self.trip, self.patrols
        trip = asdict(t)
        trip.update(town=TOWN_IDS[t.town], stops=[TOWN_IDS[i] for i in t.stops])
        march = asdict(self.march) if self.march else None
        if march and self.march and self.march.town is not None:
            march["town"] = TOWN_IDS[self.march.town]
        ids = {gang: key for key, gang in GANG_IDS.items()}
        data = dict(
            VERSION,
            trip=trip,
            march=march,
            company=asdict(self.company),
            target=TOWN_IDS[self.target],
            free=self.free,
            waypoint=self.waypoint,
            patrols={
                "passed": p.passed,
                "explored": sorted(p.explored),
                "sightings": {ids[g]: tick for g, tick in p.sightings.items() if g not in p.defeated},
                "contact": ids[p.contact] if p.contact else None,
                "defeated": sorted(ids[g] for g in p.defeated),
                "avoided": sorted(ids[g] for g in p.avoided),
            },
        )
        return json.dumps(data, allow_nan=False, sort_keys=True, separators=(",", ":"))


class Incompatible(ValueError):
    """A different version must not silently roll back to an older save."""


def check(valid: bool) -> None:
    if not valid:
        raise ValueError("Invalid campaign data")


def number(n: int, maximum: int = 10**9) -> int:
    check(type(n) is int and 0 <= n <= maximum)
    return n


def point(pair: list[float]) -> Point:
    check(isinstance(pair, list) and len(pair) == 2)
    x, y = pair
    check(all(type(n) in (int, float) and isfinite(n) for n in pair))
    check(0 <= x <= 960 and 0 <= y <= 720)
    return x, y


def company(data: dict, hour: int, cleared: bool) -> Company:
    check(data.keys() == Company.__dataclass_fields__.keys())
    c = Company(**data)
    for values in (c.heat, c.standing):
        check(isinstance(values, list) and len(values) == len(TOWNS))
        check(all(type(n) is int and abs(n) <= 10**9 for n in values))
    check(min(c.heat) >= 0 and isinstance(c.reputation, dict))
    for key, score in c.reputation.items():
        check(bool(key.strip()) and type(score) is int and abs(score) <= 10**9)
    check(isinstance(c.care, dict))
    members = set(FOUNDERS).union(c.hired)
    for pair, event in c.care.items():
        patient, medic = pair.split(":")
        check(patient != medic and {patient, medic} <= members)
        check(isinstance(event, list) and len(event) == 2)
        number(event[0], hour)
        check(type(event[1]) is bool)
    check(isinstance(c.rescues, dict) and isinstance(c.missed_pay, dict))
    for pair, battle in c.rescues.items():
        patient, helper = pair.split(":")
        check(patient != helper and {patient, helper} <= members)
        check(number(battle, c.battles) > 0)
    for key, payday in c.missed_pay.items():
        check(key in c.hired)
        number(payday, hour)
    check(isinstance(c.control, dict))
    for town, entry in c.control.items():
        check(town in TOWN_IDS and isinstance(entry, list) and len(entry) == 2)
        check(number(entry[0]) > 0 and entry[1] in RULERS)
    number(c.rival_start)
    number(c.rival_phase, 4)
    check(isinstance(c.passage, dict))
    for town, status in c.passage.items():
        check(town in TOWN_IDS and c.heat[TOWN_IDS.index(town)] > 0)
        check(status in ("permit", "pursued"))
    check(isinstance(c.residents, dict) and c.residents.keys() == Company().residents.keys())
    for visits in c.residents.values():
        number(visits)
    check(type(c.relief_stock) is int and abs(c.relief_stock) <= 10**9)
    number(c.battles)
    c.contracts = restore(data["contracts"], hour, cleared, c.battles)
    if c.grain.accepted is not None:
        capture = c.rival_start + SIEGE_HOURS
        end = capture if c.rival_phase == 4 else capture + OCCUPATION_HOURS
        check(c.rival_phase != 0 and c.rival_start <= c.grain.accepted < end)
        if c.grain.branch == "expired":
            check(c.grain.progress == end and c.rival_phase in (3, 4))
        elif c.grain.branch:
            check(c.grain.progress < end)
            if c.grain.branch == "occupiers":
                check(c.grain.progress >= capture and c.rival_phase in (2, 3))
        else:
            check(hour < end and c.rival_phase in (1, 2))
    number(c.trade_revision)
    check(c.parcel_end in ("", "refused", "abandoned", "returned", "paid"))
    check(c.paid == (c.parcel_end == "paid"))
    check(not c.parcel_end or c.paid or c.deadline is None)
    check(
        isinstance(c.recovering, list)
        and len(set(c.recovering)) == len(c.recovering)
        and set(c.recovering) <= set(c.hired).union(FOUNDERS)
    )
    check(
        isinstance(c.hired, list)
        and len(set(c.hired)) == len(c.hired)
        and set(c.hired) <= CANDIDATES.keys()
    )
    check(
        isinstance(c.stalls, list)
        and isinstance(c.cash, list)
        and len(c.stalls) == len(c.cash) == 3
    )
    for items in [c.cargo, *c.stalls]:
        check(items.keys() == PRICES.keys())
        for qty in items.values():
            number(qty)
    check(isinstance(c.ration_lots, list) and len(c.ration_lots) == len(c.stalls))
    for lots in c.ration_lots:
        number(lots, BUNDLE_LIMIT)
    check(c.trader_room >= 0)
    if "recovered" in c.ring.events and not c.ring.branch:
        check(c.load <= CAPACITY)
    if c.contracts[SILK.key].accepted is not None and not c.contracts[SILK.key].branch:
        check(c.load <= CAPACITY)
    for cash in c.cash:
        number(cash)
    number(c.arrears)
    check(number(c.next_pay) % 24 == 6)
    if c.deadline is not None:
        number(c.deadline)
    check(type(c.paid) is bool and (not c.paid or c.deadline is not None))
    check(
        isinstance(c.formation, list)
        and 1 <= len(c.formation) <= 8
        and len(set(c.formation)) == len(c.formation)
        and set(c.formation) <= set(c.members)
    )
    check(c.supply.keys() == lanes().keys())
    for key, raw in data["supply"].items():
        check(raw.keys() == Lane.__dataclass_fields__.keys())
        lane = Lane(**raw)
        lane.validate(hour)
        c.supply[key] = lane
    c.check_duties(c.duties)
    c.validate_gear()
    return c


def decode(raw: str) -> Snapshot:
    try:
        check(type(raw) is str and len(raw) < 200000)
        data = json.loads(raw)
        if type(data["schema"]) is int and 8 <= data["schema"] <= 19:
            jobs = data["company"]["contracts"]
            check(WAGON.key not in jobs)
            jobs[WAGON.key] = asdict(Contract.offer(WAGON))
        if type(data["schema"]) is int and 1 <= data["schema"] <= 18:
            check("ration_lots" not in data["company"])
            data["company"]["ration_lots"] = Company().ration_lots
        if type(data["schema"]) is int and 1 <= data["schema"] <= 17:
            for field in ["residents","relief_stock"]:
                check(field not in data["company"])
                data["company"][field] = getattr(Company(), field)
        if type(data["schema"]) is int and 1 <= data["schema"] <= 16:
            for field in ["passage"]:
                check(field not in data["company"])
                data["company"][field] = {}
        if type(data["schema"]) is int and 1 <= data["schema"] <= 15:
            for field in ["rival_start","rival_phase"]:
                check(field not in data["company"])
                data["company"][field] = 0
            start = max(Company().rival_start, number(data["trip"]["hour"]) + 24)
            data["company"]["rival_start"] = start
        if type(data["schema"]) is int and 1 <= data["schema"] <= 14:
            for field in ["control"]:
                check(field not in data["company"])
                data["company"][field] = {}
        if type(data["schema"]) is int and 1 <= data["schema"] <= 13:
            for field in ["rescues","missed_pay"]:
                check(field not in data["company"])
                data["company"][field] = {}
        if type(data["schema"]) is int and 1 <= data["schema"] <= 12:
            check("care" not in data["company"])
            data["company"]["care"] = {}
        if type(data["schema"]) is int and 1 <= data["schema"] <= 11:
            defaults = Company()
            for key in ("standing", "heat", "reputation"):
                check(key not in data["company"])
                data["company"][key] = getattr(defaults, key)
        if type(data["schema"]) is int and 1 <= data["schema"] <= 10:
            old = data["company"]
            check("supply" not in old)
            hour = number(data["trip"]["hour"])
            start = hour + ((6 - hour) % 24 or 24)
            old["supply"] = {k: asdict(v) for k, v in lanes(start).items()}
        if type(data["schema"]) is int and 1 <= data["schema"] <= 9:
            check("duties" not in data["company"])
            data["company"]["duties"] = [{}, {}]
        if type(data["schema"]) is int and 1 <= data["schema"] <= 8:
            check("camp" not in data["company"])
            data["company"]["camp"] = None
        if type(data["schema"]) is int and 1 <= data["schema"] <= 6:
            old = data["company"]
            check("parcel_end" not in old)
            old["parcel_end"] = "paid" if old["paid"] else ""
        if type(data["schema"]) is int and 1 <= data["schema"] <= 7:
            old = data["company"]
            check("contracts" not in old)
            jobs = legacy(
                old.pop("deadline"),
                old.pop("paid"),
                old.pop("parcel_end"),
                "sashes" in data["patrols"]["defeated"],
            )
            old["contracts"] = {key: asdict(job) for key, job in jobs.items()}
        if type(data["schema"]) is int and 1 <= data["schema"] <= 4:
            old = data["company"]
            check("trade_revision" not in old)
            old["trade_revision"] = 0
            if data["schema"] == 4:
                data["schema"] = 5
        if type(data["schema"]) is int and data["schema"] == 1:
            old = data["company"]
            check(
                old.keys()
                == Company.__dataclass_fields__.keys()
                - {"recovering", "battles", "owners", "formation"}
            )
            old.update(recovering=[], battles=0)
            data["schema"] = 2
        if type(data["schema"]) is int and data["schema"] == 2:
            old = data["company"]
            check(old.keys() == Company.__dataclass_fields__.keys() - {"owners", "formation"})
            check(isinstance(old["hired"], list) and len(old["hired"]) <= len(CANDIDATES))
            old["owners"] = issue((*FOUNDERS, *old["hired"]))
            data["schema"] = 3
        if type(data["schema"]) is int and data["schema"] == 3:
            old = data["company"]
            check(old.keys() == Company.__dataclass_fields__.keys() - {"formation"})
            check(isinstance(old["hired"], list) and len(old["hired"]) <= len(CANDIDATES))
            old["formation"] = [*FOUNDERS, *old["hired"]]
            data["schema"] = 5
        if type(data["schema"]) is int and data["schema"] == 5:
            old = data["company"]
            for key in ("stalls", "cash"):
                check(isinstance(old[key], list) and len(old[key]) == 2)
            old["stalls"].append(dict.fromkeys(PRICES, TRADER_STOCK))
            old["cash"].append(TRADER_CASH)
            data["schema"] = 6
        if type(data["schema"]) is int and data["schema"] == 6:
            data["schema"] = 7
        if type(data["schema"]) is int and data["schema"] == 7:
            data["schema"] = 8
        if type(data["schema"]) is int and data["schema"] == 8:
            data["schema"] = 9
        if type(data["schema"]) is int and data["schema"] == 9:
            data["schema"] = 10
        if type(data["schema"]) is int and data["schema"] == 10:
            data["schema"] = 11
        if type(data["schema"]) is int and data["schema"] == 11:
            data["schema"] = 12
        if type(data["schema"]) is int and data["schema"] == 12:
            data["schema"] = 13
        if type(data["schema"]) is int and data["schema"] == 13:
            data["schema"] = 14
        if type(data["schema"]) is int and data["schema"] == 14:
            data["schema"] = 15
        if type(data["schema"]) is int and data["schema"] == 15:
            data["schema"] = 16
        if type(data["schema"]) is int and data["schema"] == 16:
            data["schema"] = 17
        if type(data["schema"]) is int and data["schema"] == 17:
            data["schema"] = 18
        if type(data["schema"]) is int and data["schema"] == 18:
            data["schema"] = 19
        if type(data["schema"]) is int and data["schema"] == 19:
            data["schema"] = 20
        if type(data["schema"]) is int and data["schema"] == 20:
            data["patrols"]["sightings"] = {}
            data["schema"] = 21
        if type(data["schema"]) is int and data["schema"] == 21:
            data["patrols"]["explored"] = []
            data["schema"] = 22
        if type(data["schema"]) is int and data["schema"] == 22:
            job = data["company"]["contracts"][SASH.key]
            if job["branch"] == "paid":
                check(isinstance(job["events"], list) and len(job["events"]) == 2)
                job["events"].insert(1, "target:unknown")
            data["schema"] = 23
        if type(data["schema"]) is int and data["schema"] == 23:
            jobs = data["company"]["contracts"]
            offer = asdict(Contract.offer(FERRY))
            check(jobs.get(FERRY.key, offer) == offer)
            jobs[FERRY.key] = offer
            data["schema"] = 24
        if type(data["schema"]) is int and data["schema"] == 24:
            jobs = data["company"]["contracts"]
            offer = asdict(Contract.offer(WEIGHTS))
            check(jobs.get(WEIGHTS.key, offer) == offer)
            jobs[WEIGHTS.key] = offer
            data["schema"] = 25
        if type(data["schema"]) is int and data["schema"] == 25:
            jobs = data["company"]["contracts"]
            for template in (FORD, SILK):
                offer = asdict(Contract.offer(template))
                check(jobs.get(template.key, offer) == offer)
                jobs[template.key] = offer
            data["schema"] = 26
        if type(data["schema"]) is int and data["schema"] == 26:
            jobs = data["company"]["contracts"]
            for template in (FORD, SILK):
                check(jobs[template.key]["branch"] != "abandoned")
            data["schema"] = 27
        if type(data["schema"]) is int and data["schema"] == 27:
            jobs = data["company"]["contracts"]
            offer = asdict(Contract.offer(PINES))
            check(jobs.get(PINES.key, offer) == offer)
            jobs[PINES.key] = offer
            data["schema"] = 28
        if type(data["schema"]) is int and data["schema"] == 28:
            jobs = data["company"]["contracts"]
            offer = asdict(Contract.offer(BELL))
            check(jobs.get(BELL.key, offer) == offer)
            jobs[BELL.key] = offer
            data["schema"] = 29
        if type(data["schema"]) is int and data["schema"] == 29:
            jobs = data["company"]["contracts"]
            offer = asdict(Contract.offer(RING))
            check(jobs.get(RING.key, offer) == offer)
            jobs[RING.key] = offer
            data["schema"] = 30
        if type(data["schema"]) is int and data["schema"] == 30:
            jobs = data["company"]["contracts"]
            offer = asdict(Contract.offer(GRAIN))
            check(jobs.get(GRAIN.key, offer) == offer)
            jobs[GRAIN.key] = offer
            data["schema"] = 31
        for key, expected in VERSION.items():
            value = data[key]
            if type(value) is not type(expected) or value != expected:
                raise Incompatible("Unsupported campaign version")
        t = data["trip"]
        check(t.keys() == Journey.__dataclass_fields__.keys())
        check(isinstance(t["stops"], list) and len(t["stops"]) <= len(TOWN_IDS))
        t["town"] = TOWN_IDS.index(t["town"])
        t["stops"] = tuple(TOWN_IDS.index(i) for i in t["stops"])
        trip = Journey(**t)
        number(trip.hour)
        number(trip.food, 36)
        number(trip.gold)
        number(trip.progress)
        check(type(trip.halt) is bool and type(data["free"]) is bool)
        waypoint = data["waypoint"]
        legs = {frozenset((a, b)): hours for a, b, hours, _ in ROADS}
        here = trip.town
        if not trip.stops:
            check(not trip.progress and not trip.halt and waypoint is None)
        for i, stop in enumerate(trip.stops):
            hours = legs[frozenset((here, stop))]
            if i == 0:
                check(trip.progress < hours)
                if waypoint is not None:
                    check(trip.progress < number(waypoint) < hours)
            here = stop
        m = data["march"]
        march = None
        if m is not None:
            check(not trip.stops and isinstance(m["path"], list) and len(m["path"]) <= 512)
            town = None if m["town"] is None else TOWN_IDS.index(m["town"])
            path = [point(q) for q in m["path"]]
            check(town is None or bool(path and path[-1] == XY[town]))
            march = March(point(m["pos"]), path, town, number(m["ticks"], TICKS - 1))
        p = data["patrols"]
        check(type(p["passed"]) is bool)
        check(isinstance(p["avoided"], list) and isinstance(p["defeated"], list))
        patrols = Patrols(
            defeated={GANG_IDS[i] for i in p["defeated"]},
            avoided={GANG_IDS[i] for i in p["avoided"]},
            contact=None if p["contact"] is None else GANG_IDS[p["contact"]],
            passed=p["passed"],
        )
        check(patrols.contact not in patrols.defeated)
        check(isinstance(p["explored"], list) and len(p["explored"]) <= MAP_CELLS)
        patrols.explored = {number(cell, MAP_CELLS - 1) for cell in p["explored"]}
        check(len(patrols.explored) == len(p["explored"]))
        check(isinstance(p["sightings"], dict))
        now = trip.hour * TICKS + (march.ticks if march else 0)
        for key, tick in p["sightings"].items():
            gang = GANG_IDS[key]
            check(gang not in patrols.defeated)
            patrols.sightings[gang] = number(tick, now)
        party = company(data["company"], trip.hour, GANG_IDS["sashes"] in patrols.defeated)
        if "guard" in party.bell.events and not party.bell.branch:
            check(party.camp is not None and trip.town == 4)
            check(party.camp["start"] == party.bell.accepted and all("Watch" in row for row in party.duties))
        if party.camp is not None:
            camp = party.camp
            check(camp.keys() == {"town", "start", "dawn"})
            start = number(camp["start"])
            hours = (6 - start) % 24 or 24
            check(
                hours >= 3
                and number(camp["town"]) == trip.town
                and number(camp["dawn"]) == start + hours
            )
            check(trip.hour == start + hours // 2 + 1 and trip.food >= party.meals()[0])
            check(not trip.stops and march is None and patrols.contact is None)
        return Snapshot(
            trip,
            march,
            party,
            patrols,
            TOWN_IDS.index(data["target"]),
            data["free"],
            waypoint,
        )
    except (KeyError, IndexError, TypeError, AttributeError, OverflowError, RecursionError) as exc:
        raise ValueError("Invalid campaign data") from exc
