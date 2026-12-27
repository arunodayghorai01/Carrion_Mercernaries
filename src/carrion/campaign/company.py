"""First Blackwater Vale hiring, parcel and market transactions."""

from copy import deepcopy
from dataclasses import dataclass, field

from carrion.campaign.contracts import (
    BELL,
    EVAC_FOOD,
    FERRY,
    FERRY_FARE,
    FERRY_HOURS,
    FORD,
    GRAIN,
    PINES,
    RANSOM,
    RING,
    ROLL,
    SASH,
    SILK,
    TRUCE_COST,
    TRUCE_HOURS,
    WAGON,
    WEIGHTS,
    Contract,
    lead,
    offers,
)
from carrion.campaign.supply import ORIGINS, TARGET, Lane, lanes
from carrion.campaign.travel import TOWNS, Journey, route
from carrion.combat.gear import DEFAULTS


@dataclass(frozen=True)
class Recruit:
    name: str
    kind: str
    fee: int
    wage: int
    story: str


# These IDs belong to the company for its lifetime, independent of combat slots.
FOUNDERS = {"founder-1": "Swordsman", "founder-2": "Spearman", "founder-3": "Archer"}

ROSTER_LIMIT = 5  # Provisional founding company, including reserves and wounded.

CANDIDATES = {
    "ines": Recruit("Ines Vale", "Spearman", 30, 4, "Former ferry guard"),
    "beric": Recruit("Beric Fenward", "Archer", 24, 6, "Former gamekeeper"),
}


def issue(keys: tuple[str, ...] = tuple(FOUNDERS)) -> dict[str, str]:
    return {
        f"{key}:{slot}": key
        for key in keys
        for slot, item in enumerate(
            DEFAULTS[FOUNDERS[key] if key in FOUNDERS else CANDIDATES[key].kind]
        )
        if item != "None"
    }


def item_name(item: str) -> str:
    key, slot = item.split(":")
    return DEFAULTS[FOUNDERS[key] if key in FOUNDERS else CANDIDATES[key].kind][int(slot)]


# Each town quotes its asking price and its offer for a single unit.
PRICES = {
    "Linen": ((5, 3), (9, 7)),
    "Herbs": ((3, 1), (5, 3)),
    "Iron": ((8, 6), (5, 3)),
    "Tools": ((12, 9), (7, 5)),
    "Bandages": ((6, 4), (7, 5)),
}


# Greyford at 08:00, Dunmere six hours later. One persistent merchant on both legs.
TRADER = 2
TRADER_CASH = 45
TRADER_STOCK = 3
TRADER_CAPACITY = 32
TRADER_START = 8
LEG_HOURS = 6


def trader_here(trip: Journey) -> bool:
    if not trip.stops or {trip.town, trip.stops[0]} != {0, 1} or not trip.progress:
        return False
    phase = (trip.hour - TRADER_START) % (2 * LEG_HOURS)
    position = trip.progress if trip.town == 0 else LEG_HOURS - trip.progress
    return position == abs(LEG_HOURS - phase)


def market_id(trip: Journey) -> int:
    if trader_here(trip):
        return TRADER
    return trip.town if not trip.stops and trip.town in (0, 1) else -1


def prices_at(item: str, market: int) -> tuple[int, int]:
    if market == TRADER:
        # Neither town can buy from or sell to the passing trader at a guaranteed profit.
        first, second = PRICES[item]
        return max(first[0], second[0]), min(first[1], second[1])
    return PRICES[item][market]


# Provisional pack units. A sealed parcel occupies one unit until delivered or returned.
CAPACITY = 20
# Separate food stores. Three bundles must sell for less than a provision order.
BUNDLE_SIZE = 6
BUNDLE_BUY = 4
BUNDLE_SELL = 2
BUNDLE_LIMIT = 12
TOWN_FOOD_TARGET = 6
DAWN_BUNDLES = 1
PATROL_DELAY_HOURS = 72
RESTITUTION_PER_POINT = 10
GUILD_LOSS = 1
MERCHANTS = ("dunmere-merchant", "greyford-merchant")
RELIEF_LOAD = 2
STANDING_DISCOUNT = 1
PASS_COST = 3
PURSUIT_HOURS = 2
RIVAL_START = 222
SIEGE_HOURS = 24
OCCUPATION_HOURS = 48
REPORTS = (
    "",
    "Rivals contest the Greyford road.",
    "Rivals hold Greyford. Linen delayed.",
    "Greyford council restored. Siege lifted.",
    "Relief arrived. Rivals left Greyford.",
)
TOWN_IDS = ("dunmere", "greyford", "highwatch", "eastbank", "saltwick", "ashmill")
RULERS = {"local": "Town council", "rival": "Rival company"}
WEIGHT = {"Linen": 1, "Herbs": 1, "Iron": 3, "Tools": 2, "Bandages": 1}


@dataclass(frozen=True)
class Quote:
    town: int
    hour: int
    revision: int
    purse: int
    cash: int
    load: int
    goods: tuple[tuple[str, int, int, int, int], ...]
    provisions: tuple[int, int, int, int]


DUTIES = {
    "Watch": "Stand guard / Safe in town",
    "Cook": "Use one herb bundle to save a ration",
    "Craft": "Turn one linen bundle into bandages",
    "Medic": "Use one bandage to treat one soldier",
    "Repair": "Inspection only / No persistent wear",
}


