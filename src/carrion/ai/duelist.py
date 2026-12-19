from carrion.combat.duel import Duel, cost, distance, exertion, forecast, routes


def decide(game: Duel):
    a, b = game.fighters[game.turn], game.fighters[1 - game.turn]
    reach = a.arm.reach
    if a.stamina < 16:
        return "rest", None
    if a.wall:
        return "guard", None
    if (
        not game.wall_block()
        and a.stamina >= 23
        and b.arm.reach == 1
        and 4 <= distance(a.pos, b.pos) <= 5
        and game.round % 2
    ):
        return "wall", None
    if not game.skill_block():
        special = forecast(a, b, skill=True)
        normal = forecast(a, b)
        # Prefer two normal attacks when they have better combined value.
        if (
            distance(a.pos, b.pos) > reach
            or a.skill.ap == 4
            or special.expected >= normal.expected * (game.ap // 4)
            or normal.normal.hp < b.hp <= special.normal.hp
        ):
            return "skill", None
    if distance(a.pos, b.pos) <= reach:
        return ("strike" if game.ap >= 4 else "guard"), None
    paths = routes(a, game.tiles, {b.pos})
    targets = [q for q in paths if distance(q, b.pos) <= reach]
    if not targets:
        return "wait", None

    def score(q):
        shot = forecast(a, b, q)
        return cost(a.pos, paths[q]), -shot.expected, -distance(q, b.pos), q

    dest = min(
        targets,
        key=score,
    )
    route = paths[dest]
    while route and (
        cost(a.pos, route, game.tiles) > game.ap or exertion(a.pos, route, game.tiles) > a.stamina
    ):
        route = route[:-1]
    if route:
        return "move", route[-1]
    return "guard", None
