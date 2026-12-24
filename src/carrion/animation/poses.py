"""Shared duel and skirmish poses. All inputs are snapshots or presentation time."""

from math import pi, sin

import pygame as pg

from carrion.animation.attacks import EDGE, STEEL, V, ramp, shaft
from carrion.combat.duel import Fighter
from carrion.combat.gear import Impact
from carrion.rendering.field import GOLD, INK, equipped
from carrion.rendering.hands import bracer, fist
from carrion.rendering.miniatures import base as plinth
from carrion.rendering.miniatures import shield
from carrion.rendering.weapons import blade, bow_frame


def defence(before: Fighter, impact: Impact | None, ranged: bool) -> str:
    if impact is None:
        if before.guard and not ranged and before.weapon != "Bow":
            return "parry"
        return "dodge"
    if impact.shield:
        return "block"
    return "stagger" if impact.hp else "brace"


def gait(f: Fighter, steps: int) -> str:
    if f.routed:
        return "panic"
    if f.bleeding or f.hp * 4 <= f.stats.hp:
        return "limp"
    return "run" if steps >= 3 else "walk"


def arms(
    side: int, s: pg.Surface, centre: V, fighter: Fighter, face: int, mode: str, p: float
) -> None:
    """Draw shoulder, elbow and grip in the fighter's facing direction."""
    lift = ramp(p, 0, 0.32)
    pulse = sin(pi * p)
    head = centre - V(0, 2)

    def sleeve(shoulder: V, elbow: V, hand: V) -> None:
        shaft(s, shoulder, elbow, (84, 64, 50), 11)
        pg.draw.circle(s, (57, 44, 36), elbow, 6)
        shaft(s, elbow, hand, (95, 86, 76), 8)
        pg.draw.line(s, (155, 143, 120), elbow - V(2, 1), hand - V(2, 1), 2)
        for fraction in (0.14, 0.76):
            cuff = elbow.lerp(hand, fraction)
            edge = (hand - elbow).rotate(90).normalize() * 4
            pg.draw.line(s, GOLD, cuff - edge, cuff + edge, 2)

    if mode == "yield":
        for sign in (-1, 1):
            shoulder = head + V(sign * 10, 0)
            elbow = shoulder + V(sign * 14, 14 - 22 * lift)
            hand = elbow + V(sign * 6, 11 - 41 * lift)
            sleeve(shoulder, elbow, hand)
            fist(s, hand, V(0, -1), sign, fighter.boss)
        return
    shoulder = head + V(face * 9, 0)
    reach = sin(pi * min(1, p * 1.4))
    if mode in ("guard", "block") and fighter.shield:
        raised = lift if mode == "guard" else (1 - ramp(p, 0.28, 0.95))
        hand = shoulder + V(face * (8 + 17 * raised - 5 * reach), 14 - 17 * raised)
        shaft(s, shoulder, hand, (96, 76, 60), 10)
        disc = shield(side, fighter.offhand == "Iron", 54 if fighter.boss else 39)
        s.blit(disc, disc.get_rect(center=hand))
    else:
        height = 25 * pulse if mode == "parry" else 12 * lift
        hand = shoulder + V(face * (15 + 8 * pulse), 10 - height)
        elbow = shoulder.lerp(hand, 0.5) + V(-face * 6, 10)
        sleeve(shoulder, elbow, hand)
        bracer(s, elbow, hand)
        angle = 65 - 118 * p if mode == "parry" else 60 - 42 * lift
        axis = V(0, -1).rotate(face * angle)
        if fighter.weapon == "Bow":
            bow_frame(s, hand, axis.rotate(90) * face)
        else:
            spear = fighter.weapon == "Spear"
            blade(
                s,
                hand,
                axis,
                49 if spear else 55 if fighter.weapon == "Claymore" else 34,
                fighter.weapon,
                fighter.boss,
                78 if spear else 0,
                facing=face,
                shoulder=shoulder,
            )
        fist(s, hand, axis, face, fighter.boss)
        if mode == "parry" and p < 0.42:
            flash = hand + axis * 22
            for angle in range(0, 360, 90):
                direction = V(1, 0).rotate(angle + 35)
                pg.draw.line(s, GOLD, flash + direction * 3, flash + direction * (7 + 20 * p), 3)


