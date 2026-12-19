"""One shared set of actions for keyboard, pointer and tooltips."""

from functools import cache
from pathlib import Path

import pygame as pg

from carrion.combat.duel import Duel, distance, forecast
from carrion.rendering.field import BLUE, GOLD, INK, RED

ACTIONS = ("move_mode", "strike", "skill", "guard", "wait")
KEYS = ("1", "2 / A", "3 / S", "4 / G", "5 / Space")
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
        result[name] = pg.transform.smoothscale(tile, (46, 44))
    return result


def layout(spear: bool) -> list[pg.Rect]:
    count = 6 if spear else 5
    return [pg.Rect(640 - count * 38 + 76 * i, 650, 76, 64) for i in range(count)]


SLOTS = layout(False)


def at(pos, spear=False):
    if pg.Rect(18, 683, 112, 32).collidepoint(pos):
        return "reset"
    actions = (*ACTIONS, "wall") if spear else ACTIONS
    return next(
        (
            action
            for action, rect in zip(actions, layout(spear), strict=True)
            if rect.collidepoint(pos)
        ),
        None,
    )


def entries(game: Duel, can_move: bool):
    a, b = game.fighters
    ability = a.skill
    reach = distance(a.pos, b.pos)
    basic = {"Bow": "Shoot", "Mace": "Smash", "Spear": "Thrust", "Axe": "Chop"}.get(
        a.weapon, "Slash"
    )
    unavailable = "Needs 4 AP" if game.ap < 4 else "Out of range" if reach > a.arm.reach else ""
    extra = ""
    if a.weapon in ("Sword", "Short sword"):
        extra = "   /   Bleed blocked by steel" if b.steel else "   /   10% bleed"
    if a.weapon == "Bow":
        extra = "   /   Fixed 40% aim"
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
            f"{a.weapon}   /   Reach {a.arm.reach}   /   {forecast(a, b, tiles=game.tiles).summary()}"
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
        ("Guard", "2 AP", "", "End turn and absorb up to 3 damage from the next hit."),
        ("End turn", "Pass", "", "Forfeit remaining AP and let the enemy act."),
    ]
    if a.weapon == "Spear":
        result.append(
            (
                "Spearwall",
                "6 AP",
                game.wall_block() if not game.turn else "",
                "Lock position until next turn. Each approach rolls 90% damage chance and 70% pushback by 1 hex.",
            )
        )
    return result


def draw(
    s,
    label,
    game,
    mouse,
    active,
    can_move,
    moving,
    hint,
    *,
    side=None,
    selected_action=None,
    rows=None,
):
    pg.draw.rect(s, INK, (0, 646, 1280, 74))
    pg.draw.line(s, (84, 73, 56), (0, 646), (1280, 646))
    enemy = game.turn if side is None else side
    c = RED if enemy else BLUE
    title = "Duel over" if game.over else "Enemy turn" if enemy else "Your turn"
    label(f"ROUND {game.round:02}    /    {title.upper()}", 24, 649, 15, PAPER)
    for i in range(8):
        pg.draw.rect(s, c if i < game.ap else (59, 64, 65), (25 + i * 20, 674, 16, 10))
    label(f"{game.ap} AP", 194, 668, 16, c)
    label("R   Restart", 24, 687, 14, DIM)
    a = game.fighters[0]
    slots = layout(a.weapon == "Spear")
    tray = slots[0].union(slots[-1]).inflate(8, 6)
    pg.draw.rect(s, (15, 16, 17), tray, border_radius=6)
    pg.draw.rect(s, (123, 101, 67), tray, 1, border_radius=6)
    focus = selected_action or (5 if a.wall else 0)
    actions = rows or entries(game, can_move)
    for j, (name, price, reason, desc) in enumerate(actions):
        r = slots[j]
        hover = r.collidepoint(mouse)
        if hover:
            focus = j
        lit = active and not reason
        selected = active and ((moving and j == 0) or (a.wall and j == 5) or j == selected_action)
        accent = BLUE if selected else GOLD if hover or lit else DIM
        frame = r.inflate(-4, 0)
        pg.draw.rect(s, (34, 31, 27), frame, border_radius=4)
        pg.draw.rect(s, accent if hover or selected else (68, 60, 49), frame, 1, border_radius=4)
        icon = icons()[name]
        box = icon.get_rect(midtop=(r.centerx + 5, r.top + 2))
        s.blit(icon, box)
        if not lit and not selected:
            s.fill((145, 145, 145), box, pg.BLEND_RGB_MULT)
        label(str(j + 1), r.left + 11, r.top + 12, 14, accent, True)
        cost = "2-6 AP" if j == 0 and price=="2-6 AP / hex" else price
        label(cost, r.centerx, r.bottom - 10, 14, PAPER if lit else DIM, True)
        if hover and active:
            if a.wall and j == 5:
                hint = "Braced. Each approach rolls 90% to hit and 70% to push back 1 hex. Guard or end turn."
            else:
                hint = desc
            if j == 2:
                hint += f"   /   Range {a.skill.minimum}-{a.skill.reach}   /   2 rounds"
                if not reason:
                    hint += (
                        "   /   "
                        + forecast(a, game.fighters[1], skill=True, tiles=game.tiles).summary()
                    )
    name, price, reason, _ = actions[focus]
    key = KEYS[focus] if focus < 5 else "6 / W"
    state = reason or ("Pick a hex" if moving and focus == 0 else "Ready")
    if not active:
        state = "Finished" if game.over else "Waiting"
    for x in (267, 1013):
        pg.draw.line(s, (104, 85, 58), (x, 654), (x, 707))
    label(name, 1040, 648, 17, GOLD, False, True)
    label(f"[{key}]    {price}", 1040, 670, 15, PAPER)
    label(state, 1040, 691, 15, RED if active and reason else DIM)
    if hint:
        pg.draw.rect(s, (21, 26, 28), (0, 620, 1280, 26))
        label(hint, 640, 633, 14 if len(hint) > 105 else 16, PAPER, True)
