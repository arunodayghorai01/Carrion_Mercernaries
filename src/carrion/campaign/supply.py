"""Finite, deterministic supply lanes for the first two market towns."""

from dataclasses import dataclass

ORIGINS = {"Linen": 0, "Tools": 1}
TARGET = 8
OUTPUT = 3
DEMAND = 2
LOAD_LIMIT = 3
ROAD_HOURS = 6


@dataclass
class Lane:
    next_dawn: int = 30
    produced: int = 0
    consumed: int = 0
    dispatched: int = 0
    delivered: int = 0
    lost: int = 0
    sold_to_company: int = 0
    bought_from_company: int = 0
    cargo: int = 0
    arrival: int = 0
    closed_until: int = 0

    def validate(self, hour: int) -> None:
        if any(type(n) is not int or n < 0 for n in vars(self).values()):
            raise ValueError("Invalid supply ledger")
        if self.next_dawn % 24 != 6 or not hour - 24 * 366 <= self.next_dawn <= hour + 24:
            raise ValueError("Invalid production clock")
        if self.dispatched != self.delivered + self.lost + self.cargo:
            raise ValueError("Unbalanced shipment ledger")
        if bool(self.cargo) != bool(self.arrival) or self.cargo > LOAD_LIMIT:
            raise ValueError("Invalid cargo")
        if self.cargo and (self.arrival % 24 != 6 + ROAD_HOURS or self.arrival >= self.next_dawn):
            raise ValueError("Invalid arrival")

    def intercept(self, hour: int, expected_arrival: int) -> int:
        """An event names this lane's dispatch by its original arrival hour."""
        if not self.cargo or expected_arrival != self.arrival:
            return 0
        if not self.arrival - ROAD_HOURS <= hour < max(self.arrival, self.closed_until):
            return 0
        amount = self.cargo
        self.lost += amount
        self.cargo = self.arrival = 0
        return amount

    def deliver(self, hour: int, dest: dict[str, int], item: str) -> None:
        if self.cargo and hour >= max(self.arrival, self.closed_until):
            dest[item] += self.cargo
            self.delivered += self.cargo
            self.cargo = self.arrival = 0

    def advance(self, hour: int, stalls: list[dict[str, int]], item: str) -> None:
        origin = ORIGINS[item]
        source, dest = stalls[origin], stalls[1 - origin]
        while self.next_dawn <= hour:
            dawn = self.next_dawn
            self.deliver(dawn - 1, dest, item)
            used = min(DEMAND, dest[item])
            dest[item] -= used
            self.consumed += used
            self.deliver(dawn, dest, item)
            made = min(OUTPUT, max(0, TARGET + LOAD_LIMIT - source[item]))
            source[item] += made
            self.produced += made
            if not self.cargo:
                amount = min(LOAD_LIMIT, source[item], max(0, TARGET - dest[item]))
                if amount:
                    source[item] -= amount
                    self.cargo = amount
                    self.dispatched += amount
                    self.arrival = dawn + ROAD_HOURS
            self.next_dawn += 24
        self.deliver(hour, dest, item)


def lanes(start: int = 30) -> dict[str, Lane]:
    return {item: Lane(next_dawn=start) for item in ORIGINS}