def draw_pose(
    surface: pg.Surface,
    side: int,
    fighter: Fighter,
    before: Fighter,
    feet: V,
    heading: V | None,
    clock: float,
    mode: str = "",
    p: float = 0.0,
    *,
    scale: float = 1.0,
    braced: bool | None = None,
    hide_weapon: bool = False,
    turn_time: float | None = None,
) -> None:
    """Animate in native sprite pixels with a fixed foot anchor."""
    if p < 0:
        # Anticipate contact without showing damage early.
        if mode in ("dodge", "parry", "block") and p > -0.35:
            p = (p + 0.35) / 0.35 * 0.4
        else:
            mode, p = "", 0
    elif mode in ("dodge", "parry", "block"):
        p = 0.4 + 0.6 * p
    p = max(0.0, min(1.0, p))
    face = -1 if (heading.x < 0 if heading and heading.x else side) else 1
    moving = mode in ("walk", "run", "limp", "panic")
    dying = mode == "fall"
    source = before if dying or (mode == "block" and p < 0.55) else fighter
    manual = mode in ("guard", "block", "parry", "yield", "wall") and not hide_weapon
    if mode == "block" and not source.shield:
        manual = False
    moving_shield = manual and mode in ("guard", "block") and bool(source.shield)
    sprite = equipped(
        side,
        source,
        clock,
        moving,
        heading=heading,
        braced=braced,
        hide_weapon=hide_weapon or (manual and not moving_shield),
        hide_shield=moving_shield,
        body_only=manual and (mode == "yield" or source.boss),
        gait=mode,
    )
    anchor = (137 if source.boss else 86) if source.hp else (100 if source.boss else 53)
    pulse = sin(pi * p)
    tilt = dx = dy = 0.0
    if mode == "dodge":
        dx, dy, tilt = -face * 20 * pulse, 11 * pulse, face * 24 * pulse
    elif mode in ("stagger", "brace", "block", "parry"):
        push = sin(pi * p) ** 0.65
        tilt = face * push * (24 if mode == "stagger" else 8)
        dx = -face * push * (11 if mode == "stagger" else 4)
        dy = 7 * push
    elif mode in ("rest", "wait", "slump"):
        dy = (18 if mode == "slump" else 10 if mode == "rest" else 4) * pulse
        tilt = -face * (26 if mode == "slump" else 12) * pulse
    elif mode == "limp":
        tilt = -face * (8 + 6 * sin(clock * 17))
    elif mode in ("run", "panic"):
        tilt = -face * (7 if mode == "run" else 10 + 4 * sin(clock * 23))
    elif mode == "yield":
        dy = 10 * ramp(p, 0, 0.4)
    elif mode == "fall":
        # Tip onto the side and settle into the fallen pose.
        turn = ramp(p, 0.16, 0.84)
        tilt = face * 90 * turn
        dy = 13 * ramp(p, 0, 0.22) * (1 - turn)
        if p >= 0.84:
            sprite = equipped(side, fighter, 0, heading=heading)
            anchor = 100 if fighter.boss else 53
            tilt = 0
    elif mode == "injury":
        tilt = face * 16 * pulse
        dy = 7 * pulse
    pos = V(feet)
    if tilt:
        sprite = pg.transform.rotate(sprite, tilt)
        if dying:
            anchor = sprite.get_height() / 2
            anchor += (57 if source.boss else 38) * (1 - turn) + (20 if source.boss else 5) * turn
        else:
            anchor = sprite.get_height() / 2 + (57 if source.boss else 38)
    if source.hp and not (dying and p >= 0.84):
        alpha = 1 - ramp(p, 0.55, 1) if fighter.lost else 1 - ramp(p, 0.18, 0.68) if dying else 1
        if alpha:
            active = turn_time is not None and not dying and not fighter.lost
            width = round((136 if source.boss else 88) * scale)
            plinth(surface, pos, side, width, active=active, alpha=alpha)
            if active and turn_time is not None:
                pulse = (1 - sin(2 * pi * turn_time / 1.55 + pi / 2)) / 2
                radius = width / 2 + 3 + 3 * pulse
                ring = pg.Rect(0, 0, round(radius * 2), round(radius * 0.68))
                ring.center = pos
                pg.draw.ellipse(
                    surface, (255, 205 + round(38 * pulse), 101), ring, max(2, round(2 * scale))
                )
                pos.y -= (2 + 10 * pulse) * scale
                tip = pos - V(0, (137 if source.boss else 83) * scale)
                unit = max(0.7, scale)
                for color, k in ((INK, 1.3), ((255, 211, 98), 1)):
                    pg.draw.polygon(
                        surface,
                        color,
                        [
                            tip + V(x, y) * unit * k
                            for x, y in ((-11, -10), (0, -6), (11, -10), (0, 2))
                        ],
                    )

    if not dying and source.hp:
        # Keep the belt seated on the plinth as the upper body banks.
        dy = min(4, dy * 0.3)
        if tilt:
            anchor = sprite.get_height() / 2 + (57 if source.boss else 38)
        if moving:
            dx += 2 * sin(clock * 14)
    if dying and 0.2 <= turn < 1:
        # Keep the lowest edge in contact with the board during the topple.
        rest_depth = 33 if source.boss else 21
        anchor = sprite.get_bounding_rect().bottom - rest_depth * turn
        dy = 0
    if scale != 1:
        sprite = pg.transform.smoothscale_by(sprite, scale)
    if fighter.lost:
        sprite.set_alpha(round(255 * (1 - ramp(p, 0.55, 1))))
    surface.blit(
        sprite,
        (round(pos.x + dx * scale - sprite.get_width() / 2), round(pos.y + (dy - anchor) * scale)),
    )
    # A broken shield and armour fragments follow their own short arcs.
    if mode in ("block", "stagger", "injury", "fall") and 0 < p < 1:
        if before.shield and not fighter.shield and p > 0.35:
            flight = (p - 0.35) / 0.65
            centre = (
                pos
                + V(face * (15 + 35 * flight), -38 + 38 * flight - 20 * sin(pi * flight)) * scale
            )
            radius = round(scale * 15 * (1 - ramp(flight, 0.75, 1)))
            if radius > 0:
                pg.draw.circle(surface, INK, centre, radius + 1)
                pg.draw.circle(surface, GOLD, centre, radius, max(1, round(scale * 3)))
                axis = V(radius, 0).rotate(face * flight * 380)
                pg.draw.line(surface, STEEL, centre - axis, centre + axis, max(1, round(4 * scale)))
        if before.armour and not fighter.armour and p < 0.8:
            for n in range(5):
                q = p / 0.8
                chip = (
                    pos + V((n - 2) * q * 16, -45 + 45 * q - (n % 3 + 1) * 8 * sin(pi * q)) * scale
                )
                edge = V(5, 1).rotate(n * 40 + q * 330) * scale
                pg.draw.line(surface, STEEL, chip, chip + edge, max(1, round(4 * scale)))
    if dying and 0.68 < p < 1:
        spread = (p - 0.68) / 0.32
        for sign in (-1, 1):
            for n in range(3):
                dust = (
                    pos
                    + V(sign * (17 + spread * (19 + 8 * n)), 4 - sin(pi * spread) * (4 + n * 3))
                    * scale
                )
                pg.draw.circle(surface, (177, 146, 99), dust, round((1 - spread) * 4 * scale))
    if (
        manual
        or (fighter.hp and (fighter.bleeding or fighter.routed))
        or mode in ("injury", "slump", "panic")
    ):
        overlay = pg.Surface((220, 220), pg.SRCALPHA)
        centre = V(110 + dx, 110 + dy)
        if manual:
            arms(side, overlay, centre, source, face, mode, p)
        if fighter.hp and (fighter.bleeding or mode == "injury"):
            for n in range(3):
                u = (clock * 1.8 + n / 3) % 1
                drop = centre + V(-face * (10 + 9 * u + n * 3), 5 + 38 * u * u)
                pg.draw.line(overlay, (149, 39, 42), drop, drop + V(0, 2 + u * 4), 3)
        if mode == "injury" and fighter.dismembered and not before.dismembered:
            # The lost off-hand fitting tumbles clear of the fighter.
            grip = V(110 - face * (18 + 26 * p), 110 + 36 * p * p - 14 * sin(pi * p))
            pg.draw.circle(overlay, INK, grip, 7)
            pg.draw.circle(overlay, STEEL, grip, 5)
            d = V(6, 0).rotate(420 * p)
            pg.draw.line(overlay, GOLD, grip - d, grip + d, 2)
        if mode == "panic" or fighter.routed:
            for n in (-1, 0, 1):
                ray = V(0, -1).rotate(n * 26)
                base = centre + V(0, -39) + ray * (10 + 3 * sin(clock * 15))
                pg.draw.line(overlay, GOLD, base, base + ray * 8, 3)
        if mode == "slump":
            for n in range(3):
                a = clock * 7 + n * 2 * pi / 3
                pg.draw.circle(overlay, EDGE, centre + V(19 * sin(a), -48 + 4 * sin(a + pi / 2)), 3)
        if fighter.lost:
            overlay.set_alpha(round(255 * (1 - ramp(p, 0.55, 1))))
        overlay = pg.transform.scale_by(overlay, scale)
        surface.blit(
            overlay, overlay.get_rect(center=pos - V(0, (68 if source.boss else 38) * scale))
        )
