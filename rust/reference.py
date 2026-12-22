"""Print deterministic battlefield results for the Rust integration test."""

from types import SimpleNamespace

from carrion.combat.battlefield import Board, edge, ray
from carrion.combat.duel import routes

board = Board("Greenfields")
board.place("Tree", [(4, 3)])
board.place("Shrub", [(3, 4)])
board.place("Wreck", [(5, 4)])
board.heights[3, 4] = 1
board.heights[2, 4] = -1
board[2, 4] = "Water"
board.roads.update([(3, 3), (3, 2)])
board.fences.add(edge((3, 3), (2, 3)))
for start in [(3, 3), (0, 0), (19, 15), (3, 4)]:
    for target in sorted(board):
        print(list(ray(start, target)))
    print(sorted(board.sight(start, 7)))
    for budget, stamina, wall in [(8, 14, False), (9999, 0, False), (8, 14, True)]:
        actor = SimpleNamespace(pos=start, stamina=stamina, wall=wall)
        for cell, path in sorted(routes(actor, board, {(4, 4)}, budget).items()):
            print(cell, path)
