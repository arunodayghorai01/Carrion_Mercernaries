"""One shared set of actions for keyboard, pointer and tooltips."""

from functools import cache
from pathlib import Path

import pygame as pg

from carrion.combat.duel import Duel, distance, forecast
from carrion.rendering.field import GOLD, RED
from carrion.ui.trim import leather

ACTIONS = ("move_mode", "strike", "skill", "guard", "wait")
PAPER = (244, 232, 206)
DIM = (157, 158, 148)
ICON_NAMES = (
    "Slash",
    "Thrust",
    "Chop",
    "Shoot",
    "Smash",
    "Feint",
    "Long Thrust",
    "Cleave",
    "Long Shot",
    "Crush",
    "Shield Bash",
    "Spearwall",
    "Move",
    "Guard",
    "End turn",
)


@cache
def icons() -> dict[str, pg.Surface]:
    sheet = pg.image.load(Path(__file__).resolve().parents[3] / "assets/icons/skills.png")
    columns = ((51, 330), (373, 643), (688, 951), (994, 1262), (1303, 1575))
    result = {}
    for i, name in enumerate(ICON_NAMES):
        row, col = divmod(i, 5)
        left, right = columns[col]
        tile = sheet.subsurface(left, (16, 324, 631)[row], right - left, 251)
        result[name] = pg.transform.smoothscale(tile, (55, 50))
    return result


TRAY = pg.Rect(385, 594, 654, 126)
VISIBLE = 5
PREV = pg.Rect(389, 608, 32, 94)
NEXT = pg.Rect(1003, 608, 32, 94)
END = pg.Rect(1059, 646, 201, 57)
SLOTS = tuple(pg.Rect(426 + 115 * i, 602, 110, 103) for i in range(VISIBLE))
REST = SLOTS[4]


def cards(spear: bool, tactics: bool = False) -> tuple[str, ...]:
    keys = [*ACTIONS[:4], "rest"]
    if spear:
        keys.append("wall")
    if tactics:
        keys.append("pivot")
    return (*keys, "inspect")


def layout(spear: bool, offset: int = 0, tactics: bool = False) -> list[tuple[str, pg.Rect]]:
    names = cards(spear, tactics)
    start = max(0, min(offset, len(names) - VISIBLE))
    return list(zip(names[start : start + VISIBLE], SLOTS, strict=True))


