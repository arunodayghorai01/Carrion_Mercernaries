# Duel combat rules

The fixed board uses odd-row offsets. The player acts first. Each activation starts with 8 AP and ends on wait, guard or fewer than 2 AP. Guard costs 2 AP and ends the turn. It reduces the next successful hit by up to 3 before expiring on the next activation. The duel ends on death or after 100 rounds.

## Terrain
Water is low, grass, woods and mud are level, and ridge is high. Rocks and occupied tiles block movement. For each step pay the destination cost (water 4, grass 2, others 3), doubled once for any climb. The route preview uses the cheapest total AP. The AI prefers higher expected damage among equally cheap attack positions.

## Attack
Hover over the target hex or attack button to see hit chance and damage before armour. A strike costs 4 AP even on a miss. Check hex distance against unit reach. There is no line-of-sight test yet. Roll 1 through 100 inclusive against the percentage below. Misses leave guard intact. Each new interactive duel receives a fresh seed. Tests can pass Duel(seed=...) for repeatable rolls.

Start at 85%. Add 10 points downhill or subtract 10 uphill. Subtract 10 from water, 5 from mud and 15 against woods. Apply the close-range archer penalty of 1 to base damage before multiplying downhill damage by 1.5, rounded half up. Subtract 1 against woods, then guard, then armour. Armour loses the amount absorbed. Damage cannot drop below zero.

## Reference
Rows are origin, columns are destination. Each entry is movement AP / hit percent / swordsman damage before guard and armour.

| From | Water | Grass | Woods | Mud | Ridge |
|---|---|---|---|---|---|
| Water | 4/75/4 | 4/65/4 | 6/50/3 | 6/65/4 | 6/65/4 |
| Grass | 4/95/6 | 2/85/4 | 3/70/3 | 3/85/4 | 6/75/4 |
| Woods | 4/95/6 | 2/85/4 | 3/70/3 | 3/85/4 | 6/75/4 |
| Mud | 4/90/6 | 2/80/4 | 3/65/3 | 3/80/4 | 6/70/4 |
| Ridge | 4/95/6 | 2/95/6 | 3/80/5 | 3/95/6 | 3/85/4 |
Skills use the same terrain and armour rules. Feint ignores guard. Shield Bash reduces the next activation to 6 AP on hit. Long Thrust, Cleave and Aimed Shot modify base damage before elevation. Accuracy bonuses use percentage points capped at 100. Each skill is available again two rounds after use, including misses. See SKILLS in src/carrion/combat/duel.py for costs and ranges.
