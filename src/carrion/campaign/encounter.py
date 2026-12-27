"""Bind one patrol contact to fixed combat slots until the battle returns."""

from dataclasses import dataclass

from carrion.combat.results import Report
from carrion.combat.skirmish import Battle

from .bandits import Gang, field_party
from .contracts import SASH_LEADER
from .snapshot import GANG_IDS, Snapshot


@dataclass(frozen=True)
class Encounter:
    battle_id: int
    gang: Gang
    seed: int
    hour: int
    slots: tuple[tuple[int, str], ...]
    ownership: tuple[tuple[str, str], ...]
    roster: tuple[tuple[int, str], ...]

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
        target_event = None
        if report is not None:
            if (
                type(report.seed) is not int
                or report.seed != self.seed
                or type(report.rounds) is not int
                or not 1 <= report.rounds <= 100
                or len(report.rows) != len(self.roster)
            ):
                raise ValueError("Invalid battle report")
            rows = {}
            for row in report.rows:
                if (
                    type(row.id) is not int
                    or not 0 <= row.id < len(self.roster)
                    or row.id in rows
                    or type(row.side) is not int
                    or (row.side, row.name) != self.roster[row.id]
                    or row.outcome not in ("Survived", "Fallen", "Lost")
                    or type(row.hp) is not int
                    or row.hp < 0
                    or (row.outcome == "Fallen") != (row.hp == 0)
                ):
                    raise ValueError("Invalid battle report row")
                rows[row.id] = row
            remaining = {row.side for row in report.rows if row.outcome == "Survived"}
            if report.outcome == "Draw":
                # The report clamps a turn-limit draw to round 100.
                if remaining and report.rounds != 100:
                    raise ValueError("Invalid draw")
            elif (report.outcome, remaining) not in (("Victory", {0}), ("Defeat", {1})):
                raise ValueError("Invalid winning side")
            for slot, key in self.slots:
                if rows[slot].outcome != "Survived":
                    absent.append(key)
            outcome = report.outcome
            if outcome == "Victory" and self.gang == GANG_IDS["sashes"]:
                leader = next(r for r in rows.values() if r.side == 1 and r.name == SASH_LEADER)
                result = (
                    "fallen" if leader.outcome == "Fallen"
                    else "released" if leader.condition == "Allowed to flee"
                    else "escaped"
                )
                target_event = "target:" + result
        if outcome != "Victory" and company.guarding(state.trip):
            company.escort.escort_event("raided")
        note = state.patrols.resolve(state.trip, outcome)
        if target_event:
            # Patrols.resolve already credited the fee. Record the same event only.
            job = company.bounty
            if job.accepted is None:
                job.close("unavailable", "sashes:cleared")
            elif not job.branch:
                job.events.append(target_event)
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
        tuple((side, f.callsign) for side, f in zip(battle.side, battle.units, strict=True)),
    ), battle
