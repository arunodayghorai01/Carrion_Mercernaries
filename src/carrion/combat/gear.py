"""Equipment and deterministic damage calculation for each possible block outcome."""

from dataclasses import dataclass

from carrion.combat import native


@dataclass(frozen=True)
class Armour:
    durability: int
    slash: int
    pierce: int
    blunt: int


ARMOUR = {
    "Unarmoured": Armour(0, 0, 0, 0),
    "Gambeson": Armour(15, 20, 10, 20),
    "Leather": Armour(20, 25, 15, 10),
    "Chainmail": Armour(45, 60, 30, 15),
    "Brigandine": Armour(60, 65, 45, 30),
    "Plate": Armour(100, 90, 75, 50),
}


@dataclass(frozen=True)
class Weapon:
    damage: int
    reach: int
    family: str
    penetration: int
    style: str


WEAPONS = {
    "Short sword": Weapon(3, 1, "slash", 0, "Peasant"),
    "Claymore": Weapon(4, 1, "slash", 10, "Swordsman"),
    "Spear": Weapon(3, 2, "pierce", 15, "Spearman"),
    "Axe": Weapon(5, 1, "slash", 20, "Axeman"),
    "Bow": Weapon(3, 4, "pierce", 10, "Archer"),
    "Mace": Weapon(4, 1, "blunt", 25, "Mace"),
}


@dataclass(frozen=True)
class Shield:
    durability: int
    block: int


SHIELDS = {"None": Shield(0, 0), "Wood": Shield(8, 20), "Iron": Shield(14, 30)}
BOSS = "Tithebreaker"
DEFAULTS = {
    BOSS: ("Short sword", "Unarmoured", "Iron"),
    "Peasant": ("Short sword", "Unarmoured", "Wood"),
    "Swordsman": ("Claymore", "Chainmail", "None"),
    "Spearman": ("Spear", "Gambeson", "Wood"),
    "Axeman": ("Axe", "Brigandine", "None"),
    "Archer": ("Bow", "Leather", "None"),
}


@dataclass(frozen=True)
class Impact:
    hp: int
    wear: int
    shield: int


@dataclass(frozen=True)
class Cover:
    source: str = ""
    penalty: int = 0
    downhill: bool = False


@dataclass(frozen=True)
class Approach:
    name: str
    power_percent: int
    melee_aim: int
    morale_loss: int
    morale_gain: int

    def label(self) -> str:
        if not self.morale_loss:
            return self.name
        effect = " / Disrupt" if self == REAR else ""
        return f"{self.name} x{self.power_percent / 100:g} / Extra morale on wound -{self.morale_loss} foe +{self.morale_gain} self{effect}"


FRONT = Approach("Front", 100, 0, 0, 0)
SIDE = Approach("Side", 115, 5, 5, 2)
REAR = Approach("Rear", 150, 10, 15, 5)


@dataclass(frozen=True)
class Forecast:
    hit: int
    block: int
    raw: int
    normal: Impact
    blocked: Impact
    cover: Cover = Cover()
    prevented: int = 0
    approach: Approach = FRONT
    high: bool = False
    close: bool = False

    def intercepted(self, roll: int) -> bool:
        return self.hit < roll <= self.hit + self.prevented

    @property
    def expected(self) -> float:
        return (
            self.hit * (self.normal.hp * (100 - self.block) + self.blocked.hp * self.block) / 10000
        )

    def summary(self) -> str:
        protection = ""
        if self.cover.penalty:
            high = " (high ground)" if self.cover.downhill else ""
            protection = f"{self.hit + self.prevented}% aim  /  {self.cover.source}{high} -{self.prevented} pts  /  "
        return (
            ("High +10  /  " if self.high else "")
            + ("Pressed -70%  /  " if self.close else "")
            + protection
            + f"{self.hit}% hit   /   {self.normal.hp} HP"
            + (f"   /   {self.block}% block to {self.blocked.hp} HP" if self.block else "")
        )


def mitigate(raw: int, weapon: Weapon, armour: Armour, remaining: int, shield: int) -> Impact:
    if native.enabled:
        return Impact(
            *native.mitigate(
                raw,
                getattr(armour, weapon.family),
                weapon.penetration,
                armour.durability,
                remaining,
                shield,
                weapon.family == "blunt",
            )
        )
    stopped = min(raw, shield)
    force = raw - stopped
    if not force or not remaining:
        return Impact(force, 0, stopped)
    resistance = getattr(armour, weapon.family)
    # Protection drops linearly from full to half before breaking.
    reduction = resistance * (100 - weapon.penetration) * (armour.durability + remaining)
    scale = 20000 * armour.durability
    absorbed = min(force - 1, remaining, (force * reduction + scale // 2) // scale)
    wear = min(remaining, force * (2 if weapon.family == "blunt" else 1))
    return Impact(force - absorbed, wear, stopped)
