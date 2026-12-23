from carrion.rendering.miniatures import base, shield

"""Weapon-specific attack tracks. All coordinates are relative to world-space feet."""

import math
from dataclasses import dataclass

import pygame as pg

from carrion.combat.duel import Fighter
from carrion.rendering.field import GOLD, INK, RED, equipped

V = pg.Vector2
D = pg.draw
STEEL = (175, 197, 204)
EDGE = (255, 242, 203)
WOOD = (142, 86, 49)
STEP = 0.19
WALL_DRIVE = 0.30
WALL_RECOVERY = 0.38


@dataclass(frozen=True)
class Track:
    seconds: float
    contact: float
    # Blade angles relative to the line to the target, at wind-up and follow-through.
    wind: float
    finish: float


TRACKS = {
    "Short sword": (Track(0.70, 0.46, -122, 54), Track(0.90, 0.51, -105, -85)),
    "Sword": (Track(0.79, 0.48, -143, 68), Track(1.06, 0.61, 50, -22)),
    "Spear": (Track(0.76, 0.48, -12, 5), Track(1.04, 0.57, 16, -4)),
    "Axe": (Track(0.90, 0.53, -114, 61), Track(1.18, 0.60, -164, 79)),
    "Mace": (Track(0.85, 0.49, -103, 45), Track(1.15, 0.59, -136, 32)),
    "Bow": (Track(0.91, 0.67, 0, 0), Track(1.30, 0.76, 0, 0)),
}


def track(f: Fighter, skill: bool) -> Track:
    return TRACKS[f.weapon][int(skill)]


