from copy import deepcopy

import pygame as pg

from carrion.animation.attacks import (
    STEP,
    WALL_DRIVE,
    WALL_RECOVERY,
    V,
    animate,
    spearwall_thrust,
    track,
    wall_timing,
)
from carrion.combat.duel import Fighter
from carrion.combat.gear import BOSS, WEAPONS
from carrion.combat.warden import WARDEN


def test_spearwall_contact_and_recovery():
    for entry in (1, 3):
        contact = (entry - 1) * STEP + WALL_DRIVE
        for pushed in (False, True):
            progress, phase = wall_timing(contact, entry, pushed)
            assert abs(phase) < 1e-8
            assert abs(progress * (entry + pushed) - entry) < 1e-8
            assert wall_timing(contact + WALL_RECOVERY, entry, pushed)[0] == 1
            assert wall_timing(contact - 0.1, entry, pushed)[0] < progress


def test_spearwall_reaches_all_six_neighbors():
    feet = V(150, 175)
    canvas = pg.Surface((300, 300), pg.SRCALPHA)
    for dy in (-60, 0, 60):
        for side in (-1, 1):
            goal = feet + V(side * (54 if dy else 108), dy - 38)
            for hit in (True, False):
                canvas.fill((0, 0, 0, 0))
                spearwall_thrust(canvas, feet, goal, 0, hit)
                contact = canvas.subsurface((goal.x - 3, goal.y - 3, 7, 7))
                assert bool(contact.get_bounding_rect()) == hit