@dataclass
class Company:
    hired: list[str] = field(default_factory=list)
    cargo: dict[str, int] = field(default_factory=lambda: dict.fromkeys(PRICES, 0))
    stalls: list[dict[str, int]] = field(
        default_factory=lambda: (
            [dict.fromkeys(PRICES, 8) for _ in range(2)] + [dict.fromkeys(PRICES, TRADER_STOCK)]
        )
    )
    cash: list[int] = field(default_factory=lambda: [100, 100, TRADER_CASH])
    contracts: dict[str, Contract] = field(default_factory=offers)
    next_pay: int = 30
    arrears: int = 0
    recovering: list[str] = field(default_factory=list)
    battles: int = 0
    owners: dict[str, str] = field(default_factory=issue)
    formation: list[str] = field(default_factory=lambda: list(FOUNDERS))
    trade_revision: int = 0
    rival_start: int = RIVAL_START
    rival_phase: int = 0
    passage: dict[str, str] = field(default_factory=dict)
    residents: dict[str, int] = field(default_factory=lambda: dict.fromkeys(MERCHANTS, 0))
    relief_stock: int = 0
    ration_lots: list[int] = field(default_factory=lambda: [TOWN_FOOD_TARGET, TOWN_FOOD_TARGET, 3])
    control: dict[str, list] = field(default_factory=dict)
    rescues: dict[str, int] = field(default_factory=dict)
    missed_pay: dict[str, int] = field(default_factory=dict)
    care: dict[str, list] = field(default_factory=dict)
    standing: list[int] = field(default_factory=lambda: [0] * len(TOWNS))
    reputation: dict[str, int] = field(default_factory=dict)
    heat: list[int] = field(default_factory=lambda: [0] * len(TOWNS))
    supply: dict[str, Lane] = field(default_factory=lanes)
    camp: dict[str, int] | None = None
    duties: list[dict[str, str]] = field(default_factory=lambda: [{}, {}])

    @property
    def roll(self) -> Contract:
        return self.contracts[ROLL.key]

    @property
    def bounty(self) -> Contract:
        return self.contracts[SASH.key]

    @property
    def deadline(self) -> int | None:
        return self.roll.deadline if self.roll.branch in ("", "paid") else None

    @property
    def paid(self) -> bool:
        return self.roll.branch == "paid"

    @property
    def parcel_end(self) -> str:
        return self.roll.branch

    @property
    def escort(self) -> Contract:
        return self.contracts[WAGON.key]

    def guarding(self, trip: Journey) -> bool:
        job = self.escort
        return bool(
            job.accepted is not None and not job.branch and "arrived" not in job.events
            and trip.town == 1 and trip.stops and trip.stops[0] == 2
        )

    def escort_action(self, trip: Journey, action: str) -> str:
        job = self.escort
        if trip.stops or job.branch:
            return "Unavailable"
        if trip.town == 1 and "arrived" not in job.events:
            if action == "accept" and job.accept(trip.hour):
                return "Take the Highwatch road from Greyford."
            if action == "close":
                end = "refused" if job.accepted is None else "abandoned"
                job.close(end, job.id + ":" + end)
                return "Escort " + end
        if (
            trip.town == 2
            and "arrived" in job.events
            and action == "deliver"
            and job.close("paid", job.id + ":paid")
        ):
            trip.gold += job.escort_fee
            return f"Charcoal delivered / +{job.escort_fee} crowns"
        return "Unavailable"

    @property
    def ferry(self) -> Contract:
        return self.contracts[FERRY.key]

    def ferry_block(self, trip: Journey) -> str:
        if self.ferry.branch != "paid" or trip.town != 3 or trip.stops or self.camp:
            return "Ferry unavailable."
        if self.heat[3] or self.heat[1]:
            return "Clear Eastbank and Greyford warrants."
        if trip.food < FERRY_HOURS or trip.gold < FERRY_FARE:
            return "Need more crowns or food."
        return ""

    def cross_river(self, trip: Journey) -> bool:
        if self.ferry_block(trip):
            return False
        trip.gold -= FERRY_FARE
        trip.food -= FERRY_HOURS
        trip.hour += FERRY_HOURS
        trip.town = 1
        self.settle(trip)
        return True

    def rescue_action(self, trip: Journey, action: str, *, cleared: bool) -> str:
        job = self.ferry
        if trip.stops or job.branch or self.camp is not None:
            return "Unavailable"
        if TOWN_IDS[trip.town] == job.issuer:
            if job.rescue:
                if action == "return" and job.close("paid", job.id + ":paid"):
                    trip.gold += FERRY.reward
                    return f"Ferry restored / +{FERRY.reward} crowns"
            elif action == "accept" and job.accept(trip.hour):
                return "Find the ferryman in Saltwick."
            elif action == "close":
                ending = "refused" if job.accepted is None else "abandoned"
                job.close(ending, job.id + ":" + ending)
                return "Rescue " + ending
        if (
            TOWN_IDS[trip.town] == job.target and job.accepted is not None
            and not job.rescue and action in ("extract", "ransom")
        ):
            if action == "extract":
                if not cleared:
                    return "The Red Sashes still hold the road."
                job.events.append("extracted")
            else:
                if cleared:
                    return "Road clear. Extract without payment."
                if trip.gold < RANSOM:
                    return "Not enough crowns for ransom."
                trip.gold -= RANSOM
                job.events.append("ransomed")
            return "Bring the ferryman back to Eastbank."
        return "Unavailable"

    def bounty_action(self, trip: Journey, action: str) -> str:
        job = self.bounty
        if trip.stops or trip.town != 3 or job.branch:
            return "Unavailable"
        if action == "accept" and job.accept(trip.hour):
            return "Bounty accepted"
        if action == "refuse" and job.accepted is None:
            job.close("refused", job.id + ":refused")
            return "Bounty refused"
        if action == "abandon" and job.accepted is not None:
            job.close("abandoned", job.id + ":abandoned")
            return "Bounty abandoned"
        return "Unavailable"

    @property
    def reserves(self) -> tuple[str, ...]:
        return tuple(key for key in self.members if key not in self.formation)

    def assign(self, key: str, slot: int | None) -> str:
        if key not in self.members:
            raise ValueError("Unknown soldier")
        order = self.formation
        if slot is None:
            if key in order:
                if len(order) == 1 or self.available == (key,):
                    return "Keep one soldier in the field"
                order.remove(key)
                return "Moved to reserves"
            if len(order) >= 8:
                return "Formation full"
            order.append(key)
            return "Added to formation"
        if type(slot) is not int or not 0 <= slot < len(order):
            raise ValueError("Invalid formation slot")
        if key in order:
            order[order.index(key)] = order[slot]
        elif key in self.recovering and self.available == (order[slot],):
            return "Keep one ready soldier in the field"
        order[slot] = key
        return "Formation updated"

    @property
    def members(self) -> tuple[str, ...]:
        return (*FOUNDERS, *self.hired)

    def kit(self, key: str) -> tuple[str, str, str]:
        slots = ["None", "None", "None"]
        for item, owner in self.owners.items():
            if owner == key:
                slots[int(item[-1])] = item_name(item)
        return slots[0], slots[1], slots[2]

    def validate_gear(self) -> None:
        if not isinstance(self.owners, dict) or self.owners.keys() != issue(self.members).keys():
            raise ValueError("Missing or unknown equipment")
        occupied = set()
        for item, owner in self.owners.items():
            if owner == "stash" and item.endswith(":2"):
                continue
            slot = (owner, item[-1])
            if owner not in self.members or slot in occupied:
                raise ValueError("Invalid equipment owner")
            occupied.add(slot)
        for key in self.members:
            weapon, _, shield = self.kit(key)
            if weapon in ("Claymore", "Bow") and shield != "None":
                raise ValueError("Two hands required")

    def equip(self, key: str, item: str) -> str:
        if key not in self.members or item not in self.owners:
            raise ValueError("Unknown soldier or item")
        owner = self.owners[item]
        if item.endswith(":2") and owner == key:
            self.owners[item] = "stash"
            return "Shield stowed"
        if item.endswith(":2") and self.kit(key)[0] in ("Claymore", "Bow"):
            return "Two hands required"
        for other, current in self.owners.items():
            if current == key and other[-1] == item[-1]:
                self.owners[other] = owner
        self.owners[item] = key
        note = "Equipment updated"
        for shield, soldier in self.owners.items():
            if (
                shield.endswith(":2")
                and soldier != "stash"
                and self.kit(soldier)[0] in ("Claymore", "Bow")
            ):
                self.owners[shield] = "stash"
                note = "Two hands required / Shield stowed"
        return note

    @property
    def available(self) -> tuple[str, ...]:
        return tuple(key for key in self.formation if key not in self.recovering)

    @property
    def wages(self) -> int:
        return sum(CANDIDATES[k].wage for k in self.hired)

    def report_theft(self, trip: Journey, witness: str | None) -> bool:
        if trip.stops or not witness or not 0 <= trip.town < len(TOWNS):
            return False
        self.standing[trip.town] -= 1
        self.heat[trip.town] += 1
        return True

    def take_herbs(self, trip: Journey, quote: Quote | None) -> str:
        town = market_id(trip)
        if town not in (0, 1) or self.heat[town] or quote != self.quote(trip):
            return "Offer expired"
        if not self.stalls[town]["Herbs"]:
            return "No herbs left"
        if self.load + WEIGHT["Herbs"] > CAPACITY:
            return "Pack full"
        self.stalls[town]["Herbs"] -= 1
        self.cargo["Herbs"] += 1
        self.trade_revision += 1
        self.report_theft(trip, "guild merchant")
        self.reputation["guild"] = self.reputation.get("guild", 0) - GUILD_LOSS
        return "Merchant reported theft. Local warrant issued."

    def restitution(self, trip: Journey) -> int:
        if trip.stops or not 0 <= trip.town < len(TOWNS):
            return 0
        return self.heat[trip.town] * RESTITUTION_PER_POINT

    def pay_restitution(self, trip: Journey, quoted: int) -> bool:
        due = self.restitution(trip)
        if not due or quoted != due or trip.gold < due:
            return False
        trip.gold -= due
        self.passage.pop(TOWN_IDS[trip.town], None)
        self.heat[trip.town] = 0
        return True

    def buy_pass(self, trip: Journey) -> bool:
        if not self.restitution(trip) or trip.gold < PASS_COST:
            return False
        town = TOWN_IDS[trip.town]
        if town in self.passage:
            return False
        self.passage[town] = "permit"
        trip.gold -= PASS_COST
        return True

    def pursue(self, trip: Journey) -> str:
        town = TOWN_IDS[trip.town]
        if not self.heat[trip.town] or town in self.passage:
            return ""
        self.passage[town] = "pursued"
        trip.hour += PURSUIT_HOURS
        return f"Evaded town guards   /   +{PURSUIT_HOURS}h"

    def advance_rivals(self, hour: int) -> None:
        capture = self.rival_start + SIEGE_HOURS
        relief = capture + OCCUPATION_HOURS
        if self.rival_phase == 0 and hour >= self.rival_start:
            lane = self.supply["Linen"]
            lane.advance(self.rival_start - 1, self.stalls, "Linen")
            lane.closed_until = max(lane.closed_until, capture)
            self.rival_phase = 1
        if self.rival_phase == 1 and hour >= capture:
            if self.relief_stock >= RELIEF_LOAD and self.ruler(1) == "local":
                self.rival_phase = 4
                self.standing[1] += 1
                self.reputation["guild"] = self.reputation.get("guild", 0) + 1
                self.trade_revision += 1
                return
            lane = self.supply["Linen"]
            lane.closed_until = max(lane.closed_until, relief)
        for phase, at, ruler in ((1, capture, "rival"), (2, relief, "local")):
            if self.rival_phase == phase and hour >= at:
                revision = self.control.get("greyford", [0])[0]
                self.transfer_control("greyford", ruler, revision + 1)
                self.rival_phase += 1

    def disrupt_imports(self, hour: int, endpoints: tuple[int, int]) -> None:
        self.advance_rivals(hour)
        for item, lane in self.supply.items():
            if 1 - ORIGINS[item] in endpoints:
                lane.advance(hour - 1, self.stalls, item)
                lane.closed_until = max(lane.closed_until, hour + PATROL_DELAY_HOURS)

    @property
    def grain(self) -> Contract:
        return self.contracts[GRAIN.key]

    def grain_action(self, trip: Journey, action: str, quote: Quote | None = None) -> str:
        job = self.grain
        if job.branch or self.camp or trip.stops or self.rival_phase not in (1, 2):
            return "No active siege."
        if action == "accept" and trip.town == 0 and job.accept(trip.hour):
            return "Bring a ration bundle to Greyford."
        if job.accepted is None:
            return "Unavailable"
        if action == "abandoned" and trip.town == 0:
            message = "Closed. Keep your provisions."
        else:
            if trip.town != 1 or quote != self.quote(trip):
                return "Terms changed. Review the offer."
            if trip.food < BUNDLE_SIZE:
                return "Need a full ration bundle."
            if action == "town":
                if self.ration_lots[1] >= BUNDLE_LIMIT:
                    return "Town stores full."
                self.ration_lots[1] += 1
                self.standing[1] += 1
                message = "Residents received one bundle."
            elif action == "occupiers" and self.rival_phase == 2 and self.ruler(1) == "rival":
                if self.cash[1] < GRAIN.reward:
                    return "Insufficient occupation funds."
                self.cash[1] -= GRAIN.reward
                trip.gold += GRAIN.reward
                job.escrow = 1
                self.standing[1] -= 1
                message = "One bundle sold to the occupiers."
            else:
                return "Unavailable"
            trip.food -= BUNDLE_SIZE
            self.trade_revision += 1
        job.progress = trip.hour
        job.close(action, job.id + ":" + action)
        return message

    @property
    def ring(self) -> Contract:
        return self.contracts[RING.key]

    def seal_action(self, trip: Journey, action: str) -> bool:
        job = self.ring
        if trip.stops or self.camp or job.branch:
            return False
        if action == "accept":
            return trip.town == 2 and job.accept(trip.hour)
        if job.accepted is None:
            return False
        recovered = "recovered" in job.events
        if action == "search":
            if trip.town != 3 or recovered or self.load >= CAPACITY:
                return False
            job.events.append("recovered")
            self.trade_revision += 1
            return True
        if trip.town != 2:
            return False
        if action == "abandoned" and not recovered:
            return job.close(action, job.id + ":" + action)
        if not recovered or action not in ("return", "evidence"):
            return False
        job.close(action, job.id + ":" + action)
        self.trade_revision += 1
        if action == "return":
            trip.gold += RING.reward
        else:
            self.standing[2] += 1
        return True

    @property
    def bell(self) -> Contract:
        return self.contracts[BELL.key]

    def _close_bell(self, trip: Journey, outcome: str) -> None:
        self.bell.progress = self.bell.deadline + 1 if outcome == 'expired' else trip.hour
        self.bell.close(outcome, self.bell.id + ":" + outcome)
        if outcome in ("held", "escorted"):
            trip.gold += BELL.reward
            self.standing[4] += 1

    def bell_action(self, trip: Journey, action: str) -> str:
        job = self.bell
        if self.camp or trip.stops or job.branch:
            return "Unavailable"
        if job.accepted is not None:
            if trip.hour > job.deadline:
                self._close_bell(trip, "expired")
                return "Missed dawn. No payment."
            if action == "arrive" and trip.town == 5 and "evacuate" in job.events:
                self._close_bell(trip, "escorted")
                return "Residents escorted to Ashmill."
            if action == "abandon" and trip.town == 4:
                self._close_bell(trip, "abandoned")
                return "Escort closed without payment."
            return "Unavailable"
        if trip.town != 4 or action not in ("guard", "evacuate"):
            return "Unavailable"
        start = trip.hour
        if action == "guard":
            if not all("Watch" in row for row in self.duties):
                return "Assign a guard on both camp watches."
            message = self.start_watch(trip)
            if self.camp is None:
                return message
        else:
            duration = route(4, 5)[0]
            if ((6 - trip.hour) % 24 or 24) < duration:
                return "Too late to reach Ashmill by dawn."
            if trip.food < duration + EVAC_FOOD:
                return "Need journey and resident supplies."
            trip.food -= EVAC_FOOD
            message = "Take residents to Ashmill by dawn."
        job.accept(start)
        job.events.append(action)
        return message

    def settle(self, trip: Journey) -> None:
        """Dawn payroll never consumes money already committed to a road toll."""
        if self.bell.deadline is not None and not self.bell.branch and trip.hour > self.bell.deadline:
            self._close_bell(trip, "expired")
        self.advance_rivals(trip.hour)
        if self.rival_phase in (3, 4) and self.grain.accepted is not None and not self.grain.branch:
            self.grain.progress = self.rival_start + SIEGE_HOURS
            if self.rival_phase == 3:
                self.grain.progress += OCCUPATION_HOURS
            self.grain.close("expired", self.grain.id + ":expired")
        for item, lane in self.supply.items():
            lane.advance(trip.hour, self.stalls, item)
        if trip.hour >= self.next_pay:
            days = 1 + (trip.hour - self.next_pay) // 24
            # Process each outstanding dawn once, even when the party owes no wages.
            for town in (0, 1):
                missing = max(0, TOWN_FOOD_TARGET - self.ration_lots[town])
                self.ration_lots[town] += min(missing, DAWN_BUNDLES * days)
            self.next_pay += days * 24
            self.arrears += days * self.wages
        if not trip.stops and self.arrears:
            amount = min(self.arrears, trip.gold)
            trip.gold -= amount
            self.arrears -= amount
            if self.arrears:
                for key in self.hired:
                    self.missed_pay.setdefault(key, max(0, self.next_pay - 24))

    @property
    def openings(self) -> int:
        return max(0, ROSTER_LIMIT - len(FOUNDERS) - len(self.hired))

    @property
    def hiring_pool(self) -> tuple[str, ...]:
        return tuple(key for key in CANDIDATES if key not in self.hired)

    def hire(self, trip: Journey, key: str) -> str:
        if trip.stops or trip.town != 0 or key not in CANDIDATES or key in self.hired:
            return "Recruit unavailable"
        if not self.openings:
            return "Roster full"
        recruit = CANDIDATES[key]
        if trip.gold < recruit.fee:
            return "Not enough crowns"
        trip.gold -= recruit.fee
        self.hired.append(key)
        if len(self.formation) < 8:
            self.formation.append(key)
        self.owners.update(issue((key,)))
        return recruit.name + " joined the company"

    @property
    def load(self) -> int:
        parcel = int(self.deadline is not None and not self.paid)
        silk = self.contracts[SILK.key]
        parcel += int("recovered" in self.ring.events and not self.ring.branch)
        parcel += int(silk.accepted is not None and not silk.branch)
        return parcel + sum(self.cargo[key] * weight for key, weight in WEIGHT.items())

    def shortage(self, item: str, town: int) -> int:
        if item not in ORIGINS or town != 1 - ORIGINS[item]:
            return 0
        return max(0, TARGET // 2 - self.stalls[town][item])

    def discount(self, town: int) -> int:
        if town not in (0, 1) or self.heat[town] or self.standing[town] <= 0:
            return 0
        return STANDING_DISCOUNT if self.reputation.get("guild", 0) > 0 else 0

    def price(self, item: str, town: int) -> tuple[int, int]:
        ask, bid = prices_at(item, town)
        missing = self.shortage(item, town)
        # Never offer more than the lowest same-shop ask minus one crown.
        minimum = max(bid + 1, ask - self.discount(town))
        return minimum + min(missing, ask // 2), min(minimum - 1, bid + missing)

    def quote(self, trip: Journey) -> Quote:
        town = market_id(trip)
        if town < 0:
            raise ValueError("Market unavailable")
        return Quote(
            town,
            trip.hour,
            self.trade_revision,
            trip.gold,
            self.cash[town],
            self.load,
            tuple((k, *self.price(k, town), self.stalls[town][k], self.cargo[k]) for k in PRICES),
            (trip.food, self.ration_lots[town], BUNDLE_BUY, BUNDLE_SELL),
        )

    def ration_preview(
        self, trip: Journey, *, buy: bool, quote: Quote
    ) -> tuple[int, int, int] | str:
        """Return resulting store lots, food and signed cost, or the rejection."""
        town = market_id(trip)
        if town < 0 or quote != self.quote(trip):
            return "Quote expired. Review the new prices."
        if type(buy) is not bool:
            return "Invalid trade"
        delta = 1 if buy else -1
        total = BUNDLE_BUY if buy else -BUNDLE_SELL
        stock = self.ration_lots[town] - delta
        food = trip.food + delta * BUNDLE_SIZE
        if not 0 <= stock <= BUNDLE_LIMIT:
            return "No bundles left" if buy else "Merchant food stores full"
        if not 0 <= food <= 36:
            return "Not enough food storage" if buy else "Not enough rations"
        if trip.gold < total or self.cash[town] + total < 0:
            return "Not enough crowns" if buy else "Merchant lacks crowns"
        return stock, food, total

    def ration_trade(self, trip: Journey, *, buy: bool, quote: Quote) -> str:
        result = self.ration_preview(trip, buy=buy, quote=quote)
        if isinstance(result, str):
            return result
        stock, food, total = result
        town = quote.town
        self.ration_lots[town] = stock
        trip.food = food
        self.cash[town] += total
        trip.gold -= total
        if town != TRADER:
            self.residents[MERCHANTS[town]] += 1
        self.trade_revision += 1
        return f"Trade complete   /   {-total:+d} crowns"

    def limits(self, trip: Journey, item: str) -> tuple[int, int]:
        town = market_id(trip)
        if town < 0:
            return 0, 0
        ask, bid = self.price(item, town)
        sell = min(self.cargo[item], self.cash[town] // bid)
        if town == TRADER:
            sell = min(sell, self.trader_room // WEIGHT[item])
        room = max(0, CAPACITY - self.load) // WEIGHT[item]
        return (
            min(room, self.stalls[town][item], trip.gold // ask),
            sell,
        )

    @property
    def trader_room(self) -> int:
        return TRADER_CAPACITY - sum(WEIGHT[k] * n for k, n in self.stalls[TRADER].items())

    def cart_total(
        self, trip: Journey, cart: dict[str, int], *, buy: bool, quote: Quote
    ) -> int | str:
        """Return signed cost or a rejection without changing either inventory."""
        town = market_id(trip)
        if town < 0 or quote != self.quote(trip):
            return "Quote expired. Review the new prices."
        if (
            type(buy) is not bool
            or not cart
            or any(k not in PRICES or type(n) is not int or n <= 0 for k, n in cart.items())
        ):
            return "Invalid trade"
        stock = self.stalls[town]
        source = stock if buy else self.cargo
        if any(source[k] < n for k, n in cart.items()):
            return "Not enough stock" if buy else "Not enough goods to sell"
        if buy and self.load + sum(WEIGHT[k] * n for k, n in cart.items()) > CAPACITY:
            return "Pack capacity exceeded"
        if (
            not buy
            and town == TRADER
            and sum(WEIGHT[k] * n for k, n in cart.items()) > self.trader_room
        ):
            return "Trader has no room"
        total = 0
        for k, n in cart.items():
            ask, bid = self.price(k, town)
            if not 0 < bid < ask:
                return "Invalid spread"
            total += n * (ask if buy else -bid)
        if trip.gold < total or self.cash[town] + total < 0:
            return "Not enough crowns" if buy else "Merchant lacks crowns"
        return total

    def checkout(self, trip: Journey, cart: dict[str, int], *, buy: bool, quote: Quote) -> str:
        total = self.cart_total(trip, cart, buy=buy, quote=quote)
        if isinstance(total, str):
            return total
        town = market_id(trip)
        stock = self.stalls[town]
        for k, n in cart.items():
            change = n if buy else -n
            stock[k] -= change
            self.cargo[k] += change
            if town != TRADER and k in self.supply:
                if buy:
                    self.supply[k].sold_to_company += n
                else:
                    self.supply[k].bought_from_company += n
        if town in (0, 1):
            self.residents[MERCHANTS[town]] += 1
            if town == 1 and self.rival_phase == 1:
                n = cart.get("Linen", 0)
                self.relief_stock += -n if buy else n
        trip.gold -= total
        self.cash[town] += total
        self.trade_revision += 1
        return f"Trade complete   /   {-total:+d} crowns"

    def trade(
        self, trip: Journey, item: str, quantity: int, *, buy: bool, quote: Quote | None = None
    ) -> str:
        if market_id(trip) < 0:
            return "Invalid trade"
        return self.checkout(
            trip, {item: quantity}, buy=buy, quote=self.quote(trip) if quote is None else quote
        )

    @property
    def investigation(self) -> Contract:
        return self.contracts[WEIGHTS.key]

    def investigate(self, trip: Journey, action: str) -> bool:
        job = self.investigation
        source = lead(self.roll, trip.hour)
        if not source or trip.town != 1 or trip.stops or self.camp or job.branch:
            return False
        if action == "start" and job.accept(trip.hour):
            job.events.append(source)
            return True
        if job.accepted is None:
            return False
        last = job.events[-1]
        if (last, action) in ((source, "supplier"), ("supplier", "buyer")):
            job.events.append(action)
            return True
        if last != "buyer" or action not in ("expose", "bribe"):
            return False
        job.events.append(action)
        job.close("resolved", job.id + ":resolved")
        if action == "bribe":
            trip.gold += WEIGHTS.reward
            self.standing[1] -= 1
            self.trade_revision += 1
        return True

    @property
    def contact_job(self) -> Contract | None:
        if not self.investigation.branch:
            return None
        key = FORD.key if "expose" in self.investigation.events else SILK.key
        return self.contracts[key]

    def contact_action(self, trip: Journey, action: str) -> bool:
        job = self.contact_job
        if not job or job.branch or trip.stops or self.camp:
            return False
        ford = job.template == FORD.key
        if action == "accept":
            if trip.town != 1 or (not ford and self.load >= CAPACITY):
                return False
            return job.accept(trip.hour)
        if job.accepted is None:
            return False
        if action == "abandon" and trip.town == 1:
            job.progress = trip.hour
            self.trade_revision += 1
            return job.close("abandoned", job.id + ":abandoned")
        if trip.town != (1 if ford else 3):
            return False
        if ford and action == "guild":
            self.reputation["guild"] = self.reputation.get("guild", 0) + 1
        elif ford and action == "truce" and trip.gold >= TRUCE_COST:
            trip.gold -= TRUCE_COST
        elif not ford and action == "smuggle":
            trip.gold += SILK.reward
            self.report_theft(trip, "customs")
            self.passage.pop(TOWN_IDS[3], None)
        elif ford or action != "confess":
            return False
        job.progress = trip.hour
        self.trade_revision += 1
        return job.close(action, job.id + ":" + action)

    def bridge_rebate(self, trip: Journey) -> int:
        if trip.progress or not trip.stops or {trip.town, trip.stops[0]} != {1, 3}:
            return 0
        job = self.contracts[FORD.key]
        if job.branch == "guild":
            return FORD.reward
        if job.branch == "truce" and trip.hour < job.progress + TRUCE_HOURS:
            return route(1, 3)[1]
        return 0

    @property
    def survey(self) -> Contract:
        return self.contracts[PINES.key]

    def survey_action(self, trip: Journey, action: str) -> bool:
        job = self.survey
        if trip.town != 5 or trip.stops or self.camp or job.branch:
            return False
        if action == "accept":
            return job.accept(trip.hour)
        if job.accepted is None:
            return False
        if action != "abandon" and ("surveyed" not in job.events or action not in ("sell", "share")):
            return False
        if not job.close(action, job.id + ":" + action):
            return False
        if action == "sell":
            trip.gold += PINES.reward
        elif action == "share":
            self.standing[5] += 1
        return True

    def journal(self, trip: Journey) -> str:
        if self.parcel_end:
            return {
                "paid": "Delivered / 24 crowns received",
                "refused": "Refused / No fee",
                "abandoned": "Abandoned / Parcel returned without fee",
                "returned": "Expired / Parcel returned without fee",
            }[self.parcel_end]
        if self.deadline is None:
            return f"Collect in Dunmere / Deliver within {ROLL.hours}h"
        if trip.hour > self.deadline:
            return "Expired / Return to Dunmere without fee"
        day, hour = divmod(self.deadline, 24)
        remaining = self.deadline - trip.hour
        status = f"{remaining}h left" if remaining else "Final hour"
        return f"{status} / Due day {day + 1} at {hour:02}:00"

    def decline(self, trip: Journey) -> str:
        if trip.stops or trip.town != 0 or self.parcel_end:
            return "Unavailable"
        if self.deadline is not None and trip.hour > self.deadline:
            return "Return the overdue parcel"
        outcome = "refused" if self.deadline is None else "abandoned"
        self.roll.close(outcome, self.roll.id + ":" + outcome)
        return self.journal(trip)

    def ruler(self, town: int) -> str:
        return self.control.get(TOWN_IDS[town], [0, "local"])[1]

    def transfer_control(self, town_id: str, ruler: str, revision: int) -> bool:
        if town_id not in TOWN_IDS or ruler not in RULERS or type(revision) is not int:
            return False
        previous, current = self.control.get(town_id, [0, "local"])
        if revision != previous + 1 or current == ruler:
            return False
        self.control[town_id] = [revision, ruler]
        self.trade_revision += 1
        return True

    def parcel(self, trip: Journey) -> str:
        if trip.stops or self.parcel_end or self.paid:
            return "No outstanding payment"
        if self.deadline is None and trip.town == 0:
            if self.load >= CAPACITY:
                return "Make room for the sealed parcel"
            self.roll.accept(trip.hour)
            return f"Parcel collected. Reach Greyford in {ROLL.hours} hours."
        if self.deadline is not None:
            if trip.hour > self.deadline:
                if trip.town == 0:
                    self.roll.close("returned", self.roll.id + ":returned")
                    return "Parcel returned without payment"
                return "Too late. Return the parcel to Dunmere."
            if trip.town == 1 and self.roll.stage(trip.hour, "greyford") == "ready":
                if self.roll.close("paid", self.roll.id + ":paid"):
                    trip.gold += ROLL.reward
                return f"Parcel delivered   /   {RULERS[self.ruler(1)]} paid 24"
        return "Collect in Dunmere, deliver in Greyford"

    def check_duties(self, plan: list[dict[str, str]]) -> None:
        if not isinstance(plan, list) or len(plan) != 2:
            raise ValueError("Expected two watches")
        for roles in plan:
            if not isinstance(roles, dict) or not roles.keys() <= DUTIES.keys():
                raise ValueError("Unknown duty")
            if any(
                type(key) is not str or key not in self.members or key in self.recovering
                for key in roles.values()
            ):
                raise ValueError("Soldier absent or injured")
            if len(set(roles.values())) != len(roles):
                raise ValueError("Already assigned this watch")

    def plan_watch(self, index: int, role: str, soldier: str | None) -> None:
        if type(index) is not int or index not in (0, 1) or role not in DUTIES:
            raise ValueError("Invalid watch or duty")
        if self.camp is not None:
            raise ValueError("Watch already underway")
        plan = [row.copy() for row in self.duties]
        if soldier is None:
            plan[index].pop(role, None)
        else:
            plan[index][role] = soldier
        self.check_duties(plan)
        self.duties = plan

    def meals(self) -> tuple[int, int]:
        """Count only unfinished watches. A cook can substitute one bundle per meal."""
        remaining = self.duties[1:] if self.camp is not None else self.duties
        herbs = min(self.cargo["Herbs"], sum("Cook" in roles for roles in remaining))
        return len(remaining) - herbs, herbs

    def watch_stock(self, trip: Journey, index: int) -> tuple[int, int, int]:
        """Project supplies at watch start without committing work or memories."""
        if index not in (0, 1):
            raise ValueError("Invalid watch")
        stock = self.cargo
        if index == 1 and self.camp is None:
            preview = deepcopy(self)
            preview._complete_watch(deepcopy(trip), 0, trip.hour)
            stock = preview.cargo
        return stock["Herbs"], stock["Linen"], stock["Bandages"]

    def _complete_watch(self, trip: Journey, index: int, completed: int) -> None:
        roles = self.duties[index]
        # Use only stock present at the start of this watch.
        if "Cook" in roles and self.cargo["Herbs"]:
            self.cargo["Herbs"] -= 1
        else:
            trip.food -= 1
        if "Medic" in roles and self.cargo["Bandages"] and self.recovering:
            self.cargo["Bandages"] -= 1
            patient = self.recovering.pop(0)
            pair = patient + ":" + roles["Medic"]
            self.care.setdefault(pair, [completed, False])
        if "Craft" in roles and self.cargo["Linen"]:
            self.cargo["Linen"] -= 1
            self.cargo["Bandages"] += 1

    def loyalty(self, patient: str) -> int:
        prefix = patient + ":"
        favors = sum(done for pair, (_, done) in self.care.items() if pair.startswith(prefix))
        rescues = sum(pair.startswith(prefix) for pair in self.rescues)
        unpaid = bool(self.arrears and patient in self.missed_pay)
        return favors + rescues - unpaid

    def pending_favor(self, patient: str) -> str:
        return next(
            (k for k in sorted(self.care) if k.startswith(patient + ":") and not self.care[k][1]),
            "",
        )

    def repay_care(self, pair: str) -> bool:
        if pair not in self.care or self.care[pair][1] or not self.cargo["Bandages"]:
            return False
        self.cargo["Bandages"] -= 1
        self.care[pair][1] = True
        return True

    def undo_favor(self, pair: str) -> bool:
        if pair not in self.care or not self.care[pair][1]:
            return False
        if self.load + WEIGHT["Bandages"] > CAPACITY:
            return False
        self.care[pair][1] = False
        self.cargo["Bandages"] += 1
        return True

    def dawn_payroll(self, trip: Journey) -> int:
        dawn = trip.hour + ((6 - trip.hour) % 24 or 24)
        return self.payroll_at(dawn)

    def payroll_at(self, hour: int) -> int:
        paydays = max(0, 1 + (hour - self.next_pay) // 24)
        return self.arrears + paydays * self.wages

    def shortfall(self, trip: Journey) -> int:
        return max(0, self.dawn_payroll(trip) - trip.gold)

    def start_watch(self, trip: Journey) -> str:
        """Complete one watch and stop an hour into the next, before dawn."""
        hours = (6 - trip.hour) % 24 or 24
        if self.camp is not None or trip.stops or trip.food < self.meals()[0] or hours < 3:
            return "Need three hours and supplies for both watches"
        self.check_duties(self.duties)
        self.camp = {"town": trip.town, "start": trip.hour, "dawn": trip.hour + hours}
        trip.hour += hours // 2 + 1
        self._complete_watch(trip, 0, trip.hour - 1)
        if self.shortfall(trip):
            return "Pay dispute. Press T to review wages."
        return "Second watch paused. Press T to resume or leave."

    def end_watch(self, trip: Journey, *, leave: bool) -> str:
        if self.camp is None or trip.stops or trip.town != self.camp["town"]:
            return "No watch to resume"
        defending = "guard" in self.bell.events and not self.bell.branch
        if leave:
            if defending:
                self._close_bell(trip, "abandoned")
            self.camp = None
            self.duties = [{}, {}]
            return "Camp closed. No further rations used."
        if trip.food < self.meals()[0] or trip.hour >= self.camp["dawn"]:
            return "Cannot finish this watch"
        self.check_duties(self.duties)
        trip.hour = self.camp["dawn"]
        self.camp = None
        self._complete_watch(trip, 1, trip.hour)
        self.duties = [{}, {}]
        if defending:
            self._close_bell(trip, "held")
        return self.finish_rest(trip)

    def rest(self, trip: Journey) -> str:
        if self.camp is not None:
            return "Resume or leave the second watch"
        if trip.stops or trip.food < self.meals()[0]:
            return "Need supplies for both watches in town"
        self.check_duties(self.duties)
        if any(self.duties) and ((6 - trip.hour) % 24 or 24) < 3:
            return "Clear duties or allow at least three hours"
        if self.shortfall(trip) and ((6 - trip.hour) % 24 or 24) >= 3:
            return self.start_watch(trip)
        hours = (6 - trip.hour) % 24 or 24
        self._complete_watch(trip, 0, trip.hour + hours // 2)
        self._complete_watch(trip, 1, trip.hour + hours)
        self.duties = [{}, {}]
        trip.hour += (6 - trip.hour) % 24 or 24
        return self.finish_rest(trip)

    def finish_rest(self, trip: Journey) -> str:
        self.settle(trip)
        recovered = bool(self.recovering)
        self.recovering.clear()
        if self.arrears:
            return f"Dawn / Unpaid wages: {self.arrears} crowns"
        if recovered:
            return "Dawn   /   Payroll recorded. Recruits recovered."
        return "Dawn   /   Payroll recorded"