def ramp(t: float, a: float, b: float) -> float:
    x = max(0, min(1, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def angle(t: float, tr: Track, weapon: str, special: bool) -> float:
    h = tr.contact
    if weapon == "Sword" and special:
        # High false cut, pull back low, drive the point through the opening.
        return (
            -80
            + 68 * ramp(t, 0, 0.21)
            + 62 * ramp(t, 0.23, 0.39)
            - 50 * ramp(t, 0.42, h)
            - 22 * ramp(t, h, 0.70)
            - 58 * ramp(t, 0.73, 1)
        )
    if weapon == "Short sword" and special:
        return -68 - 55 * ramp(t, 0, 0.38) + 55 * ramp(t, 0.62, 1)
    return (
        -75
        + (tr.wind + 75) * ramp(t, 0, h * 0.57)
        - tr.wind * ramp(t, h * 0.57, h)
        + tr.finish * ramp(t, h, h + 0.14)
        - (75 + tr.finish) * ramp(t, h + 0.16, 1)
    )


def shaft(s, one, two, col, width):
    D.line(s, INK, one, two, width + 3)
    D.line(s, col, one, two, width)


def blade(s, grip, axis, length, weapon, boss, pole=0):
    side = axis.rotate(90)
    tip = grip + axis * length
    if weapon in ("Sword", "Short sword", "Spear"):
        spear = weapon == "Spear"
        base = tip - axis * 22 if spear else grip + axis * 6
        shaft(s, grip - axis * (pole - length if spear else 10), base, WOOD, 5)
        w = 8 if boss else 5
        points = [
            base - side * w,
            tip - axis * 9 - side * (w - 2),
            tip,
            tip - axis * 9 + side * (w - 2),
            base + side * w,
        ]
        D.polygon(s, (146, 153, 161) if boss else STEEL, points)
        D.polygon(s, EDGE, [base, points[0], points[1], tip])
        D.lines(s, INK, True, points, 2)
        if not spear:
            shaft(s, base - side * (w + 6), base + side * (w + 6), GOLD, 4)
    else:
        shaft(s, grip - axis * 10, tip, WOOD, 5)
        if weapon == "Mace":
            D.circle(s, INK, tip, 14)
            D.circle(s, STEEL, tip, 11)
            for d in (-5, 0, 5):
                D.line(s, INK, tip + side * d - axis * 10, tip + side * d + axis * 10, 2)
        else:
            points = [
                tip + axis * a + side * b
                for a, b in [(-6, -7), (6, -8), (13, 14), (6, 19), (-10, 20), (-15, 16)]
            ]
            D.polygon(s, STEEL, points)
            D.lines(s, INK, True, points, 2)
            D.lines(s, EDGE, False, points[2:], 3)


def wall_timing(elapsed: float, entry: int, pushed: bool) -> tuple[float, float]:
    """Return route progress and seconds relative to spear contact."""
    phase = elapsed - (entry - 1) * STEP - WALL_DRIVE
    if phase < -WALL_DRIVE:
        step = elapsed / STEP
    elif phase < 0:
        step = entry + phase / WALL_DRIVE
    else:
        step = entry + pushed * ramp(phase, 0, 0.26)
    return step / (entry + pushed), phase


def spearwall_thrust(s: pg.Surface, feet: V, goal: V, phase: float, hit: bool) -> None:
    """Pivot from the braced grip and slide a rigid spear through the hand."""
    facing = 1 if goal.x > feet.x else -1
    shoulder = feet + V(11 * facing, -39)
    rest = feet + V(20 * facing, -34)
    upright = V(7 * facing, -40).normalize().rotate(20 * facing)
    aim = (goal - shoulder).normalize()
    if not hit:
        aim = aim.rotate(26 * facing)
    lower = ramp(phase, -WALL_DRIVE, -0.06) * (1 - ramp(phase, 0.11, WALL_RECOVERY))
    draw = ramp(phase, -WALL_DRIVE, -0.16) * (1 - ramp(phase, -0.16, 0))
    drive = ramp(phase, -0.16, 0) * (1 - ramp(phase, 0.04, 0.29))
    turn = (upright.angle_to(aim) + 180) % 360 - 180
    axis = upright.rotate(turn * lower)
    grip = rest.lerp(shoulder + aim * (13 - 10 * draw + 19 * drive), lower)
    reach = min(77, goal.distance_to(shoulder) - 32)
    length = 50 + (reach - 50) * drive - 8 * draw
    elbow = shoulder.lerp(grip, 0.5) + V(-5 * facing, 9) * (1 - drive)
    shaft(s, shoulder, elbow, STEEL, 7)
    shaft(s, elbow, grip, STEEL, 7)
    blade(s, grip, axis, length, "Spear", False, pole=82)
    D.circle(s, INK, grip, 6)
    D.circle(s, STEEL, grip, 4)


def bow(s, hand, direction, goal, t, special, hit):
    h = TRACKS["Bow"][int(special)].contact
    release = h - 0.28
    side = direction.rotate(90)
    draw = ramp(t, 0.02, release - 0.09) * (1 - ramp(t, release - 0.02, release + 0.035))
    nock = hand - direction * (13 + draw * (23 if special else 15))
    tips = [hand - direction * 14 + side * k * 31 for k in (-1, 1)]
    D.lines(s, EDGE, False, [tips[0], nock, tips[1]], 2)
    D.lines(
        s,
        WOOD,
        False,
        [tips[0], hand - side * 16, hand + direction * 3, hand + side * 16, tips[1]],
        5,
    )
    if special and 0.18 < t < release:
        D.circle(s, GOLD, goal, round(23 - 12 * draw), 2)
        for k in (-1, 1):
            D.line(s, GOLD, goal + side * k * 7, goal + side * k * 19, 2)
    if t < h or not hit:
        p = max(0, (t - release) / (h - release))
        start = hand + direction * 12
        tip = nock + direction * 46 if t < release else start + (goal - start) * p
        if not hit:
            tip += side * (p * 37)
        tip.y -= math.sin(min(p, 1) * math.pi) * (4 if special else 14)
        tail = tip - direction * 39
        D.line(s, GOLD if special else EDGE, tail, tip, 3)
        D.polygon(
            s,
            STEEL,
            [tip + direction * 6, tip - direction * 4 + side * 4, tip - direction * 4 - side * 4],
        )
        for k in (-1, 1):
            D.line(s, RED, tail, tail - direction * 6 + side * k * 4, 3)
    if t >= h:
        # Reach behind the shoulder, draw a fresh shaft and seat it on the string.
        reload = ramp(t, h, 1)
        grip = nock - direction * (52 * math.sin(reload * math.pi))
        grip.y -= 30 * math.sin(reload * math.pi)
        if reload > 0.26:
            axis = direction.rotate(
                -62 * (1 - ramp(reload, 0.26, 1)) * (1 if direction.x >= 0 else -1)
            )
            D.line(s, EDGE, grip, grip + axis * 46, 3)
            D.line(s, RED, grip, grip - axis * 7, 4)
        return grip
    return nock


def animate(
    s: pg.Surface, i: int, f: Fighter, feet: V, target: V, t: float, special: bool, hit: bool
):
    """Draw the attacker's legs, torso, arms, shield and weapon on independent tracks."""
    tr = track(f, special)
    h = tr.contact
    t = max(0, min(1, t))
    boss = f.boss
    w = f.weapon
    bash = special and w == "Short sword"
    heavy = special and w in ("Axe", "Mace")
    arch = w == "Bow"
    delta = target - feet
    facing = -1 if delta.x < 0 or (delta.x == 0 and i) else 1
    ground = delta + V(0, 38)
    advance = ground.normalize()
    wind = ramp(t, 0, h * 0.55) * (1 - ramp(t, h * 0.58, h))
    drive = ramp(t, h * 0.55, h) * (1 - ramp(t, h + 0.09, 1))
    stride = {"Short sword": 36, "Sword": 30, "Axe": 33, "Mace": 35, "Spear": 46, "Bow": 0}[w]
    if bash:
        stride = 49
    if w == "Spear" and special:
        stride = 75
    if arch:
        wind = 0
    step = advance * (min(stride, delta.length() * 0.49) * drive - 11 * wind)
    step.y += wind * (9 if heavy else 3) + drive * (7 if heavy else 0)
    foot = feet + step
    body = equipped(i, f, 0, heading=ground, body_only=True)
    anchor = 137 if boss else 86
    # A tabletop piece pivots over its brass rim, then slides into contact.
    lean = facing * (9 * drive - 6 * wind)
    base(s, foot, i, 132 if boss else 88)
    chest = pg.transform.rotate(body, -lean)
    offset = V(0, body.get_height() / 2 - anchor).rotate(lean)
    s.blit(chest, chest.get_rect(center=foot + offset))
    shoulder = foot + V(lean, -52 if boss else -40)
    aim = (target - shoulder).normalize()
    forward = V(abs(aim.x), aim.y)

    def axis_at(p):
        axis = forward.rotate(angle(p, tr, w, special))
        axis.x *= facing
        return axis

    axis = axis_at(t)
    skin = (82, 78, 90) if boss else STEEL
    hand = shoulder + V(facing * (19 - 11 * wind + 12 * drive), -18 * wind + 5)
    if heavy:
        hand.y -= 16 * wind
    if w != "Spear" and not bash and not arch:
        hand = hand.lerp(shoulder + aim * 28, drive)
    if w == "Sword" and special:
        hand += V(facing * 14, -14) * math.sin(min(1, t / 0.38) * math.pi)
        hand += aim * 10 * drive
    if w == "Spear":
        hand = shoulder + aim * (16 - 20 * wind + 22 * drive)
    if bash:
        hand = shoulder + V(-facing * 26, -12)
    if arch:
        hand = shoulder + aim * 28
    elbow = shoulder.lerp(hand, 0.5) + V(-facing * 7, 10)
    for a, b in [(shoulder, elbow), (elbow, hand)]:
        shaft(s, a, b, skin, 10 if boss else 7)
    if arch:
        nock = bow(s, hand, aim, target, t, special, hit)
        shaft(s, shoulder + V(-facing * 12, 7), nock, skin, 6)
    else:
        length = {
            "Sword": 48,
            "Short sword": 52 if boss else 39,
            "Mace": 36,
            "Axe": 39,
            "Spear": 82,
        }[w]
        pole = 0
        if w == "Spear":
            # Slide the shaft through the grip, keeping total length constant.
            contact_hand = feet + advance * min(stride, delta.length() * 0.49) + V(facing * 9, -40)
            extension = max(26, (target - contact_hand).length() - 38)
            pole = extension + 44
            length = extension - 30 * wind
            shaft(s, shoulder + V(-facing * 12, 6), hand - axis * 25, skin, 7)
        elif not bash and h - 0.11 < t < h + 0.14:
            for n in range(3):
                r = length - n * 4
                trail = [hand + axis_at(t - k * 0.012) * r for k in range(10 - n * 2)]
                D.lines(s, (GOLD if special else EDGE) if n == 0 else STEEL, False, trail, 3 - n)
        blade(s, hand, axis, length, w, boss, pole)
        if heavy and hit and h <= t < h + 0.21:
            spread = (t - h) / 0.21
            if w == "Mace":
                for k in (0, 1):
                    r = int(12 + 42 * spread + k * 9)
                    D.ellipse(s, GOLD, (target.x - r, target.y - r // 2, r * 2, r), 2)
            else:
                for k in (-1, 0, 1):
                    ray = aim.rotate(k * 27)
                    D.line(s, GOLD, target + ray * 8, target + ray * (14 + spread * 36), 3)
    D.circle(s, INK, hand, 8 if boss else 5)
    D.circle(s, skin, hand, 6 if boss else 3)
    if f.shield:
        loc = shoulder + V(-facing * 14, 9)
        if bash:
            loc = shoulder + aim * (15 + 30 * drive - 12 * wind)
            shaft(s, shoulder, loc, skin, 12)
            if h - 0.08 < t < h + 0.13:
                D.circle(s, GOLD, loc, int(24 + 105 * (t - h + 0.08)), 2)
        disc = shield(i, f.offhand == "Iron", 56 if boss else 44 if bash else 38)
        s.blit(disc, disc.get_rect(center=loc))


def scaled_attack(
    surface: pg.Surface,
    side: int,
    fighter: Fighter,
    feet: V,
    goal: V,
    phase: float,
    special: bool,
    hit: bool,
    scale: float,
) -> None:
    """Render the duel rig in local coordinates, including long-range projectile travel."""
    ratio = scale * (68 / 174 if fighter.boss else 49 / 96)
    delta = (goal - feet) / ratio
    if not delta.length_squared():
        return
    margin = 180
    origin = V(margin - min(0, delta.x), margin - min(0, delta.y))
    size = (2 * margin + math.ceil(abs(delta.x)), 2 * margin + math.ceil(abs(delta.y)))
    layer = pg.Surface(size, pg.SRCALPHA)
    animate(layer, side, fighter, origin, origin + delta - V(0, 38), phase, special, hit)
    bounds = layer.get_bounding_rect()
    if not bounds:
        return
    scaled = pg.transform.smoothscale(
        layer.subsurface(bounds),
        (max(1, round(bounds.w * ratio)), max(1, round(bounds.h * ratio))),
    )
    surface.blit(scaled, feet + (V(bounds.topleft) - origin) * ratio)
