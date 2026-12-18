import pygame as pg

from carrion.combat.duel import Fighter, adjacent, forecast
from carrion.combat.gear import BOSS
from carrion.rendering.field import point, pose
from carrion.ui.armoury import cycle, slot


def test_boss_lock():
    team = [Fighter((7, 7)), Fighter((12, 7), BOSS)]
    for _ in range(12):
        cycle(team, slot(0, 0).center, 1)
        assert team[0].kind != BOSS
    for n in (1, 2, 3):
        cycle(team, slot(1, n).center, 1)
    boss = team[1]
    assert (boss.weapon, boss.suit, boss.offhand) == ("Short sword", "Unarmoured", "Iron")
    cycle(team, slot(1, 0).center, 1)
    assert team[1].kind != BOSS


def test_last_levy():
    a, b = Fighter((7, 7), BOSS), Fighter((8, 7))
    assert a.hp == 18
    a.hp = 10
    assert forecast(a, b).raw == 3
    a.hp = 9
    assert forecast(a, b).raw == 5
    assert forecast(a, b, skill=True).raw == 4


def test_walk_and_watch():
    start = (8, 7)
    assert len(list(adjacent(start))) == 6
    for dest in adjacent(start):
        feet, headings = pose([dest, (12, 7)], 0, [start, dest], 0.5)
        assert headings[0] == pg.Vector2(point(dest)) - point(start)
        assert headings[1] == feet[0] - feet[1]
    _, directions = pose([(12, 7), start], None, [], 0)
    assert directions[0].x < 0 < directions[1].x
