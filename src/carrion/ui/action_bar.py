"""One shared set of actions for keyboard, pointer and tooltips."""

from functools import cache
from pathlib import Path

import pygame as pg

from carrion.combat.duel import Duel, distance, forecast
from carrion.rendering.field import BLUE, GOLD, RED
from carrion.ui.controls import Settings
from carrion.ui.trim import leather

ACTIONS = ("move_mode", "strike", "skill", "guard", "wait")
COST_ACTIONS = {1: "strike", 2: "skill", 3: "guard", 5: "wall"}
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
REST = pg.Rect(284, 650, 86, 64)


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


def at(pos, spear=False):
    if pg.Rect(18, 683, 112, 32).collidepoint(pos):
        return "reset"
    if REST.collidepoint(pos):
        return "rest"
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
    unavailable = a.stamina_block("strike") or unavailable
    extra = ""
    if a.weapon in ("Sword", "Short sword"):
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
    settings=None,
):
    settings = settings or Settings()
    s.blit(leather(1280, 74), (0, 646))
    pg.draw.line(s, (84, 73, 56), (0, 646), (1280, 646))
    enemy = game.turn if side is None else side
    c = RED if enemy else BLUE
    title = "Duel over" if game.over else "Enemy turn" if enemy else "Your turn"
    label(f"ROUND {game.round:02}    /    {title.upper()}", 24, 649, 15, PAPER)
    for i in range(8):
        x = 33 + i * 20
        gem = [(x, 672), (x + 7, 679), (x, 686), (x - 7, 679)]
        pg.draw.polygon(s, GOLD if i < game.ap else (48, 39, 29), gem)
        pg.draw.polygon(s, PAPER if i < game.ap else (117, 92, 58), gem, 1)
    label(f"{game.ap} AP", 194, 668, 16, c)
    label("R   Restart", 24, 687, 14, DIM)
    a = game.fighters[0]
    hover_rest = REST.collidepoint(mouse)
    pg.draw.rect(s, (32, 43, 40), REST, border_radius=5)
    pg.draw.rect(s, GOLD if hover_rest else (92, 103, 92), REST, 1, border_radius=5)
    # Crescent moon and a star for the Rest action.
    pg.draw.circle(s, GOLD if active else DIM, (326, 666), 10)
    pg.draw.circle(s, (32, 43, 40), (330, 662), 9)
    pg.draw.circle(s, PAPER, (339, 662), 2)
    label(f"Rest [{settings.shortcut(6)}]", 327, 686, 14, PAPER if active else DIM, True)
    label(f"+{min(30, a.max_stamina - a.stamina)} STA", 327, 703, 13, BLUE if active else DIM, True)
    if active and hover_rest:
        hint = "Rest ends your turn. Recover up to 30 STA without Guard or unused AP recovery."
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
        s.blit(leather(frame.w, frame.h, bool(selected or hover)), frame)
        pg.draw.rect(s, accent if hover or selected else (68, 60, 49), frame, 1, border_radius=4)
        icon = icons()[name]
        box = icon.get_rect(midtop=(r.centerx + 5, r.top + 2))
        s.blit(icon, box)
        if not lit and not selected:
            s.fill((145, 145, 145), box, pg.BLEND_RGB_MULT)
        label(str(j + 1), r.left + 11, r.top + 12, 14, accent, True)
        cost = "2-6 AP" if j == 0 and price == "2-6 AP / hex" else price
        if j in COST_ACTIONS:
            action = COST_ACTIONS[j]
            cost = f"{price.split()[0]} AP {a.effort(action)} S"
        label(
            cost,
            r.centerx,
            r.bottom - 10,
            12 if j in COST_ACTIONS else 14,
            PAPER if lit else DIM,
            True,
        )
        if hover and active:
            hint = desc
            if j == 2:
                hint += f"   /   Range {a.skill.minimum}-{a.skill.reach}   /   2 rounds"
                if not reason:
                    hint += (
                        "   /   "
                        + forecast(a, game.fighters[1], skill=True, tiles=game.tiles).summary()
                    )
    name, price, reason, _ = actions[focus]
    key = settings.shortcut(focus)
    state = reason or ("Pick a hex" if moving and focus == 0 else "Ready")
    if not active:
        state = "Finished" if game.over else "Waiting"
    for x in (267, 1013):
        pg.draw.line(s, (104, 85, 58), (x, 654), (x, 707))
    if focus in COST_ACTIONS:
        action = COST_ACTIONS[focus]
        price += f" / {a.effort(action)} STA"
    elif focus == 4:
        price = f"+{min(game.ap * 2, a.max_stamina - a.stamina)} STA"
    if hover_rest:
        name, key, price, state = (
            "Rest",
            settings.shortcut(6),
            f"+{min(30, a.max_stamina - a.stamina)} STA",
            "End turn" if active else "Waiting",
        )
    label(name, 1040, 648, 17, GOLD, False, True)
    label(f"[{key}]    {price}", 1040, 670, 15, PAPER)
    label(state, 1040, 691, 15, RED if active and reason else DIM)
    if hint:
        pg.draw.rect(s, (21, 26, 28), (0, 620, 1280, 26))
        label(hint, 640, 633, 14 if len(hint) > 105 else 16, PAPER, True)
