"""First Blackwater Vale hiring, parcel and market transactions."""

from dataclasses import dataclass, field

from carrion.campaign.travel import Journey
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


# Provisional pack units. A sealed parcel occupies one unit until delivered or returned.
CAPACITY = 20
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


@dataclass
class Company:
    hired: list[str] = field(default_factory=list)
    cargo: dict[str, int] = field(default_factory=lambda: dict.fromkeys(PRICES, 0))
    stalls: list[dict[str, int]] = field(
        default_factory=lambda: [dict.fromkeys(PRICES, 8) for _ in range(2)]
    )
    cash: list[int] = field(default_factory=lambda: [100, 100])
    deadline: int | None = None
    paid: bool = False
    next_pay: int = 30
    arrears: int = 0
    recovering: list[str] = field(default_factory=list)
    battles: int = 0
    owners: dict[str, str] = field(default_factory=issue)
    formation: list[str] = field(default_factory=lambda: list(FOUNDERS))
    trade_revision: int = 0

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

    def settle(self, trip: Journey) -> None:
        """Dawn payroll never consumes money already committed to a road toll."""
        if trip.hour >= self.next_pay:
            days = 1 + (trip.hour - self.next_pay) // 24
            self.next_pay += days * 24
            self.arrears += days * self.wages
        if not trip.stops and self.arrears:
            amount = min(self.arrears, trip.gold)
            trip.gold -= amount
            self.arrears -= amount

    def hire(self, trip: Journey, key: str) -> str:
        if trip.stops or trip.town != 0 or key not in CANDIDATES or key in self.hired:
            return "Recruit unavailable"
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
        return parcel + sum(self.cargo[key] * weight for key, weight in WEIGHT.items())

    def quote(self, trip: Journey) -> Quote:
        town = trip.town
        if trip.stops or town not in (0, 1):
            raise ValueError("Market unavailable")
        return Quote(
            town,
            trip.hour,
            self.trade_revision,
            trip.gold,
            self.cash[town],
            self.load,
            tuple(
                (k, *prices[town], self.stalls[town][k], self.cargo[k])
                for k, prices in PRICES.items()
            ),
        )

    def limits(self, trip: Journey, item: str) -> tuple[int, int]:
        ask, bid = PRICES[item][trip.town]
        room = max(0, CAPACITY - self.load) // WEIGHT[item]
        return (
            min(room, self.stalls[trip.town][item], trip.gold // ask),
            min(self.cargo[item], self.cash[trip.town] // bid),
        )

    def checkout(self, trip: Journey, cart: dict[str, int], *, buy: bool, quote: Quote) -> str:
        town = trip.town
        if trip.stops or town not in (0, 1) or quote != self.quote(trip):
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
        total = 0
        for k, n in cart.items():
            ask, bid = PRICES[k][town]
            if not 0 < bid < ask:
                return "Invalid spread"
            total += n * (ask if buy else -bid)
        if trip.gold < total or self.cash[town] + total < 0:
            return "Not enough crowns" if buy else "Merchant lacks crowns"
        for k, n in cart.items():
            change = n if buy else -n
            stock[k] -= change
            self.cargo[k] += change
        trip.gold -= total
        self.cash[town] += total
        self.trade_revision += 1
        return f"Trade complete   /   {-total:+d} crowns"

    def trade(
        self, trip: Journey, item: str, quantity: int, *, buy: bool, quote: Quote | None = None
    ) -> str:
        if trip.stops or trip.town not in (0, 1):
            return "Invalid trade"
        return self.checkout(
            trip, {item: quantity}, buy=buy, quote=self.quote(trip) if quote is None else quote
        )

    def parcel(self, trip: Journey) -> str:
        if trip.stops or self.paid:
            return "No outstanding payment"
        if self.deadline is None and trip.town == 0:
            if self.load >= CAPACITY:
                return "Make room for the sealed parcel"
            self.deadline = trip.hour + 8
            return "Parcel collected. Reach Greyford in 8 hours."
        if self.deadline is not None:
            if trip.hour > self.deadline:
                if trip.town == 0:
                    self.deadline = None
                    return "Parcel returned without payment"
                return "Too late. Return the parcel to Dunmere."
            if trip.town == 1:
                self.paid = True
                trip.gold += 24
                return "Parcel delivered   /   +24 crowns"
        return "Collect in Dunmere, deliver in Greyford"

    def rest(self, trip: Journey) -> str:
        if trip.stops or trip.food < 2:
            return "Rest requires two rations in town"
        trip.food -= 2
        trip.hour += (6 - trip.hour) % 24 or 24
        self.settle(trip)
        if self.recovering:
            self.recovering.clear()
            return "Dawn   /   Payroll recorded. Recruits recovered."
        return "Dawn   /   Payroll recorded"
