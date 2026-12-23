import asyncio
import math
import sys
from copy import deepcopy
from pathlib import Path
from secrets import randbits

import pygame as pg

if sys.platform == "emscripten":
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from carrion.ai.duelist import decide
from carrion.animation.attacks import (
    STEP,
    WALL_DRIVE,
    WALL_RECOVERY,
    animate,
    spearwall_thrust,
    track,
    wall_timing,
)
from carrion.animation.poses import defence, draw_pose, gait
from carrion.combat import warden
from carrion.combat.duel import (
    EFFECT,
    LEVEL,
    TILES,
    Duel,
    Fighter,
    adjacent,
    cost,
    distance,
    exertion,
    forecast,
)
from carrion.combat.gear import ARMOUR, SHIELDS
from carrion.rendering.field import (
    BLUE,
    GOLD,
    INK,
    RED,
    D,
    hexagon,
    landscape,
    point,
    pose,
)
from carrion.rendering.terrain import pick
from carrion.ui import action_bar, armoury, morale, skirmish
from carrion.ui.controls import DUEL_MENU, Settings, menu_icon
from carrion.ui.runtime import WEB, frame
from carrion.ui.title import Title, pause_game

WHITE = (238, 228, 199)
MUTED = (175, 175, 155)


def new_duel(team: list[Fighter], seed: int) -> Duel:
    fighters = [
        Fighter(f.pos, f.kind, f.weapon, f.suit, f.offhand, callsign=f.callsign) for f in team
    ]
    match = Duel(fighters, seed=seed)
    match.deploy()
    return match


def duel_report(screen: pg.Surface, g: Duel, label) -> None:
    report = g.results()
    screen.fill((90, 90, 90), special_flags=pg.BLEND_RGB_MULT)
    panel = pg.Rect(300, 222, 680, 276)
    D.rect(screen, INK, panel)
    D.rect(screen, GOLD, panel, 2)
    label(report.outcome, 640, 264, 35, GOLD, True, True)
    label(f"Round {report.rounds}", 640, 299, 17, MUTED, True)
    for row in report.rows:
        y = 326 + row.id * 40
        label("You" if not row.id else "Enemy", 337, y, 19, BLUE if not row.id else RED)
        label(row.outcome, 465, y, 19)
        label(f"{row.hp} HP left", 614, y, 19)
        label(f"{row.damage} HP dealt", 770, y, 19)
        if row.fatal_hit:
            label(f"Final blow   /   {row.fatal_hit.cause}", 640, 427, 18, WHITE, True)
    label("R   Fight again       L   Combat log       Tab   Armoury", 640, 467, 18, GOLD, True)


def run() -> None:
    asyncio.run(play())