def test_all_attack_tracks(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pg.display.init()
    pg.display.set_mode((1, 1))
    try:
        canvas = pg.Surface((380, 300))
        for weapon in [*WEAPONS, BOSS, WARDEN]:
            f = Fighter((7, 7), weapon if weapon in (BOSS, WARDEN) else "Swordsman", weapon=weapon)
            old = deepcopy(f)
            for i in range(2):
                for dy in (-60, 0, 60):
                    poses = []
                    for skill in (False, True):
                        clip = track(f, skill)
                        assert 0 < clip.contact < 1
                        frames = set()
                        for t in (0, 0.22, clip.contact, 0.77, 0.99):
                            canvas.fill("black")
                            dx = (54 if dy else 108) * (1 - 2 * i)
                            animate(
                                canvas, i, f, V(190, 170), V(190 + dx, 132 + dy), t, skill, dy != 0
                            )
                            frames.add(hash(pg.image.tobytes(canvas, "RGB")))
                        assert len(frames) >= 4
                        poses.append(frames)
                    assert poses[0] != poses[1]
            assert old == f
    finally:
        pg.display.quit()


def test_skirmish_playback(monkeypatch):
    from carrion.animation.playback import mover_pose, sample
    from carrion.combat.battlefield import Board
    from carrion.combat.skirmish import Battle, Command
    from carrion.ui.skirmish import View

    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pg.init()
    pg.display.set_mode((1280, 720))

    def field(kind, weapon="", *, shielded=False):
        def team():
            return [Fighter((0, 0), kind, weapon=weapon) for _ in range(2)]

        allies = team()
        if shielded:
            allies[0] = Fighter((0, 0), weapon="Short sword", offhand="Iron")
        b = Battle(12, rosters=(allies, team()), tactics=True)
        b.tiles = Board("Greenfields")
        b.actor = 0
        b.order = [0, 3, 1, 2]
        for f, p in zip(b.units, [(8, 8), (9, 8), (4, 4), (8, 9)], strict=True):
            f.pos = p
        return b

    def frames(v, times):
        b = v.b
        before = deepcopy(b.units), b.rng.getstate(), list(b.commands)
        screenshots = set()
        for phase in times:
            v.delay = v.duration * (1 - phase)
            v.draw((0, 0))
            screenshots.add(
                hash(pg.image.tobytes(v.screen.subsurface((320, 180, 400, 300)), "RGB"))
            )
        assert before == (b.units, b.rng.getstate(), b.commands)
        assert len(screenshots) > 1

    try:
        for weapon in WEAPONS:
            for special in (False, True):
                b = field("Peasant" if weapon == "Short sword" else "Swordsman", weapon)
                if special and weapon in ("Bow", "Spear"):
                    b.units[1].pos = (10, 8)
                v = View(b)
                v.issue(Command(0, "skill" if special else "strike", 1))
                assert v.attack_visible, (weapon, special, v.message)
                clip = track(v.before[0], special)
                assert (v.contact, v.duration) == (clip.contact, clip.seconds)
                frames(v, [0.1, clip.contact - 0.01, clip.contact + 0.01, 0.85])
        for seed in (1, 2):
            b = field("Spearman")
            b.rng.seed(seed)
            b.units[1].pos = (10, 8)
            b.units[3].pos = (9, 7)
            b.units[1].wall = b.units[3].wall = True
            v = View(b)
            v.issue(Command(0, "move", cell=(9, 8)))
            assert [s.source for s in v.segments if s.wall] == ([3, 1] if seed == 1 else [3])
            assert v.segments[-1].end == b.units[0].pos == (8, 8)
            frames(v, [0.05, 0.32, 0.5, 0.7, 0.94])
        for seed in (1, 2, 4):
            b = field("Swordsman", shielded=True)
            b.rng.seed(seed)
            v = View(b)
            v.issue(Command(0, "move", cell=(7, 7)))
            assert [s.source for s in v.segments] == [3, 1]
            first, second = v.segments
            assert first.start == first.end == second.start == second.end == (8, 8)
            assert b.units[0].pos == (8, 8)
            assert sample(v.segments, first.seconds + 0.01)[0] is second
            old = v.before[0]
            assert mover_pose(old, v.segments, first, first.contact - 0.01).hp == old.hp
            after = mover_pose(old, v.segments, first, first.contact)
            assert after.hp == old.hp - first.damage
            assert mover_pose(old, v.segments, second, 0.1).hp == after.hp
            final = mover_pose(old, v.segments, second, second.contact)
            assert (final.hp, final.shield, final.armour) == (
                b.units[0].hp,
                b.units[0].shield,
                b.units[0].armour,
            )
            if seed == 1:
                assert first.damage == 2 and second.outcome == "MISS"
            if seed == 2:
                assert first.outcome == "BLOCK"
            if seed == 4:
                assert first.damage == second.damage == 2
            frames(v, [0.1, 0.3, 0.5, 0.8, 0.95])
        b = field("Swordsman")
        b.rng.seed(1)
        b.active.hp = 1
        b.active.shield = b.active.armour = 0
        v = View(b)
        v.issue(Command(0, "move", cell=(7, 8)))
        assert [s.source for s in v.segments] == [3]
        assert v.segments[0].damage == 1 and not b.units[0].hp
        assert b.units[0].pos == (8, 8)
        from unittest.mock import patch

        from carrion.ui import skirmish

        assert not v.shown(3)  # Fatal departure removed the viewer's sight.
        with patch.object(skirmish, "scaled_attack", wraps=skirmish.scaled_attack) as draw:
            frames(v, [0.1, 0.45, 0.55, 0.9])
            assert draw.call_count == 4
            assert all(call.args[2] is v.before[3] for call in draw.call_args_list)
            v.delay = 0
            v.draw((0, 0))
            assert draw.call_count == 4
        for weapon in WEAPONS:
            b = field("Swordsman")
            b.units[3].pos = (15, 10)
            b.units[1].weapon = weapon
            v = View(b)
            v.issue(Command(0, "move", cell=(7, 7)))
            if weapon == "Bow":
                assert not v.segments and not b.reactions
            else:
                assert [s.source for s in v.segments] == [1]
                assert v.segments[0].seconds == track(v.before[1], False).seconds
                frames(v, [0.05, 0.2, 0.4, 0.6, 0.8, 0.95])
    finally:
        pg.display.quit()


def test_defensive_and_movement_triggers():
    from carrion.animation.poses import defence, gait
    from carrion.combat.gear import Impact

    f = Fighter((0, 0), "Swordsman")
    assert gait(f, 1) == "walk"
    assert gait(f, 3) == "run"
    assert defence(f, None, False) == "dodge"
    f.guard = True
    assert defence(f, None, False) == "parry"
    assert defence(f, None, True) == "dodge"
    assert defence(f, Impact(0, 0, 3), False) == "block"
    assert defence(f, Impact(2, 1, 0), False) == "stagger"
    f.bleeding = 1
    assert gait(f, 4) == "limp"
    f.bleeding = 0
    f.hp = 1
    assert gait(f, 1) == "limp"
    f.tactical = True
    f.morale = 1
    assert gait(f, 4) == "panic"


def test_pose_progress_and_landing(monkeypatch):
    from carrion.animation.poses import draw_pose

    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pg.display.init()
    pg.display.set_mode((1, 1))
    try:
        canvas = pg.Surface((300, 260), pg.SRCALPHA)
        for kind in ("Swordsman", BOSS, WARDEN):
            for side in (0, 1):
                before = Fighter((3, 4), kind)
                for mode in (
                    "guard",
                    "parry",
                    "block",
                    "dodge",
                    "run",
                    "walk",
                    "limp",
                    "panic",
                    "wait",
                    "rest",
                    "slump",
                    "yield",
                    "fall",
                    "injury",
                    "stagger",
                    "brace",
                ):
                    f = deepcopy(before)
                    if mode == "fall":
                        f.hp = 0
                    if mode == "yield":
                        f.lost = f.allowed_to_flee = True
                    if mode == "injury":
                        f.shield = 0
                        f.dismembered = True
                        f.bleeding = 3
                    original = deepcopy(f)

                    def frame(action, t, side=side, f=f, before=before):
                        canvas.fill((0, 0, 0, 0))
                        draw_pose(
                            canvas, side, f, before, V(150, 180), V(1 - 2 * side, 0), t, action, t
                        )
                        return hash(pg.image.tobytes(canvas, "RGBA"))

                    frames = {frame(mode, t) for t in (0.01, 0.17, 0.38, 0.53, 0.73, 0.97)}
                    assert len(frames) >= 3, (kind, side, mode)
                    if mode == "fall":
                        assert frame("fall", 1) == frame("", 1)
                    if mode == "yield":
                        frame(mode, 1)
                        assert not canvas.get_bounding_rect()
                    assert f == original
    finally:
        pg.display.quit()


def test_yield_and_rest_in_battle(monkeypatch):
    from unittest.mock import patch

    from carrion.combat.skirmish import Battle, Command
    from carrion.ui import skirmish

    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pg.init()
    pg.display.set_mode((800, 450))
    try:
        for expected in ("yield", "slump"):
            b = Battle(4, rosters=([Fighter((0, 0))], [Fighter((0, 0))]))
            b.actor = 0
            if expected == "yield":
                b.units[1].morale = 2
            else:
                b.active.stamina = 1
            v = skirmish.View(b)
            if expected == "yield":
                assert v.offer_end
                v.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN), (0, 0))
            else:
                v.issue(Command(b.actor, "rest"))
            assert v.delay > 0
            v.update(0.1)
            with patch.object(skirmish, "draw_pose", wraps=skirmish.draw_pose) as draw:
                v.draw((0, 0))
                assert expected in [call.args[7] for call in draw.call_args_list]
            v.update(2.0)
            v.draw((0, 0))
            if expected == "yield":
                assert b.results().rows[1].condition == "Allowed to flee"
    finally:
        pg.display.quit()


