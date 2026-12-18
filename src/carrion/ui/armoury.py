import pygame as pg

from carrion.combat import warden
from carrion.combat.duel import UNITS, Fighter
from carrion.combat.gear import ARMOUR, BOSS, SHIELDS, WEAPONS
from carrion.rendering.field import BLUE, GOLD, INK, RED, equipped

PAPER = (239, 229, 205)
ASH = (172, 180, 173)
ROWS = [
    ("Class", "kind", UNITS),
    ("Weapon", "weapon", WEAPONS),
    ("Armour", "suit", ARMOUR),
    ("Shield", "offhand", SHIELDS),
]


def slot(side: int, row: int):
    return pg.Rect(85 + side * 568, 285 + row * 52, 490, 44)


def cycle(fighters: list[Fighter], mouse, button: int):
    for side, f in enumerate(fighters):
        for row, (_, attr, items) in enumerate(ROWS):
            rect = slot(side, row)
            if not rect.collidepoint(mouse):
                continue
            if f.boss and row:
                return
            if attr == "offhand" and f.weapon == "Bow":
                return
            step = -1 if button == 3 or mouse[0] < rect.x + 150 else 1
            options = list(items) + ([BOSS, warden.WARDEN] if side and row == 0 else [])
            value = options[(options.index(getattr(f, attr)) + step) % len(options)]
            if row == 0:
                fighters[side] = Fighter(f.pos, value)
            else:
                data = {key: getattr(f, key) for _, key, _ in ROWS}
                data[attr] = value
                fighters[side] = Fighter(f.pos, **data)
            return


def draw(screen, label, team, t, mouse, begin, design_note=""):
    label("THE CARRION COMPANY", 640, 27, 15, GOLD, True)
    label("Iron and Blood", 640, 68, 39, PAPER, True, True)
    for i, f in enumerate(team):
        x = 64 + i * 568
        c = [BLUE, RED][i]
        pg.draw.rect(screen, (25, 31, 33), (x, 110, 532, 466))
        pg.draw.rect(screen, c, (x, 110, 532, 3))
        label(
            "BOSS  /  THE " + f.kind.upper() if f.boss else ["YOUR MERCENARY", "ENEMY"][i],
            x + 24,
            126,
            17,
            c,
        )
        art = pg.transform.scale_by(equipped(i, f, t), 1.0 if f.boss else 1.18)
        screen.blit(art, art.get_rect(center=(x + 94, 223 if f.boss else 215)))
        label(
            f"{f.hp} HP    /    {f.arm.damage} damage    /    Reach {f.arm.reach}",
            x + 184,
            157,
            17,
            PAPER,
        )
        label(
            f"{f.arm.family.title()}    /    {f.arm.penetration}% penetration",
            x + 184,
            188,
            16,
            ASH,
        )
        label(
            f"{f.skill.name}    /    {f.skill.ap} AP"
            if f.weapon != "Short sword" or f.shield
            else "Equip a shield to bash",
            x + 184,
            219,
            17,
            GOLD,
        )
        label(
            f"{f.armour} durability    /    {SHIELDS[f.offhand].block}% block",
            x + 184,
            249,
            15,
            ASH,
        )
        for j, (name, key, _) in enumerate(ROWS):
            r = slot(i, j)
            hot = r.collidepoint(mouse)
            pg.draw.rect(screen, (51, 60, 60) if hot else (34, 41, 43), r)
            label(name, r.x + 15, r.y + 10, 16, ASH)
            if j and f.boss:
                label(getattr(f, key), r.centerx + 51, r.centery, 17, ASH, True)
            elif j == 3 and f.weapon == "Bow":
                label("Two-handed", r.centerx + 51, r.centery, 16, ASH, True)
            else:
                label("<", r.x + 132, r.centery, 19, GOLD, True)
                label(getattr(f, key), r.centerx + 51, r.centery, 18, PAPER, True)
                label(">", r.right - 23, r.centery, 19, GOLD, True)
        if f.boss:
            label(
                ("FEN FURY" if f.design else "LAST LEVY") + "    /    PASSIVE",
                x + 24,
                498,
                14,
                GOLD,
            )
            label(
                f"At {f.stats.hp // 2} HP or less, attacks gain +{f.bonus} base damage.",
                x + 24,
                526,
                17,
                PAPER,
            )
            continue
        a = ARMOUR[f.suit]
        label("DAMAGE REDUCTION WHEN INTACT", x + 24, 498, 14, GOLD)
        label(
            f"Slash {a.slash}%      Pierce {a.pierce}%      Blunt {a.blunt}%",
            x + 24,
            526,
            18,
            PAPER,
        )
    label(
        design_note or "F5   /   Load Fen Warden from data/fen_warden.json",
        640,
        588,
        14,
        GOLD,
        True,
    )
    pg.draw.rect(screen, PAPER if begin.collidepoint(mouse) else GOLD, begin)
    label("Begin duel    [Enter]", *begin.center, 21, INK, True)
    label(
        "Click to cycle equipment. Right-click to go back. Changing class restores its standard kit.",
        640,
        685,
        16,
        ASH,
        True,
    )
