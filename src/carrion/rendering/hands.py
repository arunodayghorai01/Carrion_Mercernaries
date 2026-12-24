"""Original leather glove sprites in grip-local coordinates, painted at 4x scale."""

from functools import lru_cache

import pygame as pg

V = pg.Vector2
INK = (31, 21, 17)
HIDE = (104, 64, 41)
SEAM = (58, 34, 25)
LIGHT = (214, 175, 126)


@lru_cache(maxsize=4)
def glove(left: bool, support: bool) -> pg.Surface:
    # The hilt runs vertically through (32, 32), with the guard above the index.
    s = pg.Surface((64, 64), pg.SRCALPHA)
    poly = pg.draw.polygon
    poly(s, INK, [(5, 22), (16, 9), (41, 7), (56, 16), (55, 43), (45, 55), (21, 56), (6, 45)])
    poly(s, HIDE, [(9, 23), (19, 13), (42, 12), (51, 20), (46, 48), (25, 52), (10, 42)])
    # Four bent fingers. The little finger is shorter and curls under the palm.
    for i, (x, y, w) in enumerate(((22, 8, 32), (21, 19, 35), (20, 30, 33), (21, 41, 28))):
        pg.draw.rect(s, INK, (x - 2, y - 2, w + 4, 15), border_radius=6)
        pg.draw.rect(s, (149 - i * 9, 94 - i * 5, 57 - i * 4), (x, y, w, 10), border_radius=4)
        pg.draw.line(s, LIGHT, (x + 5, y + 2), (x + w - 6, y + 2), 3)
        pg.draw.line(s, HIDE, (x + w - 8, y + 5), (x + w - 9, y + 9), 3)
        pg.draw.line(s, SEAM, (x + 3, y + 8), (x + w - 5, y + 9), 2)
    # Thumb crosses the curled index and middle fingers from the opposite side.
    thumb = [(8, 26), (12, 13), (20, 8), (40, 21), (42, 28), (35, 35), (19, 27), (14, 38)]
    poly(s, (162, 101, 60), thumb)
    pg.draw.lines(s, INK, True, thumb, 4)
    pg.draw.lines(s, LIGHT, False, [(12, 23), (18, 13), (34, 22)], 4)
    pg.draw.line(s, HIDE, (26, 28), (32, 21), 3)
    if support:
        s.fill((218, 222, 230, 255), special_flags=pg.BLEND_RGBA_MULT)
    return pg.transform.flip(s, left, False).premul_alpha()


def fist(
    s: pg.Surface, grip: V, axis: V, facing: int, boss: bool = False, support: bool = False
) -> None:
    pic = glove(facing < 0, support)
    angle = -V(0, -1).angle_to(axis)
    turned = pg.transform.rotozoom(pic, angle, 0.31 if boss else 0.23)
    s.blit(turned, turned.get_rect(center=grip), special_flags=pg.BLEND_PREMULTIPLIED)


def bracer(s: pg.Surface, elbow: V, hand: V) -> None:
    """Taper the leather sleeve from the elbow to a brass-edged wrist."""
    delta = hand - elbow
    if delta.length_squared() < 4:
        return
    normal = delta.normalize().rotate(90)
    if normal.y > 0:
        normal = -normal
    for width, color in ((6, INK), (5, (65, 44, 33)), (3.5, (98, 72, 53))):
        a, b = normal * width, normal * (width * 0.72)
        pg.draw.polygon(s, color, [elbow + a, hand + b, hand - b, elbow - a])
    pg.draw.aaline(s, (188, 143, 94), elbow + normal * 3, hand + normal * 2)
    for fraction in (0.18, 0.68):
        mid = elbow.lerp(hand, fraction)
        pg.draw.line(s, INK, mid - normal * 4, mid + normal * 4, 3)
        pg.draw.line(s, (164, 131, 82), mid - normal * 2, mid + normal * 4, 1)
