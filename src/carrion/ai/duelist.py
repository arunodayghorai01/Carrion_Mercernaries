from carrion.combat.duel import Duel, cost, distance, preview


def decide(game: Duel):
    a, b = game.fighters[game.turn], game.fighters[1 - game.turn]
    reach = a.stats.reach
    if not game.skill_block():
        chance, power = preview(a, b, skill=True)
        accuracy, damage = preview(a, b)
        # Prefer two normal attacks when they have better combined value.
        if (
            distance(a.pos, b.pos) > reach
            or a.skill.ap == 4
            or power * chance >= accuracy * damage * (game.ap // 4)
            or damage < b.hp + b.armour <= power
        ):
            return "skill", None
    if distance(a.pos, b.pos) <= reach:
        return ("strike" if game.ap >= 4 else "guard"), None
    paths = game.paths()
    targets = [q for q in paths if distance(q, b.pos) <= reach]
    if not targets:
        return "wait", None

    def score(q):
        chance, damage = preview(a, b, q)
        return cost(a.pos, paths[q]), -chance * damage, -distance(q, b.pos), q

    dest = min(
        targets,
        key=score,
    )
    route = paths[dest]
    while route and cost(a.pos, route) > game.ap:
        route = route[:-1]
    if route:
        return "move", route[-1]
    return "guard", None
