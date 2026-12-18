import math
from secrets import randbits

import pygame as pg

from carrion.ai.duelist import decide
from carrion.combat.duel import (
    BOARD,
    EFFECT,
    SKILLS,
    TILES,
    UNITS,
    Duel,
    Fighter,
    cost,
    distance,
    preview,
)
from carrion.rendering.field import BLUE, GOLD, INK, RED, D, hexagon, knight, landscape, point

WHITE = (238, 228, 199)
MUTED = (175, 175, 155)
buttons = [pg.Rect(564 + j * 141, 641, 134, 58) for j in range(5)]


def pick(mouse):
    x, y = mouse
    for p in BOARD:
        a, b = point(p)
        if abs(x - a) <= 54 and abs(y - b) + abs(x - a) / 2.7 <= 40:
            return p


def run():
    pg.init()
    window = pg.display.set_mode((1152, 648), pg.RESIZABLE)
    pg.display.set_caption("The Carrion Company  •  Blood and Mud")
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

    choices = ["Swordsman", "Peasant"]

    def new_game():
        return Duel([Fighter((7, 7), choices[0]), Fighter((12, 7), choices[1])], seed=randbits(32))

    g = new_game()
    menu = True
    cards = [
        (side, name, pg.Rect(164 + idx * 192, 155 + side * 194, 180, 161))
        for side in range(2)
        for idx, name in enumerate(UNITS)
    ]
    begin = pg.Rect(475, 545, 330, 51)
    change = pg.Rect(536, 69, 208, 26)
    anim = None
    note = "Close the distance. Click the raider to strike."
    while True:
        clock.tick(60)
        t = pg.time.get_ticks() / 1000
        area = screen.get_rect().fit(window.get_rect())

        def local(pos, area=area):
            return ((pos[0] - area.x) * 1280 // area.w, (pos[1] - area.y) * 720 // area.h)

        view = pg.Rect(0, 0, round(1280 / zoom), round(520 / zoom))
        view.center = center

        def project(pos, view=view):
            return (view.x + pos[0] * view.w / 1280, view.y + (pos[1] - 100) * view.h / 520)

        mouse = local(pg.mouse.get_pos())
        if anim and t >= end:
            anim = None
        player, foe = g.fighters
        near = distance(player.pos, foe.pos) <= player.stats.reach
        ready = not (anim or g.turn or g.over)
        action = None
        target = None
        for e in pg.event.get():
            if e.type == pg.QUIT or e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE:
                pg.quit()
                return
            if menu:
                if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                    m = local(e.pos)
                    for side, name, rect in cards:
                        if rect.collidepoint(m):
                            choices[side] = name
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
                action = {
                    pg.K_r: "reset",
                    pg.K_SPACE: "wait",
                    pg.K_g: "guard",
                    pg.K_a: "strike",
                    pg.K_s: "skill",
                }.get(e.key)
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
                for j, rect in enumerate(buttons):
                    if rect.collidepoint(m):
                        action = ["strike", "skill", "guard", "wait", "reset"][j]
        if menu:
            screen = hud
            screen.blit(field, (-640, -360))
            veil = pg.Surface((1280, 720))
            veil.fill((13, 18, 20))
            veil.set_alpha(223)
            screen.blit(veil, (0, 0))
            label("THE CARRION COMPANY", 640, 34, 16, GOLD, True)
            label("Choose your duel", 640, 79, 40, WHITE, True, True)
            for side, name, r in cards:
                c = [BLUE, RED][side]
                if name == "Peasant":
                    label(["YOUR MERCENARY", "ENEMY"][side], 164, r.y - 29, 17, c)
                selected = choices[side] == name
                D.rect(screen, (44, 55, 55) if selected else (26, 32, 34), r)
                D.rect(
                    screen,
                    c if selected else GOLD if r.collidepoint(mouse) else (74, 73, 62),
                    r,
                    3 if selected else 1,
                )
                art = knight(side, t, False, 0, False, False, name)
                art = pg.transform.scale_by(art, 0.72)
                screen.blit(art, art.get_rect(center=(r.centerx, r.y + 45)))
                label(name, r.centerx, r.y + 94, 19, c if selected else WHITE, True)
                stats = UNITS[name]
                label(
                    f"{stats.hp} HP    {stats.armour} armour", r.centerx, r.y + 119, 15, MUTED, True
                )
                label(
                    f"{stats.damage} damage    Range {stats.reach}",
                    r.centerx,
                    r.y + 140,
                    15,
                    GOLD,
                    True,
                )
            for _, name, r in cards:
                if r.collidepoint(mouse):
                    info = SKILLS[name]
                    label(
                        f"{info.name}   /   {info.ap} AP   /   {info.effect}",
                        640,
                        526,
                        16,
                        GOLD,
                        True,
                    )
            D.rect(screen, GOLD if not begin.collidepoint(mouse) else WHITE, begin)
            label("Begin duel    [Enter]", 640, 570, 21, INK, True)
            label(
                "Uphill costs double   /   Downhill deals 1.5x damage   /   Woods provide cover",
                640,
                639,
                17,
                WHITE,
                True,
            )
            label("Hover over a hex during battle to inspect it.", 640, 669, 15, MUTED, True)
            window.fill("black")
            pg.transform.smoothscale(screen, area.size, window.subsurface(area))
            pg.display.flip()
            continue
        if action == "reset":
            zoom = 1
            center.update(1280, 720)
            g = new_game()
            anim = None
            note = "Click a highlighted hex to move or the enemy to attack."
            continue
        if not anim and not g.over and (g.turn or action):
            if g.turn:
                action, target = decide(g)
            anim = g.play(action, target)
            if anim:
                i, act, path, dmg = anim
                start = t
                end = t + (0.19 * (len(path) - 1) if act == "move" else 0.62)
                note = (
                    g.fighters[i].kind
                    + {
                        "skill": "  /  "
                        + g.fighters[i].skill.name
                        + (" missed" if dmg is None else f"  /  {dmg} damage"),
                        "move": " advances.",
                        "wait": " ends the turn.",
                        "guard": " braces for the next hit.",
                        "strike": " misses." if dmg is None else f" strikes for {dmg} damage.",
                    }[act]
                )
            else:
                note = (
                    g.skill_block()
                    if action == "skill"
                    else (
                        "Attack requires 4 AP and a target in range."
                        if action == "strike"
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
            paths = g.paths()
            for p, route in paths.items():
                if route and cost(player.pos, route) <= g.ap:
                    D.polygon(screen, (107, 146, 126), hexagon(p, 0.94), 2)
                    D.circle(screen, BLUE, point(p), 3)
            p = pick(project(mouse)) if 100 <= mouse[1] < 620 else None
            if p in paths and paths[p] and cost(player.pos, paths[p]) <= g.ap:
                for q in paths[p]:
                    D.polygon(screen, GOLD, hexagon(q, 0.9), 3)
                label(str(cost(player.pos, paths[p])) + " AP", *point(p), 16, WHITE, True)
        for j in sorted(range(2), key=lambda j: g.fighters[j].pos[1]):
            f = g.fighters[j]
            x, y = point(f.pos)
            c = [BLUE, RED][j]
            swing = 0
            walk = False
            if anim:
                u = (t - start) / (end - start)
                if j == i and act == "move":
                    v = u * (len(path) - 1)
                    k = int(v)
                    x, y = pg.Vector2(point(path[k])).lerp(point(path[k + 1]), v - k)
                    walk = True
                if act in ("strike", "skill"):
                    if j == i:
                        swing = math.sin(u * math.pi)
                        tx, ty = point(g.fighters[1 - j].pos)
                        if f.kind == "Archer":
                            arrow = pg.Vector2(x, y - 46).lerp((tx, ty - 46), min(1, u * 1.7))
                            D.line(
                                screen,
                                GOLD,
                                arrow,
                                arrow + pg.Vector2(x - tx, y - ty).normalize() * 30,
                                4,
                            )
                            D.circle(screen, WHITE, arrow, 4)
                        else:
                            x += (tx - x) * 0.26 * swing
                            y += (ty - y) * 0.26 * swing
                    elif 0.35 < u < 0.93:
                        label(
                            "MISS" if dmg is None else ("BLOCK" if not dmg else "-" + str(dmg)),
                            x,
                            y - 110 - u * 30,
                            26,
                            RED,
                            True,
                        )
                        if dmg:
                            x += math.sin(u * 40) * 4
            x, y = int(x), int(y)
            D.ellipse(screen, INK if f.hp else (86, 29, 22), (x - 43, y - 8, 86, 24))
            if f.hp:
                D.ellipse(screen, c, (x - 43, y - 8, 86, 24), 3)
            sprite = knight(j, t, walk, swing, f.guard, not f.hp, f.kind)
            if point(player.pos)[0] > point(foe.pos)[0]:
                sprite = pg.transform.flip(sprite, True, False)
            screen.blit(
                sprite,
                (
                    x - sprite.get_width() // 2,
                    y - ((110 if f.kind == "Peasant" else 100) if f.hp else 66),
                ),
            )
            if f.hp:
                D.rect(screen, INK, (x - 32, y + 20, 64, 8))
                D.rect(screen, c, (x - 30, y + 22, 60 * f.hp / f.stats.hp, 4))
        screen = hud
        screen.fill(INK)
        crop = view.clip(world.get_rect())
        dest = pg.Rect(
            round((crop.x - view.x) * 1280 / view.w), 100, round(crop.w * 1280 / view.w), 520
        )
        pg.transform.scale(world.subsurface(crop), dest.size, screen.subsurface(dest))
        D.rect(screen, INK, (0, 0, 1280, 99))
        D.line(screen, GOLD, (0, 98), (1280, 98))
        for j, f in enumerate(g.fighters):
            x = 32 + j * 891
            c = [BLUE, RED][j]
            label(f.kind.upper() + ["   /   YOU", "   /   ENEMY"][j], x, 12, 19, c)
            D.rect(screen, (61, 58, 53), (x, 44, 325, 8))
            D.rect(screen, c, (x, 44, int(325 * f.hp / f.stats.hp), 8))
            label(
                f"{f.hp} / {f.stats.hp} HP      {f.armour} ARMOUR"
                + ("     GUARDED" if f.guard else ""),
                x,
                60,
                16,
            )
        label("THE CARRION COMPANY", 640, 24, 15, GOLD, True)
        label("Blood and Mud", 640, 47, 30, WHITE, True, True)
        label("Change units   [Tab]", 640, 81, 15, GOLD, True)
        D.rect(screen, INK, (0, 620, 1280, 100))
        D.line(screen, GOLD, (0, 620), (1280, 620))
        label(f"ROUND {g.round:02d}", 26, 638, 16, GOLD)
        label("Duel over" if g.over else ("Enemy turn" if g.turn else "Your turn"), 26, 663, 22)
        label(f"{g.ap} / 8 AP", 180, 638, 18, BLUE if not g.turn else RED)
        label("A Attack   |   S Skill   |   G Guard", 298, 640, 14, MUTED)
        if anim and act == "skill":
            label(note, 640, 128, 19, GOLD, True)
        elif buttons[1].collidepoint(mouse):
            info = player.skill
            chance, power = preview(player, foe, skill=True)
            status = g.skill_block() if not g.turn else "Enemy turn"
            D.rect(screen, INK, (380, 512, 520, 100))
            D.rect(screen, GOLD, (380, 512, 520, 100), 1)
            label(
                f"{info.name}   /   {info.ap} AP   /   Range {info.minimum}-{info.reach}   /   Every 2 rounds",
                640,
                531,
                17,
                GOLD,
                True,
            )
            label(info.effect, 640, 561, 16, WHITE, True)
            label(
                status
                or f"{chance}% hit   /   {power} before armour   /   {max(0, power - foe.armour)} HP damage",
                640,
                590,
                16,
                BLUE,
                True,
            )
        hovered = pick(project(mouse)) if 100 <= mouse[1] < 620 else None
        if ready and not anim and buttons[0].collidepoint(mouse):
            hovered = foe.pos
        if hovered and ready and not anim:
            kind = TILES[hovered]
            hint = f"{kind}   /   {EFFECT[kind]}"
            if hovered in paths and hovered != player.pos:
                hint = (
                    f"{kind}   /   {cost(player.pos, paths[hovered])} AP route   /   {EFFECT[kind]}"
                )
            if hovered == foe.pos:
                chance, power = preview(player, foe)
                status = "In range" if near else "Out of range"
                hint = f"{kind}   /   {status}   /   {chance}% hit   /   {power} before armour"
            label(hint, 180, 668, 14, WHITE)
        else:
            label(note, 180, 668, 13, MUTED)
        for j, r in enumerate(buttons):
            on = [ready and near and g.ap >= 4, ready and not g.skill_block(), ready, ready, True][
                j
            ]
            D.rect(screen, (68, 62, 46) if on and r.collidepoint(mouse) else (33, 39, 40), r)
            D.rect(screen, GOLD if on else (66, 69, 65), r, 1)
            label(
                [
                    "Shoot   4 AP" if player.kind == "Archer" else "Strike   4 AP",
                    player.skill.name,
                    "Guard   2 AP",
                    "End turn",
                    "Restart",
                ][j],
                r.centerx,
                r.centery - (10 if j == 1 else 0),
                16,
                WHITE if on else MUTED,
                True,
            )
            if j == 1:
                label(
                    f"Round {player.ready_round}"
                    if player.ready_round > g.round
                    else f"S   /   {player.skill.ap} AP",
                    r.centerx,
                    r.centery + 12,
                    13,
                    GOLD,
                    True,
                )
        if g.over and not anim:
            D.rect(screen, INK, (400, 265, 480, 138))
            D.rect(screen, GOLD, (400, 265, 480, 138), 2)
            label(
                "Victory" if not foe.hp else "Defeat" if not player.hp else "Draw",
                640,
                310,
                42,
                GOLD,
                True,
                True,
            )
            label("Press R to fight again", 640, 367, 19, WHITE, True)
        window.fill("black")
        pg.transform.smoothscale(screen, area.size, window.subsurface(area))
        pg.display.flip()


if __name__ == "__main__":
    run()
