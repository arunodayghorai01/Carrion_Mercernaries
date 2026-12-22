"""Desktop compatibility checks with isolated settings and SDL dummy drivers."""

import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def check() -> None:
    import pygame as pg

    import main
    from carrion.combat import native
    from carrion.combat.battlefield import generate_field
    from carrion.rendering import terrain
    from carrion.ui.controls import Settings
    from carrion.ui.skirmish import tone

    assert native.enabled
    with TemporaryDirectory() as directory:
        os.environ["LOCALAPPDATA"] = directory
        settings = Settings(muted=True, speed=4, embers=False)
        for enabled in (False, True):
            native.enabled = enabled
            settings.save()
            native.enabled = not enabled
            assert Settings.load() == settings
        native.enabled = True
        for rate in (44100, 48000):
            for channels in (1, 2):
                pg.mixer.quit()
                pg.mixer.init(rate, -16, channels)
                for hz in (82, 165, 350):
                    native.enabled = False
                    expected = tone(hz).get_raw()
                    native.enabled = True
                    assert tone(hz).get_raw() == expected, (rate, channels, hz)
        board, _, _ = generate_field(42, "Golden Harvest")
        native.enabled = False
        centers = {p: terrain.point(p, board) for p in board}
        samples = [
            (x + dx, y + dy)
            for x, y in centers.values()
            for dx, dy in ((0, 0), (54, 20), (-54, -20), (0, 40), (1.5, 39.75))
        ]
        picks = [terrain.pick(mouse, board) for mouse in samples]
        native.enabled = True
        assert centers == {p: terrain.point(p, board) for p in board}
        assert picks == [terrain.pick(mouse, board) for mouse in samples]
        print("320 projections and 1600 picks matched")
        pg.mixer.quit()
        leave = [pg.K_ESCAPE, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN, pg.K_DOWN, pg.K_RETURN]

        def run_mode(sequence: list[int]) -> None:
            keys = iter(sequence)

            def flip() -> None:
                pg.event.post(pg.event.Event(pg.KEYDOWN, key=next(keys)))

            pg.display.flip = flip
            main.run()
            assert next(keys, None) is None

        # Confirmed exit closes the desktop application. Start fresh for each mode.
        run_mode([pg.K_k, pg.K_RETURN, pg.K_RETURN, *leave])
        run_mode([pg.K_d, pg.K_RETURN, *leave])
        print("Desktop navigation, settings cross-load and 12 PCM comparisons passed")


if __name__ == "__main__":
    os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", CARRION_RUST="1")
    root = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(root), str(root / "src")]
    check()
