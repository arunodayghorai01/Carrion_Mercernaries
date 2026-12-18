"""One shared set of actions for keyboard, pointer and tooltips."""

import pygame as pg

from carrion.combat.duel import Duel, distance, forecast
from carrion.rendering.field import BLUE, GOLD, INK, RED

ACTIONS = ("move_mode", "strike", "skill", "guard", "wait")
KEYS = ("1", "2 / A", "3 / S", "4 / G", "5 / Space")
SLOTS = [pg.Rect(258 + 204 * i, 622, 204, 98) for i in range(5)]
PAPER = (244, 232, 206)
DIM = (157, 158, 148)


def layout(spear):
    return [pg.Rect(258 + 170 * i, 622, 170, 98) for i in range(6)] if spear else SLOTS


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
            f"{a.weapon}   /   Reach {a.arm.reach}   /   {forecast(a, b).summary()}" + extra,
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


def symbol(s, j, x, y, c, bow):
    d = pg.draw

    def line(points, w=3):
        d.lines(s, c, False, [(x + a, y + b) for a, b in points], w)

    if j == 5:
        for dx in (-9, 0, 9):
            line([(dx, 14), (dx, -14)], 2)
            line([(dx - 3, -6), (dx, -14), (dx + 3, -6)], 2)
    elif j == 0:
        for dx, dy in [(-7, 4), (6, -5)]:
            d.ellipse(s, c, (x + dx - 4, y + dy - 9, 9, 14))
            d.ellipse(s, c, (x + dx - 3, y + dy + 7, 7, 5))
    elif j == 1 and not bow:
        line([(-13, 13), (11, -11)], 4)
        line([(-12, 0), (0, 12)])
        line([(4, -11), (14, -14), (11, -4)])
    elif j == 1:
        line([(-10, -14), (0, -8), (4, 0), (0, 8), (-10, 14)])
        line([(-13, 0), (14, 0), (9, -5)])
        line([(-10, -14), (-10, 14)], 1)
    elif j == 2:
        line(
            [(0, -17), (4, -4), (15, 0), (4, 4), (0, 17), (-4, 4), (-15, 0), (-4, -4), (0, -17)], 2
        )
        d.circle(s, c, (x, y), 3)
    elif j == 3:
        line([(0, -15), (13, -10), (11, 5), (0, 16), (-11, 5), (-13, -10), (0, -15)])
        line([(0, -9), (0, 10)], 2)
    else:
        line([(-13, -12), (0, 0), (-13, 12)])
        line([(0, -12), (13, 0), (0, 12)])


def draw(s, label, game, mouse, active, can_move, moving, hint):
    pg.draw.rect(s, INK, (0, 620, 1280, 100))
    pg.draw.line(s, GOLD, (0, 620), (1280, 620), 2)
    c = RED if game.turn else BLUE
    title = "Duel over" if game.over else "Enemy turn" if game.turn else "Your turn"
    label(f"ROUND {game.round:02}    /    {title.upper()}", 24, 633, 15, PAPER)
    for i in range(8):
        pg.draw.rect(s, c if i < game.ap else (59, 64, 65), (25 + i * 20, 666, 16, 10))
    label(f"{game.ap} AP", 194, 659, 16, c)
    label("R   Restart", 24, 687, 14, DIM)
    a = game.fighters[0]
    for j, (name, price, reason, desc) in enumerate(entries(game, can_move)):
        r = layout(a.weapon == "Spear")[j]
        hover = r.collidepoint(mouse)
        lit = active and not reason
        accent = (BLUE if j == 0 else GOLD) if lit else DIM
        if hover or (moving and j == 0):
            pg.draw.rect(s, (34, 55, 55) if j == 0 else (51, 46, 36), r)
            pg.draw.line(s, accent, r.topleft, r.topright, 4)
        pg.draw.line(s, (65, 67, 63), (r.x, 637), (r.x, 705))
        symbol(s, j, r.x + 30, 670, accent, a.weapon == "Bow")
        label((KEYS[j] if j < 5 else "6 / W") + "    /    " + price, r.x + 57, 632, 14, accent)
        label(name, r.x + 57, 654, 16 if a.weapon == "Spear" else 19, PAPER if lit else DIM)
        label(
            (reason or ("Pick a hex" if j == 0 and moving else "Ready"))
            if active
            else "Waiting"
            if not game.over
            else "Finished",
            r.x + 57,
            683,
            13,
            accent,
        )
        if hover and active:
            if a.wall and j == 5:
                hint = "Braced. Each approach rolls 90% to hit and 70% to push back 1 hex. Guard or end turn."
            else:
                hint = desc
            if j == 2:
                hint += f"   /   Range {a.skill.minimum}-{a.skill.reach}   /   2 rounds"
                if not reason:
                    hint += "   /   " + forecast(a, game.fighters[1], skill=True).summary()
    if hint:
        pg.draw.rect(s, (21, 26, 28), (0, 587, 1280, 33))
        label(hint, 640, 603, 14 if len(hint) > 105 else 16, PAPER, True)
