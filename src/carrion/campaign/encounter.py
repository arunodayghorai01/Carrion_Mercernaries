"""Bind one patrol contact to fixed combat slots until the battle returns."""

from dataclasses import dataclass

from carrion.combat.results import Report
from carrion.combat.skirmish import Battle

from .bandits import Gang, field_party
from .snapshot import GANG_IDS, Snapshot


@dataclass(frozen=True)
class Encounter:
    battle_id: int
    gang: Gang
    seed: int
    hour: int
    slots: tuple[tuple[int, str], ...]
    ownership: tuple[tuple[str, str], ...]

    def apply(self, state: Snapshot, report: Report | None) -> str:
        company = state.company
        if self.battle_id <= company.battles:
            return ""
        if (
            self.battle_id != company.battles + 1
            or state.patrols.contact != self.gang
            or state.trip.hour != self.hour
            or self.ownership != tuple(sorted(company.owners.items()))
            or company.available != tuple(key for _, key in self.slots)
        ):
            raise ValueError("Stale encounter")
        outcome = "Withdrawal"
        absent = []
        if report is not None:
            rows = {row.id: row for row in report.rows}
            if (
                report.seed != self.seed
                or report.outcome not in ("Victory", "Defeat", "Draw")
                or len(rows) != len(report.rows)
                or set(rows) != set(range(3 + len(self.slots)))
                or any(row.outcome not in ("Survived", "Fallen", "Lost") for row in report.rows)
            ):
                raise ValueError("Invalid battle report")
            for slot, key in self.slots:
                if rows[slot].side != 0:
                    raise ValueError("Invalid ally slot")
                if rows[slot].outcome != "Survived":
                    absent.append(key)
            outcome = report.outcome
        if outcome != "Victory" and company.guarding(state.trip):
            company.escort.escort_event("raided")
        note = state.patrols.resolve(state.trip, outcome)
        if outcome == "Victory" and self.gang == GANG_IDS["sashes"]:
            # Patrols.resolve already credited the fee. Record the same event only.
            job = company.bounty
            if job.accepted is None:
                job.close("unavailable", "sashes:cleared")
            else:
                job.close("paid", f"battle:{self.battle_id}")
        company.battles = self.battle_id
        if outcome == "Victory":
            survivors = [key for _, key in self.slots if key not in absent]
            if survivors:
                for slot, key in self.slots:
                    if rows[slot].outcome == "Fallen":
                        company.rescues.setdefault(key + ":" + survivors[0], self.battle_id)
        company.recovering.extend(absent)
        for watch in company.duties:
            for role in list(watch):
                if watch[role] in absent:
                    del watch[role]
        if absent:
            note += f" / {len(absent)} need rest"
        return note


def deploy(state: Snapshot) -> tuple[Encounter, Battle]:
    gang = state.patrols.contact
    if gang is None:
        raise ValueError("No active contact")
    keys = state.company.available
    state.company.validate_gear()
    battle = field_party(gang, state.trip.hour, keys, tuple(state.company.kit(k) for k in keys))
    allies = [i for i, side in enumerate(battle.side) if side == 0]
    slots = tuple(zip(allies, keys, strict=True))
    return Encounter(
        state.company.battles + 1,
        gang,
        battle.seed,
        state.trip.hour,
        slots,
        tuple(sorted(state.company.owners.items())),
    ), battle
