"""Bake original Z-up environment meshes to transparent orthographic sprites."""

import json
from math import cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np
import pygame as pg

ROOT = Path(__file__).parent
SCALE = 2
Point = tuple[float, float, float]
TIMBER = (112, 70, 39)
CHAR = (65, 49, 41)
IRON = (57, 55, 49)
STONE = (145, 133, 112)
LEAF = (95, 118, 51)


class Mesh:
    def __init__(self, seed: int):
        self.r = Random(seed)
        self.faces = []

    def face(self, points, color, grain=1):
        for i in range(1, len(points) - 1):
            self.faces.append(
                (np.array([points[0], points[i], points[i + 1]], float), color, grain)
            )

    def beam(self, start: Point, end: Point, width, depth, color=CHAR):
        a, b = np.array(start, float), np.array(end, float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, [0, 1, 0] if abs(d[1]) < 0.99 else [1, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(d, u) * depth / 2
        u *= width / 2
        ring = [u + v, u - v, -u - v, -u + v]
        self.face(a + ring, color, 2)
        self.face(b + ring, color, 2)
        for i, p in enumerate(ring):
            q = ring[i - 1]
            self.face([a + p, a + q, b + q, b + p], color, 2)

    def mound(self, x, y, z, w, h, col, leaf=False):
        r = self.r
        n = 10 if leaf else 7
        previous = None
        for level, scale in [(0, 0.8), (0.35, 1), (0.77, 0.64), (1, 0.14)]:
            ring = []
            for i in range(n):
                a = tau * (i + 0.18 * level) / n
                radius = w * scale * r.uniform(0.72, 1.22)
                ring.append(
                    (
                        x + cos(a) * radius,
                        y + sin(a) * radius,
                        z + h * (level + r.uniform(-0.07, 0.07)),
                    )
                )
            if previous:
                for i in range(n):
                    c = np.array(col) * r.uniform(0.77, 1.12)
                    self.face(
                        [ring[i - 1], ring[i], previous[i], previous[i - 1]], c, 3 if leaf else 1
                    )
            previous = ring
        self.face(ring, col, 3 if leaf else 1)

    def pine(self):
        self.beam((0, 0, 0), (0, 0, 100), 8, 8, TIMBER)
        for j in range(6):
            z = 14 + j * 13
            tip = (0, 0, z + 42)
            ring = []
            for i in range(32):
                a = tau * i / 32
                radius = (36 - j * 4) * self.r.uniform(0.68, 1.12)
                ring.append((cos(a) * radius, sin(a) * radius, z + self.r.uniform(-6, 6)))
            for i in range(32):
                colour = (49 + j * 5, 85 + j * 6, 54 + j * 3)
                self.face([ring[i - 1], ring[i], tip], colour, 3)

    def tree(self):
        r = self.r
        self.beam((0, 0, 0), (-3, 0, 53), 12, 11, TIMBER)
        for i in range(9):
            a = tau * i / 9
            x, y = 26 * cos(a), 24 * sin(a)
            self.beam((0, 0, 7), (x * 0.65, y * 0.65, 0), 4, 5, CHAR)
            self.beam((0, 0, 21), (x, y, 52), 5, 5, TIMBER)
            self.mound(x, y, r.randrange(32, 47), 20, 32, LEAF, True)
        for x, y in [(-11, 7), (10, 9), (-8, -13), (8, -8), (0, 0)]:
            self.mound(x, y, 58 if x else 71, 22, 33, (111, 133, 57), True)

    def peak(self, hill=False):
        for x, y, w, h in [(-19, -6, 22, 38), (9, 0, 30, 70), (26, 9, 15, 31), (-12, 20, 17, 22)]:
            self.mound(
                x, y, 0, w, h * 0.18 if hill else h, (181, 159, 93) if hill else (139, 137, 124)
            )
        for _ in range(18):
            r = self.r
            self.mound(
                r.uniform(-34, 34), r.uniform(13, 23), 0, r.uniform(2, 6), r.uniform(3, 7), STONE
            )

    def wagon(self, wreck=False):
        for sign in [-1, 1]:
            y = sign * 22
            self.beam((-64, y, 14), (78, y, 14), 6, 5, TIMBER)
            for j in range(4):
                self.beam(
                    (-60, y, 18 + j * 5),
                    (55, y, 18 + j * (1 if wreck else 5)),
                    4,
                    4,
                    (163, 105, 54),
                )
            for x in [-52, -14, 23, 51]:
                self.beam((x, y + sign * 3, 13), (x, y + sign * 3, 24 if wreck else 36), 4, 3, CHAR)
            for x in [-40, 38]:
                z = 6 if wreck and x > 0 else 16

                def rim(a: float, x=x, y=y, z=z, sign=sign):
                    return (x + 16 * cos(a), y + sign * 7, z + 16 * sin(a))

                for j in range(16):
                    if wreck and x > 0 and j in range(2, 9):
                        continue
                    angle = tau * j / 16
                    self.beam(rim(angle), rim(angle + tau / 16), 3, 4, IRON)
                    if j % 2 == 0:
                        self.beam((x, y + sign * 7, z), rim(angle), 2, 3, (191, 126, 62))
                self.beam((x, y, z), (x, y + sign * 12, z), 7, 7, TIMBER)
        for j in range(11):
            x = -58 + j * 11
            self.beam(
                (x, -22, 15), (x, 22, 16 + self.r.randrange(18 if wreck else 1)), 10, 10, TIMBER
            )
        if wreck:
            for i in range(8):
                x = self.r.randint(-55, 48)
                self.beam(
                    (x, -16, 16),
                    (x + self.r.randint(-28, 28), 19, self.r.randint(20, 46)),
                    5,
                    7,
                    TIMBER,
                )
            return
        for x in range(-60, 56, 5):
            color = CHAR if x % 25 == 15 else (212, 184, 136)
            for i in range(10):

                def arch(t, x=x):
                    return (x, 25 * cos(t), 32 + 29 * sin(t))

                a = tau * i / 20
                self.face(
                    [arch(a), arch(a + tau / 20), arch(a + tau / 20, x + 5), arch(a, x + 5)], color
                )

    def ruin(self):
        r = self.r
        self.face([(-69, -38, 1), (69, -38, 1), (69, 38, 1), (-69, 38, 1)], (58, 49, 42))
        for x in [-68, 65]:
            for y in range(-34, 34, 12):
                for n in range(r.randrange(2, 7)):
                    self.beam((x, y, n * 9), (x, y + 11, n * 9), 8, 10, STONE)
        for y in [-36, 36]:
            for x in range(-64, 64, 16):
                if y > 0 and -20 <= x <= 5:
                    continue
                for n in range(r.randrange(3, 6 if y > 0 else 8)):
                    self.beam(
                        (x, y, n * 9),
                        (x + 15, y, n * 9),
                        8,
                        10,
                        np.array(STONE) * r.uniform(0.83, 1.1) * (1 - n * 0.09),
                    )
            for x in [-66, -21, 13, 66]:
                self.beam((x, y, 0), (x, y, 52), 6, 6)
            self.beam((-66, y, 46), (-19, y, 46), 6, 6)
            self.beam((10, y, 42), (67, y, 42), 6, 6)
        for x in [-66, -38, 15, 66]:
            self.beam((x, -39, 49), (x, 0, 87), 6, 6)
            self.beam((x, 0, 87), (x, 39, 48), 5, 6)
        self.beam((-70, 0, 87), (-27, 0, 87), 6, 6)
        for i in range(7):
            self.beam((39, -16, 46 + i * 7), (58, -16, 46 + i * 7), 6, 17, (122, 86, 64))
        for _ in range(32):
            self.mound(
                r.randrange(-77, 78),
                r.randrange(-33, 46),
                0,
                r.randrange(3, 10),
                r.randrange(5, 15),
                r.choice([CHAR, STONE]),
            )
        for _ in range(9):
            self.beam(
                (r.randrange(-63, 64), 0, 6), (r.randrange(-65, 66), 25, r.randrange(10, 49)), 5, 7
            )

    def bake(self, name: str, w: int, h: int, foot: int, yaw: float):
        # Orthographic projection and per-pixel depth, with object-space grain.
        W, H = w * SCALE, h * SCALE
        depth = np.full((W, H), -np.inf)
        pixels = np.zeros((W, H, 4), dtype=np.uint8)
        r = np.random.default_rng(19)
        grain = r.normal(0, 1, (128, 128))
        rotation = np.array([[cos(yaw), sin(yaw), 0], [-sin(yaw), cos(yaw), 0], [0, 0, 1]])
        for pts, col, mat in self.faces:
            xyz = pts @ rotation
            x, y, z = xyz.T
            u, v = (x + w / 2) * SCALE, (y * 0.55 - z * 0.835 + h - foot) * SCALE
            d = y * 0.835 + z * 0.55
            box = np.s_[
                max(0, int(min(u))) : max(0, min(W, int(max(u)) + 1)),
                max(0, int(min(v))) : max(0, min(H, int(max(v)) + 1)),
            ]
            buf = depth[box]
            det = (u[1] - u[0]) * (v[2] - v[0]) - (u[2] - u[0]) * (v[1] - v[0])
            if not buf.size or abs(det) < 1e-6:
                continue
            i, j = np.indices(buf.shape)
            a = i + box[0].start - u[0] + 0.5
            b = j + box[1].start - v[0] + 0.5
            l = (a * (v[2] - v[0]) - b * (u[2] - u[0])) / det
            m = (b * (u[1] - u[0]) - a * (v[1] - v[0])) / det
            dz = d[0] + l * (d[1] - d[0]) + m * (d[2] - d[0])
            keep = (l >= 0) & (m >= 0) & (l + m <= 1) & (dz > buf)
            if not keep.any():
                continue
            buf[keep] = dz[keep]
            n = np.cross(xyz[1] - xyz[0], xyz[2] - xyz[0])
            n *= np.sign(n @ [0, 0.835, 0.55]) / np.linalg.norm(n)
            light = 0.72 + 0.47 * (n @ [-0.65, 0.12, 0.75])
            X, Y, Z = (
                pts[0] + l[keep, None] * (pts[1] - pts[0]) + m[keep, None] * (pts[2] - pts[0])
            ).T

            def noise(freq, X=X, Y=Y, Z=Z):
                return grain[
                    ((X + 0.63 * Y) * freq).astype(int) % 128,
                    ((Z + 0.45 * Y) * freq).astype(int) % 128,
                ]

            texture = noise(1.5) * 11 + noise(0.25) * 7
            if mat == 2:
                texture += np.sin(Z * 3 + 0.25 * X + Y) * 10
            if mat == 3:
                texture += noise(0.55) * 13 + noise(0.9) * 9
            color = np.array(col) * max(0.37, light) + texture[:, None]
            pixels[box][keep, :3] = np.clip(color, 0, 255)
            pixels[box][keep, 3] = 255
        source = pg.image.frombytes(pixels.transpose(1, 0, 2).tobytes(), (W, H), "RGBA")
        pg.image.save(pg.transform.smoothscale(source, (w, h)), ROOT / (name + ".png"))
        return [w // 2, h - foot]


def main():
    anchors = {}
    for name, builder, w, h, foot, yaw in [
        ("pine", "pine", 94, 132, 23, 0.14),
        ("oak", "tree", 120, 134, 27, 0),
        ("peak", "peak", 126, 108, 35, 0.12),
        ("hill", "peak", 126, 71, 35, 0.1),
        ("wagon", "wagon", 198, 114, 39, -0.26),
        ("wreck", "wagon", 198, 100, 39, -0.26),
        ("ruin", "ruin", 212, 168, 54, -0.23),
    ]:
        mesh = Mesh(49)
        if name in ("hill", "wreck"):
            getattr(mesh, builder)(True)
        else:
            getattr(mesh, builder)()
        anchors[name] = mesh.bake(name, w, h, foot, yaw)
    (ROOT / "anchors.json").write_text(json.dumps(anchors, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