def test_painted_roster_has_eight_distinct_transparent_busts() -> None:
    from carrion.rendering.miniatures import art, model, portrait

    roster = [Fighter((0, 0), "Swordsman", weapon=w) for w in WEAPONS]
    roster.extend(Fighter((0, 0), kind) for kind in (BOSS, WARDEN))
    assert {model(f) for f in roster} == set(range(8))
    images = set()
    for i in range(8):
        bust = art(i, False, 74)
        assert 1000 < pg.mask.from_surface(bust).count() < 74**2
        images.add(pg.image.tobytes(bust, "RGBA"))
        for side in (0, 1):
            assert portrait(i, side, 104).get_size() == (104, 104)
    assert len(images) == 8


def test_recruit_identity_and_armour_layers() -> None:
    from carrion.combat.gear import ARMOUR
    from carrion.combat.skirmish import NAMES
    from carrion.rendering.miniatures import model, outfitted, portrait

    unit = Fighter((1, 1), "Swordsman")
    faces = set()
    for name in NAMES[0] + NAMES[1]:
        unit.callsign = name
        identity = model(unit)
        unit.weapon = "Bow"
        assert model(unit) == identity
        faces.add(pg.image.tobytes(portrait(identity, 0, 70), "RGB"))
    assert len(faces) == 16
    layers = [outfitted(model(unit), False, 74, suit) for suit in ARMOUR]
    assert len({pg.image.tobytes(layer, "RGBA") for layer in layers}) == len(ARMOUR)
    assert (
        len({pg.image.tobytes(layer.subsurface((0, 0, 74, 40)), "RGBA") for layer in layers}) == 1
    )


