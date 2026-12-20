from copy import deepcopy

import pygame as pg

from carrion.combat.battlefield import PRESETS, generate_field
from carrion.rendering.terrain import models, paint


def test_baked_models_have_padding_and_valid_anchors():
    assert set(models()) == {"oak", "pine", "hill", "peak", "ruin", "wagon", "wreck"}
    for sprite, anchor in models().values():
        assert sprite.get_rect().collidepoint(anchor)
        bounds = sprite.get_bounding_rect()
        assert bounds.width > 0 and bounds.height > 0
        assert sprite.get_rect().inflate(-2, -2).contains(bounds)


def test_preview_matches_play_without_touching_the_field():
    for preset in PRESETS:
        board, _, _ = generate_field(3, preset)
        before = deepcopy(board)
        a, b = pg.Surface((2560, 1440)), pg.Surface((2560, 1440))
        paint(a, board, 3)
        paint(b, board, 3)
        assert pg.image.tobytes(a, "RGB") == pg.image.tobytes(b, "RGB")
        assert board == before and vars(board) == vars(before)