async def play() -> None:
    pg.init()
    window = pg.display.set_mode((1152, 648), pg.RESIZABLE)
    pg.display.set_caption("The Carrion Company  |  v0.1.0-dev")
    screen = pg.Surface((1280, 720))
    hud = screen
    field = landscape()
    world = field.copy()
    zoom = 1.0
    center = pg.Vector2(1280, 720)
    end = 0
    clock = pg.time.Clock()
    fonts = {}

    def label(msg, x, y, size=18, col=WHITE, center=False, title=False):
        key = size, title
        if key not in fonts:
            fonts[key] = pg.font.SysFont("Georgia" if title else "Segoe UI", size, bold=True)
        img = fonts[key].render(msg, True, col)
        screen.blit(img, img.get_rect(center=(x, y)) if center else (x, y))

    design_note = warden.status if warden.status.startswith("Kept") else ""
    team = [Fighter((7, 7)), Fighter((12, 7), warden.WARDEN)]

    g = new_duel(team, randbits(32))
    moving_mode = False
    main_menu = Title()
    main_menu.settings = Settings.load()
    home = True
    back = pg.Rect(24, 18, 200, 42)
    menu = True
    journal = False
    scroll = 0
    begin = pg.Rect(286, 603, 330, 54)
    squad_button = pg.Rect(664, 603, 330, 54)
    change = pg.Rect(536, 69, 208, 26)
    anim = None
    note = "Close the distance. Click the raider to strike."
    t = 0.0
    while True:
        elapsed = await frame(clock)
        if not journal:
            t += elapsed * (1 if home or menu else main_menu.settings.speed)
        area = hud.get_rect().fit(window.get_rect())

        def local(pos, area=area):
            return (
                (pos[0] - area.x) * 1280 // max(1, area.w),
                (pos[1] - area.y) * 720 // max(1, area.h),
            )

        if home:
            for e in pg.event.get():
                result = main_menu.handle(e, local(getattr(e, "pos", (0, 0))))
                if result == "quit":
                    pg.quit()
                    return
                if result == "duel":
                    home = False
                    menu = True
                    break
                if result == "skirmish":
                    if not await skirmish.run(
                        window, team[0], randbits(24), settings=main_menu.settings, from_title=True
                    ):
                        if WEB:
                            home = True
                            break
                        pg.quit()
                        return
                    break
            if not home:
                continue
            area = hud.get_rect().fit(window.get_rect())
            main_menu.draw(hud, t)
            window.fill("black")
            pg.transform.smoothscale(hud, area.size, window.subsurface(area))
            pg.display.flip()
            continue

        view = pg.Rect(0, 0, round(1280 / zoom), round(520 / zoom))
        view.center = center

        def project(pos, view=view):
            return (view.x + pos[0] * view.w / 1280, view.y + (pos[1] - 100) * view.h / 520)

        mouse = local(pg.mouse.get_pos())
        if anim and t >= end:
            anim = None
        player, foe = g.fighters
        near = distance(player.pos, foe.pos) <= player.arm.reach
        ready = not (anim or g.turn or g.over)
        action = None
        target = None
        for e in pg.event.get():
            if e.type == pg.QUIT:
                pg.quit()
                return
            if not menu and (
                (e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE)
                or (
                    e.type == pg.MOUSEBUTTONDOWN
                    and e.button == 1
                    and DUEL_MENU.collidepoint(local(e.pos))
                )
            ):
                if not await pause_game(window, main_menu.settings):
                    if WEB:
                        home = menu = True
                        journal = False
                        anim = None
                        break
                    pg.quit()
                    return
                clock.tick()
                area = hud.get_rect().fit(window.get_rect())
                break
            if (e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE) or (
                menu
                and e.type == pg.MOUSEBUTTONDOWN
                and e.button == 1
                and back.collidepoint(local(e.pos))
            ):
                if menu:
                    home = True
                menu = True
                journal = False
                anim = None
                break
            if menu:
                if (e.type == pg.KEYDOWN and e.key == pg.K_k) or (
                    e.type == pg.MOUSEBUTTONDOWN
                    and e.button == 1
                    and squad_button.collidepoint(local(e.pos))
                ):
                    if not await skirmish.run(
                        window, team[0], randbits(24), settings=main_menu.settings
                    ):
                        if WEB:
                            home = True
                            break
                        pg.quit()
                        return
                    break
                if e.type == pg.KEYDOWN and e.key == pg.K_F5:
                    design_note = warden.reload_design()
                    team[1] = Fighter(team[1].pos, warden.WARDEN)
                    continue
                if e.type == pg.MOUSEBUTTONDOWN and e.button in (1, 3):
                    armoury.cycle(team, local(e.pos), e.button)
                if (e.type == pg.KEYDOWN and e.key == pg.K_RETURN) or (
                    e.type == pg.MOUSEBUTTONDOWN
                    and e.button == 1
                    and begin.collidepoint(local(e.pos))
                ):
                    menu = False
                    action = "reset"
                    break
                continue
            if (
                e.type == pg.KEYDOWN
                and e.key == pg.K_TAB
                or e.type == pg.MOUSEBUTTONDOWN
                and e.button == 1
                and change.collidepoint(local(e.pos))
            ):
                menu = True
                break
            if e.type == pg.KEYDOWN and e.key == pg.K_l:
                journal = not journal
                scroll = 0
                continue
            if journal:
                if e.type == pg.MOUSEWHEEL:
                    scroll = max(0, min(len(g.log) - 11, scroll + e.y))
                continue
            if e.type == pg.MOUSEWHEEL:
                zoom = max(0.45, min(1.6, zoom * 1.2**e.y))
            if e.type == pg.MOUSEMOTION and e.buttons[2]:
                center -= pg.Vector2(e.rel) * 1280 / area.w / zoom
            if e.type == pg.KEYDOWN:
                if e.key == pg.K_f:
                    zoom = 0.45
                    center.update(1280, 720)
                if e.key == pg.K_c:
                    zoom = 1
                    center.update(point(player.pos))
                action = "reset" if e.key == pg.K_r else main_menu.settings.action(e.key)
            if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                m = local(e.pos)
                target = pick(project(m)) if 100 <= m[1] < 620 else None
                fx, fy = point(foe.pos)
                action = (
                    "strike"
                    if target == foe.pos
                    or pg.Rect(fx - 36, fy - 92, 72, 92).collidepoint(project(m))
                    and 100 <= m[1] < 620
                    else "move"
                )
                if m[1] >= 620:
                    action = action_bar.at(m, player.weapon == "Spear")
                elif m[1] < 100:
                    action = None
                elif moving_mode:
                    action = "move"
            if action == "reset":
                break
        if (
            action == "move_mode"
            and ready
            and not moving_mode
            and not any(
                route and cost(player.pos, route) <= g.ap
                for route in g.paths(affordable=True).values()
            )
        ):
            note = (
                "Spearwall active. Guard or end turn."
                if player.wall
                else "No reachable hex. Guard or end your turn."
            )
            action = None
        if action == "move_mode" and ready:
            moving_mode = not moving_mode
            note = "Select a highlighted hex to move." if moving_mode else "Direct control"
            action = None
        if home:
            continue
        if menu:
            area = hud.get_rect().fit(window.get_rect())
            screen = hud
            screen.blit(field, (-640, -360))
            veil = pg.Surface((1280, 720))
            veil.fill((13, 18, 20))
            veil.set_alpha(223)
            screen.blit(veil, (0, 0))
            armoury.draw(screen, label, team, t, mouse, begin, design_note)
            label(
                "<  Main menu    [Esc]",
                *back.center,
                16,
                WHITE if back.collidepoint(mouse) else GOLD,
                True,
            )
            D.rect(screen, WHITE if squad_button.collidepoint(mouse) else BLUE, squad_button)
            label("First skirmish    [K]", *squad_button.center, 21, INK, True)
            window.fill("black")
            pg.transform.smoothscale(screen, area.size, window.subsurface(area))
            pg.display.flip()
            continue
        if action == "reset":
            zoom = 1
            center.update(1280, 720)
            journal = False
            moving_mode = False
            scroll = 0
            t = end = 0
            g = new_duel(team, randbits(32))
            anim = None
            note = "Click a highlighted hex to move or the enemy to attack."
            continue
        if not journal and not anim and not g.over and (g.turn or action):
            if g.turn:
                action, target = decide(g)
            before = deepcopy(g.fighters)
            if action in ("strike", "skill"):
                motion = track(g.fighters[g.turn], action == "skill")
            braced = [unit.wall for unit in g.fighters]
            anim = g.play(action, target)
            if anim:
                moving_mode = False
                i, act, path, dmg = anim
                if g.impact and act in ("skill", "strike"):
                    dmg = min(before[1 - i].hp, g.impact.hp)
                start = t
                end = t + (
                    STEP * (len(path) - 1)
                    if act == "move"
                    else motion.seconds
                    if act in ("strike", "skill")
                    else 0.62
                )
                if act in ("repelled", "intercepted"):
                    entry = len(path) - 1 - int(act == "repelled")
                    end = start + STEP * (entry - 1) + WALL_DRIVE + WALL_RECOVERY
                note = (
                    g.fighters[i].kind
                    + {
                        "skill": "  /  "
                        + g.fighters[i].skill.name
                        + (" missed" if dmg is None else f"  /  {dmg} damage"),
                        "move": " advances.",
                        "wall": " braces in place. Guard or end turn.",
                        "repelled": " pushed back one hex."
                        + (" Miss." if dmg is None else f" -{dmg} HP."),
                        "intercepted": " enters Spearwall."
                        + (" Miss." if dmg is None else f" -{dmg} HP."),
                        "wait": " ends the turn.",
                        "rest": " rests and recovers stamina.",
                        "guard": " braces for the next hit.",
                        "strike": " misses." if dmg is None else f" strikes for {dmg} damage.",
                    }[act]
                )
            else:
                note = (
                    reason
                    if (reason := player.stamina_block(action))
                    else g.wall_block()
                    if action == "wall"
                    else g.skill_block()
                    if action == "skill"
                    else (
                        "Attack requires 4 AP and a target in range."
                        if action == "strike"
                        else "Spearwall active. Guard or end turn."
                        if player.wall
                        else "Choose a highlighted tile or end your turn."
                    )
                )
        keys = pg.key.get_pressed()
        center += (
            pg.Vector2(keys[pg.K_RIGHT] - keys[pg.K_LEFT], keys[pg.K_DOWN] - keys[pg.K_UP])
            * 10
            / zoom
        )
        view.size = (round(1280 / zoom), round(520 / zoom))
        view.center = center
        view.clamp_ip(field.get_rect())
        center.update(view.center)
        screen = world
        screen.blit(field, view, view)
        if ready and not anim:
            paths = g.paths(affordable=True)
            for p, route in paths.items():
                if route and cost(player.pos, route) <= g.ap:
                    D.polygon(screen, (107, 146, 126), hexagon(p, 0.94), 2)
                    D.circle(screen, BLUE, point(p), 3)
            p = pick(project(mouse)) if 100 <= mouse[1] < 620 else None
            if p in paths and paths[p] and cost(player.pos, paths[p]) <= g.ap:
                for q in paths[p]:
                    D.polygon(screen, GOLD, hexagon(q, 0.9), 3)
                label(str(cost(player.pos, paths[p])) + " AP", *point(p), 16, WHITE, True)
        moving = i if anim and act in ("move", "repelled", "intercepted") else None
        u = (t - start) / (end - start) if anim else 0
        striking = bool(anim and act in ("strike", "skill"))
        pending = striking and u < motion.contact
        counter = bool(anim and act in ("repelled", "intercepted"))
        if counter:
            u, phase = wall_timing(t - start, entry, act == "repelled")
        thrust = counter and phase >= -WALL_DRIVE
        visible = before if pending or (counter and phase < 0) else g.fighters
        feet, headings = pose([f.pos for f in g.fighters], moving, path if anim else [], u)
        if counter and phase >= 0:
            headings[i] = feet[1 - i] - feet[i]
        walls = braced if moving is not None else [unit.wall for unit in visible]
        for owner, active_wall in zip(visible, walls, strict=True):
            if active_wall:
                for tile in adjacent(owner.pos):
                    D.polygon(screen, GOLD, hexagon(tile, 0.88), 3)
        for j in sorted(range(2), key=lambda j: feet[j].y):
            f = visible[j]
            x, y = feet[j]
            c = [BLUE, RED][j]
            walk = moving == j and not (counter and phase >= 0)
            if striking and j != i and not pending:
                reaction = (u - motion.contact) / (1 - motion.contact)
                if reaction < 0.95:
                    label(
                        "MISS" if dmg is None else ("BLOCK" if not dmg else "-" + str(dmg)),
                        x,
                        y - 110 - reaction * 30,
                        26,
                        RED,
                        True,
                    )
                    if g.impact:
                        if g.impact.shield or g.impact.wear:
                            for n in range(9):
                                radius = reaction * 64
                                dx, dy = math.cos(n * 2.4), math.sin(n * 2.4)
                                D.line(
                                    screen,
                                    GOLD if n % 2 else WHITE,
                                    (x + dx * radius, y - 54 + dy * radius),
                                    (x + dx * (radius + 8), y - 54 + dy * (radius + 8)),
                                    3,
                                )
                        if g.impact.wear:
                            label(
                                f"-{g.impact.wear} armour",
                                x,
                                y - 151 - reaction * 30,
                                16,
                                (138, 204, 255),
                                True,
                            )
                        if g.impact.shield:
                            label(
                                f"-{g.impact.shield} shield",
                                x,
                                y - 130 - reaction * 30,
                                16,
                                GOLD,
                                True,
                            )
                    if dmg:
                        x += math.sin(reaction * math.pi) * headings[i].normalize().x * 10
            x, y = int(x), int(y)
            D.ellipse(screen, INK if f.hp else (86, 29, 22), (x - 43, y - 8, 86, 24))
            if f.hp:
                D.ellipse(screen, c, (x - 43, y - 8, 86, 24), 3)
            if striking and j == i:
                if f.boss:
                    D.ellipse(screen, GOLD, (x - 47, y - 11, 94, 30), 2)
                continue
            old = before[j] if anim else f
            mode, at = "", u
            if walk:
                mode = gait(old, len(path) - 1)
            elif anim and j == i and act in ("rest", "guard", "wait", "wall"):
                mode = "slump" if act == "rest" and old.fatigue.ap <= 6 else act
            if striking and j != i:
                mode = defence(old, g.impact, before[i].weapon == "Bow")
                at = (u - motion.contact) / (1 - motion.contact)
            elif counter and j == i and phase >= 0:
                mode, at = defence(old, g.impact, False), phase / WALL_RECOVERY
            if old.hp and not f.hp:
                mode = "fall"
            elif at >= 0 and ((f.dismembered and not old.dismembered)
                              or (f.bleeding > old.bleeding and at > .4)):
                mode = "injury"
            if f.boss and f.hp:
                D.ellipse(screen, RED if f.enraged else GOLD, (x - 47, y - 11, 94, 30), 2)
            draw_pose(screen,j,f,old,pg.Vector2(x,y),headings[j],t,mode,at,
                      braced=walls[j],hide_weapon=thrust and j != i)
            if f.hp:
                D.rect(screen, INK, (x - 32, y + 20, 64, 8))
                D.rect(screen, c, (x - 30, y + 22, 60 * f.hp / f.stats.hp, 4))
        if thrust:
            goal = pg.Vector2(point(path[entry])) - pg.Vector2(0, 50 if visible[i].boss else 38)
            spearwall_thrust(screen, feet[1 - i], goal, phase, dmg is not None)
            if phase >= 0:
                label(
                    "MISS" if dmg is None else f"-{dmg} HP",
                    feet[i].x,
                    feet[i].y - (147 if visible[i].boss else 97) - phase * 55,
                    18,
                    RED,
                    True,
                )
        if striking:
            goal = feet[1 - i] - pg.Vector2(0, 50 if visible[1 - i].boss else 38)
            animate(screen, i, visible[i], feet[i], goal, u, act == "skill", dmg is not None)
            x, y = feet[i]
            D.rect(screen, INK, (x - 32, y + 20, 64, 8))
            D.rect(
                screen,
                [BLUE, RED][i],
                (x - 30, y + 22, 60 * visible[i].hp / visible[i].stats.hp, 4),
            )
        screen = hud
        screen.fill(INK)
        crop = view.clip(world.get_rect())
        dest = pg.Rect(
            round((crop.x - view.x) * 1280 / view.w), 100, round(crop.w * 1280 / view.w), 520
        )
        pg.transform.scale(world.subsurface(crop), dest.size, screen.subsurface(dest))
        D.rect(screen, INK, (0, 0, 1280, 99))
        D.line(screen, GOLD, (0, 98), (1280, 98))
        for j, f in enumerate(visible):
            x = 22 + j * 830
            c = [BLUE, RED][j]
            label(
                f.kind.upper()
                + ("   /   BOSS" if f.boss else "   /   YOU" if not j else "   /   ENEMY")
                + (f"   +{f.bonus} DMG" if f.enraged else "   GUARDED" if f.guard else ""),
                x,
                6,
                16,
                c,
            )
            label(
                f"{f.weapon}   /   {f.suit}   /   "
                + (f"{f.offhand} shield" if f.offhand != "None" else "No shield"),
                x,
                29,
                15,
                WHITE,
            )
            morale.gauge(screen, x + 332, 7, f.morale, 73)
            label(str(f.morale), x + 306, 5, 14, WHITE)
            for n, (title, val, cap, col) in enumerate(
                [
                    ("STA", f.stamina, f.max_stamina, (122, 202, 139)),
                    ("HP", f.hp, f.stats.hp, c),
                    ("Armour", f.armour, ARMOUR[f.suit].durability, (138, 204, 255)),
                    ("Shield", f.shield, SHIELDS[f.offhand].durability, GOLD),
                ]
            ):
                left = x + 103 * n
                label(f"{title} {val}/{cap}" if cap else f"{title} --", left, 50, 13, MUTED)
                D.rect(screen, (59, 60, 56), (left, 69, 94, 5))
                if cap:
                    D.rect(screen, col, (left, 69, int(94 * val / cap), 5))
            action_bar.stamina_bar(screen, f, x, 69, 94)
            label(
                f"{f.fatigue.name}    /    Resolve {f.base_resolve}    /    Initiative {f.initiative}",
                x,
                77,
                14,
                GOLD,
            )
        menu_icon(screen, DUEL_MENU, mouse)
        label("Iron and Blood", 640, 53, 25, WHITE, True, True)
        label("Tab   Equipment     |     L   Log", 640, 81, 15, GOLD, True)
        for side, unit in enumerate(visible):
            if unit.status:
                left = 22 + side * 830
                D.rect(screen, INK, (left, 101, 405, 28))
                label(unit.status, left + 10, 103, 16, GOLD if unit.wall else RED)
        active = ready and not anim and not journal
        can_move = bool(
            active and any(route and cost(player.pos, route) <= g.ap for route in paths.values())
        )
        hint = (visible[i].skill.name if act == "skill" else visible[i].weapon) if pending else note
        if counter and phase < 0:
            hint = "Approaching Spearwall"
        hovered = pick(project(mouse)) if 100 <= mouse[1] < 620 else None
        if active and player.wall:
            hint = "Spearwall active. Position locked until next turn. Guard (4) or end turn (5)."
        elif active and hovered:
            kind = TILES[hovered]
            elevation = f"{kind}   /   Elevation {LEVEL[kind]:+}" if kind in LEVEL else kind
            hint = f"{elevation}   /   {EFFECT[kind]}"
            if hovered in paths and hovered != player.pos:
                hint = f"{elevation}   /   {cost(player.pos, paths[hovered])} AP  /  {exertion(player.pos, paths[hovered])} STA   /   {EFFECT[kind]}"
            if hovered == foe.pos:
                hint = (
                    f"4 AP / {player.effort('strike')} STA / " + forecast(player, foe).summary()
                    if near
                    else f"{kind}   /   Out of range"
                )
        action_bar.draw(
            screen,
            label,
            g,
            mouse,
            active,
            can_move,
            moving_mode,
            hint,
            settings=main_menu.settings,
        )
        if g.over and not anim:
            duel_report(screen, g, label)
        if journal:
            D.rect(screen, INK, (124, 119, 1032, 480))
            D.rect(screen, GOLD, (124, 119, 1032, 480), 2)
            label("Combat log", 160, 140, 28, WHITE, title=True)
            label("Wheel to scroll    /    L to close", 865, 153, 16, MUTED)
            for idx, line in enumerate(
                list(reversed(g.log))[scroll : scroll + 11] or ["No actions yet."]
            ):
                label(line, 160, 201 + idx * 34, 16, WHITE if idx else GOLD)
        elif not g.over and mouse[1] < 98 and (mouse[0] < 435 or mouse[0] > 845):
            j = int(mouse[0] > 640)
            f = g.fighters[j]
            x = 22 + 815 * j
            a = ARMOUR[f.suit]
            D.rect(screen, INK, (x, 105, 421, 137))
            D.rect(screen, GOLD, (x, 105, 421, 137), 1)
            label(
                f"{f.weapon}   /   {f.arm.family}   /   {f.arm.penetration}% penetration",
                x + 14,
                115,
                16,
                WHITE,
            )
            label(
                f"{f.suit} intact   /   {a.slash}% slash   {a.pierce}% pierce   {a.blunt}% blunt",
                x + 14,
                147,
                15,
                MUTED,
            )
            label(
                f"{f.offhand}   /   {SHIELDS[f.offhand].block if f.shield else 0}% block",
                x + 14,
                177,
                16,
                GOLD,
            )
            label(
                f"{f.skill.name}   /   {f.skill.ap} AP   /   Range {f.skill.minimum}-{f.skill.reach}",
                x + 14,
                207,
                16,
                WHITE,
            )
        window.fill("black")
        pg.transform.smoothscale(screen, area.size, window.subsurface(area))
        pg.display.flip()


if __name__ == "__main__":
    asyncio.run(play())