def stamina_bar(surface, unit, x: int, y: int, width: int) -> None:
    colour = {
        "Fresh": (122, 202, 139),
        "Winded": (178, 193, 101),
        "Fatigued": GOLD,
        "Exhausted": (226, 136, 65),
        "Collapsing": RED,
    }[unit.fatigue.name]
    pg.draw.rect(surface, (59, 60, 56), (x, y, width, 5))
    pg.draw.rect(surface, colour, (x, y, width * unit.stamina // unit.max_stamina, 5))


def at(pos, spear=False, offset=0, tactics=False):
    if END.collidepoint(pos):
        return "wait"
    return next((key for key, box in layout(spear, offset, tactics) if box.collidepoint(pos)), None)


def entries(game: Duel, can_move: bool):
    a, b = game.fighters
    ability = a.skill
    reach = distance(a.pos, b.pos)
    basic = {"Bow": "Shoot", "Mace": "Smash", "Spear": "Thrust", "Axe": "Chop"}.get(
        a.weapon, "Slash"
    )
    unavailable = "Needs 4 AP" if game.ap < 4 else "Out of range" if reach > a.arm.reach else ""
    unavailable = a.stamina_block("strike") or unavailable
    extra = ""
    if a.weapon in ("Claymore", "Short sword"):
        extra = "   /   Bleed blocked by steel" if b.steel else "   /   10% bleed"
    if a.weapon == "Bow":
        extra = "   /   Base 40% aim"
    result = [
        (
            "Move",
            "2-6 AP / hex",
            "Braced" if a.wall else "" if can_move else "No route",
            "Spearwall locks movement. Guard or end turn."
            if a.wall
            else "Choose a highlighted hex. Uphill movement costs double.",
        ),
        (
            basic,
            "4 AP",
            unavailable,
            f"{a.weapon}   /   Reach {a.arm.reach}   /   {forecast(a, b, tiles=game.tiles, pressured=game.pressured).summary()}"
            + extra,
        ),
        (
            ability.name,
            f"{ability.ap} AP",
            game.skill_block() if not game.turn else "",
            ability.effect
            if a.weapon != "Axe"
            else f"+3 damage, -10 aim. {25 if b.steel else 50}% dismemberment.",
        ),
        (
            "Guard",
            "2 AP",
            a.stamina_block("guard"),
            "Spend 4 STA, recover 5 STA and absorb up to 3 damage from the next hit. Ends turn.",
        ),
        ("End turn", "Pass", "", "Recover 2 STA per unused AP and end turn."),
    ]
    if a.weapon == "Spear":
        result.append(
            (
                "Spearwall",
                "6 AP",
                game.wall_block() if not game.turn else "",
                "Lock position. Each reaction costs 5 STA. 90% hit and 70% pushback by one hex.",
            )
        )
    return result


def draw(s, label, game, mouse, active, hint, *, mode, rows, settings, offset, side, tactics):
    from carrion.combat.gear import ARMOUR
    from carrion.rendering.miniatures import model, portrait

    a = game.fighters[0]
    spear = a.weapon == "Spear"
    s.blit(leather(1280, 128), (0, 592))
    s.blit(portrait(model(a), side, 110), (10, 601))
    label(a.callsign, 132, 600, 22, GOLD, False, True)
    label(f"{a.weapon}  /  {a.resolve}", 133, 626, 15, PAPER)
    for i, (name, value, maximum, color) in enumerate(
        (
            ("HP", a.hp, a.stats.hp, (181, 61, 42)),
            ("STA", a.stamina, a.max_stamina, (102, 154, 94)),
            ("ARM", a.armour, ARMOUR[a.suit].durability, (71, 133, 156)),
        )
    ):
        y = 650 + 20 * i
        label(name, 132, y, 13, PAPER)
        pg.draw.rect(s, (82, 64, 44), (171, y + 2, 130, 12))
        pg.draw.rect(s, (19, 17, 15), (172, y + 3, 128, 10))
        if maximum:
            width = round(126 * value / maximum)
            pg.draw.rect(s, color, (173, y + 4, width, 8))
            pg.draw.rect(s, tuple(v + 40 for v in color), (173, y + 4, width, 2))
        label(f"{value}/{maximum}", 310, y, 14, PAPER)
    for x in (380, 1044):
        pg.draw.line(s, (133, 101, 61), (x, 604), (x, 708))
    definitions = dict(zip((*ACTIONS, "wall"), rows, strict=False))
    definitions["rest"] = (
        "Rest",
        f"+{min(30, a.max_stamina - a.stamina)} STA",
        "",
        "Rest ends the turn and restores up to 30 stamina.",
    )
    definitions["pivot"] = (
        "Turn",
        "1 AP",
        "Braced" if a.wall else "",
        "Face a neighbouring hex. Click a direction or press 1-6.",
    )
    definitions["inspect"] = (
        "Inspect",
        "Details",
        "",
        "Open the selected fighter's equipment, morale and field notes.",
    )
    for key, box in layout(spear, offset, tactics):
        name, price, reason, desc = definitions[key]
        hover = box.collidepoint(mouse)
        selected = key == mode or (key == "wall" and a.wall)
        lit = (active and not reason) or key == "inspect"
        accent = GOLD if selected or hover else PAPER if lit else DIM
        s.blit(leather(box.w, box.h, selected or hover), box)
        if selected or hover:
            pg.draw.rect(s, GOLD, box, 2, 5)
        x, y = box.centerx, box.y
        if key == "rest":
            pg.draw.circle(s, GOLD, (x, y + 28), 17)
            pg.draw.circle(s, (45, 37, 30), (x + 7, y + 22), 15)
            pg.draw.circle(s, PAPER, (x + 13, y + 18), 3)
        elif key == "pivot":
            pg.draw.arc(s, GOLD, (x - 18, y + 11, 36, 36), 0.1, 5.1, 4)
            pg.draw.polygon(s, GOLD, [(x + 8, y + 24), (x + 24, y + 23), (x + 17, y + 36)])
        elif key == "inspect":
            pg.draw.circle(s, GOLD, (x - 5, y + 22), 13, 3)
            pg.draw.line(s, GOLD, (x + 4, y + 32), (x + 17, y + 45), 5)
        else:
            icon = icons()[name]
            rect = icon.get_rect(midtop=(x, y + 6))
            s.blit(icon, rect)
            if not lit:
                s.fill((135, 135, 135), rect, pg.BLEND_RGB_MULT)
        if key in ("pivot", "inspect"):
            shortcut = "Q" if key == "pivot" else ""
        else:
            shortcut = settings.shortcut((*ACTIONS, "wall", "rest").index(key))
        label(shortcut.split(" / ")[0], box.x + 9, y + 6, 14, accent)
        label(name, x, y + 62, 16, accent, True, True)
        if key in ("strike", "guard", "skill", "wall"):
            price += f"  {a.effort(key)} S"
        label(price.split(" / ")[0], x, y + 85, 14, GOLD if lit else DIM, True)
        if hover:
            prefix = "" if key == "inspect" else f"[{shortcut}]   "
            hint = prefix + (reason + "   /   " if reason else "") + desc
            if key == "skill" and not reason:
                hint += (
                    "   /   "
                    + forecast(
                        a, game.fighters[1], skill=True, tiles=game.tiles, pressured=game.pressured
                    ).summary()
                )
    count = len(cards(spear, tactics))
    for box, glyph, enabled in ((PREV, "<", offset > 0), (NEXT, ">", offset + VISIBLE < count)):
        if enabled:
            s.blit(leather(box.w, box.h, box.collidepoint(mouse)), box)
        label(glyph, *box.center, 24, GOLD if enabled else (94, 77, 56), True)
    pg.draw.rect(s, (87, 68, 43), (426, 709, 570, 3))
    pg.draw.rect(s, GOLD, (426 + 570 * offset // count, 709, 570 * VISIBLE // count, 3))
    label(f"{game.ap} AP", END.centerx, 609, 19, GOLD, True, True)
    for i in range(8):
        x = 1078 + i * 23
        pg.draw.polygon(
            s,
            GOLD if i < game.ap else (80, 65, 44),
            [(x, 625), (x + 7, 632), (x, 639), (x - 7, 632)],
        )
    pg.draw.rect(
        s,
        ((135, 48, 31) if END.collidepoint(mouse) else (100, 32, 23)) if active else (53, 43, 36),
        END,
        border_radius=10,
    )
    pg.draw.rect(s, GOLD if active else DIM, END, 2, 10)
    label("End Turn" if active else "Waiting", *END.center, 23, PAPER, True, True)
    if END.collidepoint(mouse):
        hint = f"[{settings.shortcut(4)}]   {rows[4][3]}"
    pg.draw.rect(s, (22, 23, 20), (0, 564, 1280, 28))
    if hint:
        label(hint, 640, 578, 13 if len(hint) > 125 else 16, PAPER, True)
