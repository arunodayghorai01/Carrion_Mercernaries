"""First Blackwater Vale hiring, parcel and market transactions."""

from dataclasses import dataclass, field

from carrion.campaign.travel import Journey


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
# Each town quotes its asking price and its offer for a single unit.
PRICES = {
    "Linen": ((5, 3), (9, 7)),
    "Herbs": ((3, 1), (5, 3)),
    "Iron": ((8, 6), (5, 3)),
    "Tools": ((12, 9), (7, 5)),
    "Bandages": ((6, 4), (7, 5)),
}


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

    @property
    def available(self) -> tuple[str, ...]:
        return tuple(key for key in (*FOUNDERS, *self.hired) if key not in self.recovering)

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
        return recruit.name + " joined the company"

    def trade(self, trip: Journey, item: str, quantity: int, *, buy: bool) -> str:
        town = trip.town
        if (
            trip.stops
            or town not in (0, 1)
            or item not in PRICES
            or type(quantity) is not int
            or quantity <= 0
        ):
            return "Invalid trade"
        change = quantity if buy else -quantity
        cost = change * PRICES[item][town][0 if buy else 1]
        if self.stalls[town][item] < change or self.cargo[item] + change < 0:
            return "Not enough stock"
        if trip.gold < cost or self.cash[town] + cost < 0:
            return "Buyer lacks crowns"
        self.stalls[town][item] -= change
        self.cargo[item] += change
        trip.gold -= cost
        self.cash[town] += cost
        return f"{item}   {change:+d}   /   {-cost:+d} crowns"

    def parcel(self, trip: Journey) -> str:
        if trip.stops or self.paid:
            return "No outstanding payment"
        if self.deadline is None and trip.town == 0:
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
