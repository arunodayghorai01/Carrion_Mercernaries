"""Draw the supplied environment illustrations without altering the source files."""

from functools import cache
from pathlib import Path
from random import Random

import pygame as pg

ROOT = Path(__file__).resolve().parents[3] / "assets/environment/concepts"


PIECES = (
    "terrain/grass-meadow",
    "terrain/river",
    "terrain/mud",
    "terrain/forest-floor",
    "terrain/rocky-ground",
    "terrain/road-straight",
    "landforms/hills",
    "landforms/mountain",
    "rocks/boulder",
    "rocks/outcrop",
    "vegetation/broadleaf-tree",
    "vegetation/dead-tree",
    "vegetation/pine-tree",
    "vegetation/ferns",
    "vegetation/shrub",
    "vegetation/reeds",
    "structures/ruined-cottage",
    "structures/ruined-farmhouse",
    "props/covered-cart",
    "props/broken-cart",
)
CELL = 288


@cache
def sheet() -> pg.Surface:
    return pg.image.load(ROOT.parent / "battlefield.png")


@cache
def art(name: str) -> pg.Surface | None:
    """Prefer the shared packaged sheet and retain a concept fallback."""
    try:
        if name in PIECES and (ROOT.parent / "battlefield.png").is_file():
            i = PIECES.index(name)
            return sheet().subsurface((i % 4 * CELL, i // 4 * CELL, CELL, CELL))
        source = pg.image.load(ROOT / (name + ".png"))
    except (OSError, pg.error):
        return None
    bounds = source.get_bounding_rect(min_alpha=35)
    if not bounds:
        return None
    size = bounds.fit((0, 0, 540, 540)).size
    return pg.transform.smoothscale(source.subsurface(bounds), size)


@cache
def sprite(name: str, width: int, height: int, mirror: bool) -> pg.Surface | None:
    image = art(name)
    if image is None:
        return None
    scaled = pg.transform.smoothscale(image, (width, height))
    return pg.transform.flip(scaled, True, False) if mirror else scaled


@cache
def shadow(width: int) -> pg.Surface:
    h = max(8, width // 3)
    layer = pg.Surface((width, h), pg.SRCALPHA)
    for i in range(12):
        pg.draw.ellipse(
            layer, (23, 19, 12, i * 12), layer.get_rect().inflate(-i * width // 21, -i * h // 19)
        )
    return layer


def draw(
    s: pg.Surface,
    name: str,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mirror: bool = False,
    foot: float = 0.81,
    shade: bool = True,
) -> bool:
    image = sprite(name, w, h, mirror)
    if image is None:
        return False
    if shade:
        dark = shadow(w)
        s.blit(dark, dark.get_rect(center=(x + w // 14, y + 2)))
    s.blit(image, (x - w // 2, y - round(foot * h)))
    return True


@cache
def ground(kind: str, variant: int) -> pg.Surface | None:
    # Sample the actual top surface, excluding the painted sides of the source tile.
    image = art("terrain/" + kind)
    if image is None:
        return None
    w, h = image.get_size()
    section = pg.Rect(0, 0, int(w * 0.59), int(h * 0.46))
    section.center = (
        int(w * (0.46 if variant & 1 else 0.54)),
        int(h * (0.42 if variant & 2 else 0.49)),
    )
    if kind == "river":
        section.size = (int(w * 0.36), int(h * 0.22))
        section.center = (w // 2, int(h * 0.46))
    tile = pg.transform.smoothscale(image.subsurface(section), (109, 81))
    tile = pg.transform.flip(tile, bool(variant & 4), bool(variant & 8))
    mask = pg.Surface(tile.get_size(), pg.SRCALPHA)
    vertices = [(54, 0), (108, 20), (108, 60), (54, 80), (0, 60), (0, 20)]
    pg.draw.polygon(mask, (255, 255, 255, 255), vertices)
    pg.draw.lines(mask, (197, 193, 184, 255), False, vertices[1:6])
    tile.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MULT)
    return tile


@cache
def road(dx: int, dy: int) -> pg.Surface | None:
    image = art("terrain/road-straight")
    if image is None:
        return None
    w, h = image.get_size()
    sample = image.subsurface((w // 10, int(h * 0.32), int(w * 0.80), int(h * 0.32)))
    v = pg.Vector2(dx, dy)
    segment = pg.transform.smoothscale(sample, (round(v.length()) + 16, 43))
    mask = pg.Surface(segment.get_size(), pg.SRCALPHA)
    for i in range(7):
        pg.draw.rect(
            mask,
            (255, 255, 255, 35 + i * 36),
            mask.get_rect().inflate(-2 * i, -2 * i),
            border_radius=9,
        )
    segment.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MULT)
    return pg.transform.rotate(segment, -v.as_polar()[1])


def sunlight(surface: pg.Surface, seed: int) -> None:
    """Bake soft patches of shade across hex boundaries before units are drawn."""
    rng = Random(seed ^ 0x5ABC)
    w, h = surface.get_size()
    shade = pg.Surface((max(1, w // 22), max(1, h // 22)))
    shade.fill((255, 250, 235))
    for _ in range(24):
        x, y = rng.randrange(shade.get_width()), rng.randrange(shade.get_height())
        for j in range(13):
            pg.draw.ellipse(
                shade,
                (204 + j * 3, 214 + j * 2, 220 + j),
                (
                    x + rng.randrange(-9, 9),
                    y + rng.randrange(-5, 5),
                    rng.randrange(4, 15),
                    rng.randrange(3, 10),
                ),
            )
    surface.blit(pg.transform.smoothscale(shade, (w, h)), (0, 0), special_flags=pg.BLEND_RGB_MULT)