def test_turn_highlight_lifts_bust_above_fixed_base() -> None:
    from carrion.animation.poses import draw_pose

    f = Fighter((1, 1), "Swordsman")

    def frame(t: float) -> pg.Surface:
        s = pg.Surface((160, 180), pg.SRCALPHA)
        draw_pose(s, 0, f, f, V(80, 145), V(1, 0), 0, turn_time=t)
        return s

    low, high = frame(0), frame(0.775)
    assert low.get_bounding_rect().top - high.get_bounding_rect().top == 10
    base = pg.Rect(63, 149, 34, 6)
    assert pg.image.tobytes(low.subsurface(base), "RGBA") == pg.image.tobytes(
        high.subsurface(base), "RGBA"
    )
    assert pg.image.tobytes(low, "RGBA") == pg.image.tobytes(frame(1.55), "RGBA")


def test_painted_weapon_grips_and_spear_slide() -> None:
    from carrion.rendering.weapons import SPECS, blade, bow_frame, source

    assert set(SPECS) == set(WEAPONS)
    hand = V(110, 110)
    for name in SPECS:
        cut = source(name)
        assert cut.get_height() > cut.get_width() and cut.get_at((0, 0)).a < 90
        for facing in (-1, 1):
            frame = pg.Surface((220, 220), pg.SRCALPHA)
            if name == "Bow":
                bow_frame(frame, hand, V(facing, 0))
            else:
                blade(frame, hand, V(facing, 0), 45, name, False, 82, facing=facing)
            assert frame.get_at((110, 110)).a > 80
    bounds = []
    for length in (35, 65):
        frame = pg.Surface((220, 220), pg.SRCALPHA)
        blade(frame, hand, V(1, 0), length, "Spear", False, 82)
        bounds.append(frame.get_bounding_rect(min_alpha=100))
    assert bounds[0].move(30, 0) == bounds[1]


def test_sword_hand_anchors_follow_hilt(monkeypatch):
    from carrion.rendering import miniatures, weapons

    grips = []

    def capture(surface, grip, axis, facing, boss, support=False):
        grips.append((grip.copy(), axis.copy(), facing, support))

    monkeypatch.setattr(weapons, "fist", capture)
    monkeypatch.setattr(miniatures, "fist", capture)
    for side in (0, 1):
        for sword in ("Short sword", "Claymore"):
            grips.clear()
            fighter = Fighter((7, 7), weapon=sword)
            miniatures.armed(side, fighter, .1, True, None, False, None, False, False, "walk")
            lead, axis, facing, support = grips[-1]
            assert not support and facing == 1 - 2 * side
            if sword == "Claymore":
                assert len(grips) == 2
                assert grips[0] == (lead - axis * 12, axis, facing, True)
            else:
                assert len(grips) == 1
