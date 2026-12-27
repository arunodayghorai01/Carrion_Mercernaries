"""Static jobs and company-local, single-use contract records."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Template:
    key: str
    title: str
    issuer: str
    fallback: str
    target: str
    reward: int
    hours: int | None = None


ROLL = Template("sealed-roll", "The Sealed Roll", "dunmere", "dunmere", "greyford", 24, 8)
SASH_LEADER = "Rust"
SASH_RESULTS = {
    "fallen": "Fell in battle",
    "released": "Allowed to flee",
    "escaped": "Routed off the field",
    "unknown": "Earlier report unavailable",
}
SASH = Template("red-sash", "The Red Sash", "eastbank", "eastbank", "sashes", 35)
WAGON = Template("charcoal", "Charcoal for the Wall", "greyford", "greyford", "highwatch", 30)
FERRY = Template("empty-ferry", "The Empty Ferry", "eastbank", "eastbank", "saltwick", 20)
RANSOM = 12  # Provisional rescue terms.
FERRY_FARE, FERRY_HOURS = 14, 6
WEIGHTS = Template("false-weights", "False Weights", "greyford", "greyford", "greyford", 16)
RUMOUR_HOUR = 24  # Provisional day-two alternative to a delivery receipt.
FORD = Template("ford", "Two Banks, One Ford", "greyford", "greyford", "eastbank", 6)
SILK = Template("silk", "Silk Under Salt", "greyford", "greyford", "eastbank", 22)
TRUCE_COST, TRUCE_HOURS = 6, 24  # Provisional bridge terms.
PINES = Template("pines", "Ash Beneath the Pines", "ashmill", "ashmill", "tower", 18)
TOWER = (466, 445)
BELL = Template("third-bell", "The Third Bell", "saltwick", "saltwick", "ashmill", 26)
EVAC_FOOD = 4  # Provisional extra resident supplies, separate from travel.
RING = Template("family-seal", "A Ring in the Mud", "highwatch", "highwatch", "eastbank", 20)
GRAIN = Template("grain", "Grain Through the Lines", "dunmere", "dunmere", "greyford", 12)
JOBS = {
    job.key: job
    for job in (ROLL, SASH, WAGON, FERRY, WEIGHTS, FORD, SILK, PINES, BELL, RING, GRAIN)
}


def lead(roll: "Contract", hour: int) -> str:
    if roll.branch == "paid":
        return "receipt"
    if roll.branch and hour >= max(RUMOUR_HOUR, (roll.accepted or 0) + 24):
        return "rumour"
    return ""


@dataclass
class Contract:
    id: str
    template: str
    issuer: str
    fallback: str
    target: str
    accepted: int | None = None
    deadline: int | None = None
    progress: int = 0
    branch: str = ""
    escrow: int = 0
    events: list[str] = field(default_factory=list)
    receipt: str = ""

    @classmethod
    def offer(cls, job: Template) -> "Contract":
        return cls(job.key + ":1", job.key, job.issuer, job.fallback, job.target)

    def accept(self, hour: int) -> bool:
        if self.accepted is not None or self.branch:
            return False
        self.accepted = hour
        duration = JOBS[self.template].hours
        if self.template == BELL.key:
            duration = (6 - hour) % 24 or 24
        self.deadline = hour + duration if duration else None
        self.events.append(self.id + ":accepted")
        return True

    def close(self, branch: str, event: str) -> bool:
        if self.branch or event in self.events:
            return False
        if branch == "paid" and self.accepted is None:
            return False
        self.events.append(event)
        self.branch = branch
        if branch == "paid":
            self.progress = 1
            self.receipt = self.id + ":paid"
        return True

    @property
    def target_report(self) -> str:
        if self.template != SASH.key or self.branch != "paid":
            return ""
        return SASH_RESULTS[self.events[-2].removeprefix("target:")]

    @property
    def rescue(self) -> str:
        return next((e for e in self.events if e in ("extracted", "ransomed")), "")

    def escort_event(self, action: str) -> bool:
        if self.template != WAGON.key or self.branch or self.accepted is None:
            return False
        if action not in ("raided", "arrived") or "arrived" in self.events:
            return False
        if action in self.events:
            return False
        self.events.append(action)
        return True

    @property
    def escort_fee(self) -> int:
        return WAGON.reward // 2 if "raided" in self.events else WAGON.reward

    def stage(self, hour: int, location: str = "") -> str:
        if self.branch:
            return self.branch
        if self.accepted is None:
            return "offered"
        if self.deadline is not None and hour > self.deadline:
            return "expired"
        return "ready" if location == self.target else "active"


def offers() -> dict[str, Contract]:
    return {key: Contract.offer(job) for key, job in JOBS.items()}


def legacy(deadline: int | None, paid: bool, ending: str, cleared: bool) -> dict[str, Contract]:
    if type(paid) is not bool or paid != (ending == "paid") or (paid and deadline is None):
        raise ValueError("Inconsistent delivery receipt")
    records = offers()
    roll = records[ROLL.key]
    if deadline is not None:
        if type(deadline) is not int or (ending and not paid):
            raise ValueError("Invalid parcel deadline")
        roll.accept(deadline - 8)
    if ending:
        roll.close(ending, roll.id + ":" + ending)
    if cleared:
        records[SASH.key].close("unavailable", "sashes:cleared")
    return records


def restore(raw: dict, hour: int, cleared: bool, battles: int) -> dict[str, Contract]:
    """Reconstruct legal transitions and reject inconsistent or duplicated receipts."""
    records = offers()
    if raw.keys() != records.keys():
        raise ValueError("Invalid contract list")
    for key, expected in records.items():
        row = raw[key]
        if row.keys() != Contract.__dataclass_fields__.keys():
            raise ValueError("Invalid contract fields")
        obj = Contract(**row)
        if any(type(n) is not int for n in (obj.progress, obj.escrow)):
            raise ValueError("Invalid progress")
        if obj.deadline is not None and type(obj.deadline) is not int:
            raise ValueError("Invalid deadline")
        if obj.accepted is not None:
            if type(obj.accepted) is not int or not 0 <= obj.accepted <= hour:
                raise ValueError("Invalid acceptance")
            expected.accept(obj.accepted)
        if key == GRAIN.key:
            if obj.branch:
                if obj.accepted is None or obj.branch not in ("town", "occupiers", "expired", "abandoned"):
                    raise ValueError("Invalid relief recipient")
                if not obj.accepted <= obj.progress <= hour:
                    raise ValueError("Invalid relief hour")
                expected.progress = obj.progress
                expected.escrow = int(obj.branch == "occupiers")
                expected.close(obj.branch, expected.id + ":" + obj.branch)
            if expected != obj:
                raise ValueError("Invalid relief history")
            continue
        if key == RING.key:
            if obj.accepted is not None:
                if "recovered" in obj.events:
                    expected.events.append("recovered")
                if obj.branch:
                    if obj.branch not in ("return", "evidence", "abandoned"):
                        raise ValueError("Invalid handover")
                    if obj.branch != "abandoned" and "recovered" not in expected.events:
                        raise ValueError("Missing family seal")
                    expected.close(obj.branch, expected.id + ":" + obj.branch)
            if expected != obj:
                raise ValueError("Invalid family seal history")
            continue
        if key == BELL.key:
            if obj.accepted is not None:
                if "guard" in obj.events:
                    expected.events.append("guard")
                    allowed = ("held", "abandoned")
                elif "evacuate" in obj.events:
                    expected.events.append("evacuate")
                    allowed = ("escorted", "abandoned", "expired")
                else:
                    raise ValueError("Missing defence plan")
                if obj.branch:
                    if obj.branch not in allowed or not obj.accepted <= obj.progress <= hour:
                        raise ValueError("Invalid defence settlement")
                    if obj.branch == "held" and obj.progress != expected.deadline:
                        raise ValueError("Incomplete watch")
                    if obj.branch == "expired" and obj.progress != expected.deadline + 1:
                        raise ValueError("Invalid expiry hour")
                    if (obj.branch == "expired") != (obj.progress > expected.deadline):
                        raise ValueError("Invalid defence deadline")
                    expected.progress = obj.progress
                    expected.close(obj.branch, expected.id + ":" + obj.branch)
            if obj != expected or (obj.accepted is not None and not obj.branch and hour > obj.deadline):
                raise ValueError("Invalid defence history")
            continue
        if key == PINES.key:
            if obj.accepted is not None:
                if "surveyed" in obj.events:
                    expected.events.append("surveyed")
                if obj.branch:
                    if obj.branch not in ("sell", "share", "abandon"):
                        raise ValueError("Unknown tower settlement")
                    if obj.branch != "abandon" and "surveyed" not in expected.events:
                        raise ValueError("Missing tower survey")
                    expected.close(obj.branch, expected.id + ":" + obj.branch)
            if expected != obj:
                raise ValueError("Invalid survey history")
            continue
        if key in (FORD.key, SILK.key):
            case = records[WEIGHTS.key]
            source = "expose" if key == FORD.key else "bribe"
            if obj.accepted is not None:
                if source not in case.events or obj.accepted < case.accepted:
                    raise ValueError("Wrong investigation branch")
                if obj.branch:
                    choices = ("guild", "truce") if key == FORD.key else ("confess", "smuggle")
                    if obj.branch not in (*choices, "abandoned") or not obj.accepted <= obj.progress <= hour:
                        raise ValueError("Invalid follow-up outcome")
                    expected.progress = obj.progress
                    expected.close(obj.branch, expected.id + ":" + obj.branch)
            if expected != obj:
                raise ValueError("Invalid follow-up history")
            continue
        if key == WEIGHTS.key:
            if obj.accepted is not None:
                source = lead(records[ROLL.key], obj.accepted)
                if not source or obj.accepted < (records[ROLL.key].accepted or 0):
                    raise ValueError("Invalid investigation lead")
                expected.events.append(source)
                for event in ("supplier", "buyer"):
                    if event in obj.events:
                        expected.events.append(event)
                    else:
                        break
                if obj.branch:
                    if obj.branch != "resolved" or expected.events[-1] != "buyer":
                        raise ValueError("Missing ledger")
                    if obj.events[-2] not in ("expose", "bribe"):
                        raise ValueError("Invalid investigation outcome")
                    expected.events.append(obj.events[-2])
                    expected.close("resolved", expected.id + ":resolved")
            if expected != obj:
                raise ValueError("Invalid investigation history")
            continue
        if key == FERRY.key:
            if obj.rescue:
                if obj.accepted is None or (obj.rescue == "extracted" and not cleared):
                    raise ValueError("Invalid rescue")
                expected.events.append(obj.rescue)
            if obj.branch:
                allowed = "paid" if obj.rescue else "refused" if obj.accepted is None else "abandoned"
                if obj.branch != allowed:
                    raise ValueError("Invalid ferry settlement")
                expected.close(allowed, expected.id + ":" + allowed)
            if expected != obj:
                raise ValueError("Invalid ferry events")
            continue
        if key == WAGON.key:
            for event in ("raided", "arrived"):
                if event in obj.events:
                    expected.escort_event(event)
            if obj.branch:
                allowed = "refused" if obj.accepted is None else (
                    "paid" if "arrived" in expected.events else "abandoned"
                )
                if obj.branch != allowed:
                    raise ValueError("Invalid escort settlement")
                expected.close(allowed, expected.id + ":" + allowed)
            if obj != expected:
                raise ValueError("Invalid escort events")
            continue
        if obj.branch:
            if obj.branch == "refused" and obj.accepted is not None:
                raise ValueError("Already accepted")
            if key == ROLL.key:
                if obj.branch not in ("refused", "abandoned", "returned", "paid"):
                    raise ValueError("Invalid delivery")
                if obj.branch == "returned" and obj.deadline is not None and hour <= obj.deadline:
                    raise ValueError("Not expired")
                expected.close(obj.branch, expected.id + ":" + obj.branch)
            else:
                if obj.branch not in ("refused", "abandoned", "paid", "unavailable"):
                    raise ValueError("Invalid bounty")
                if obj.branch == "paid":
                    target = obj.events[-2]
                    if target not in {f"target:{result}" for result in SASH_RESULTS}:
                        raise ValueError("Invalid target report")
                    expected.events.append(target)
                    event = obj.events[-1]
                    if (
                        not event.startswith("battle:")
                        or not 1 <= int(event[7:]) <= battles
                        or event != f"battle:{int(event[7:])}"
                    ):
                        raise ValueError("Invalid battle receipt")
                elif obj.branch == "unavailable":
                    if obj.accepted is not None:
                        raise ValueError("Already accepted")
                    event = "sashes:cleared"
                else:
                    if obj.branch == "abandoned" and obj.accepted is None:
                        raise ValueError("Never accepted")
                    event = expected.id + ":" + obj.branch
                expected.close(obj.branch, event)
        if obj != expected:
            raise ValueError("Inconsistent contract")
    if records[SASH.key].branch not in ("refused", "abandoned") and cleared != bool(
        records[SASH.key].branch
    ):
        raise ValueError("Target and bounty disagree")
    return records
