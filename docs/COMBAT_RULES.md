# Duel combat rules

The fixed board uses odd-row offsets. The player acts first. Each activation starts with 8 AP and ends on wait, guard or fewer than 2 AP. Guard costs 2 AP and ends the turn. It reduces the next successful hit by up to 3 before expiring on the next activation. The duel ends on death or after 100 rounds.

## Terrain
Water is low, grass, woods and mud are level, and ridge is high. Rocks and occupied tiles block movement. For each step pay the destination cost (water 4, grass 2, others 3), doubled once for any climb. The route preview uses the cheapest total AP. The AI prefers higher expected damage among equally cheap attack positions.

## Attack
Hover over the target hex or attack button to see hit chance and HP damage after protection. A strike costs 4 AP even on a miss. Check hex distance against unit reach. There is no line-of-sight test yet. Roll 1 through 100 inclusive against the percentage below. Misses leave guard intact. Each new interactive duel receives a fresh seed. Tests can pass Duel(seed=...) for repeatable rolls.

Start at 85%. Add 10 points downhill or subtract 10 uphill. Subtract 10 from water, 5 from mud and 15 against woods. Apply the close-range archer penalty of 1 to base damage before multiplying downhill damage by 1.5, rounded half up. Subtract 1 against woods, then guard, then armour. Armour loses the amount absorbed. Damage cannot drop below zero.

## Reference
Rows are origin, columns are destination. Each entry is movement AP / hit percent / raw sword damage before guard and armour.

| From | Water | Grass | Woods | Mud | Ridge |
|---|---|---|---|---|---|
| Water | 4/75/4 | 4/65/4 | 6/50/3 | 6/65/4 | 6/65/4 |
| Grass | 4/95/6 | 2/85/4 | 3/70/3 | 3/85/4 | 6/75/4 |
| Woods | 4/95/6 | 2/85/4 | 3/70/3 | 3/85/4 | 6/75/4 |
| Mud | 4/90/6 | 2/80/4 | 3/65/3 | 3/80/4 | 6/70/4 |
| Ridge | 4/95/6 | 2/95/6 | 3/80/5 | 3/95/6 | 3/85/4 |
Skills use the same terrain and armour rules. Feint ignores guard. Shield Bash reduces the next activation to 6 AP on hit. Long Thrust, Cleave and Aimed Shot modify base damage before elevation. Accuracy bonuses use percentage points capped at 100. Each skill is available again two rounds after use, including misses. See SKILLS in src/carrion/combat/duel.py for costs and ranges.


## Iron and Blood equipment
Class determines starting HP and default gear. Weapon determines damage, reach, penetration and active skill. A mace gives Crush (+2 base damage at 6 AP). Short sword requires an intact shield for Shield Bash. A bow prevents carrying a shield. See src/carrion/combat/gear.py for the exact tables.

On a successful hit, apply terrain and guard, then roll for a shield block (wood 20%, iron 30%). The shield absorbs at most its remaining durability. Overflow reaches the body. A successful shield block prevents stagger. Guard works even without a shield. The hit percentage and block percentage are separate rolls.

For remaining power, multiply resistance to the weapon family by the fraction left after penetration and by (1 + current durability / maximum durability) / 2. Round the absorbed amount to nearest, halves up. Armour cannot absorb more than its remaining durability and always lets at least 1 point through on a positive body hit. Wear is the power reaching the body, doubled for blunt damage. Broken armour stops protecting. Armour wear and HP loss are separate amounts.

Example: a sword hit for 4 against intact mail with no shield has 60% slash resistance reduced by 10% penetration to 54%. Mail absorbs 2 and takes 4 wear. The fighter loses 2 HP. A mace hit for 4 against the same fresh mail uses 15% blunt resistance and 25% penetration, so the fighter loses 4 HP and the mail takes 8 wear.
The enemy-only Tithebreaker has 18 HP. Last Levy adds 2 base damage before terrain while alive at 9 HP or less, including Shield Bash. The passive changes neither accuracy nor armour.

## Weapon rules
- Spearwall (6 AP, W or 6) immediately locks the current hex until the owner's next activation. Guard preserves it. Long Thrust remains on S.
- Each step from outside the adjacent ring into it interrupts the route. Roll independently for a spear hit (90%, normal armour mitigation, no shield roll) and a one-hex push (70%, even on a miss). A surviving mover returns to its previous hex on a push, otherwise it stays on the entry hex. Only steps through entry cost AP. Re-entry can trigger again. Standing beside the spear or moving within the ring does not trigger it.
- Cleave costs 6 AP. On a surviving target taking HP damage, off-hand loss has a 25% chance against intact chainmail, brigandine or plate and 50% otherwise. It destroys the shield and subtracts 2 AP on each subsequent activation for the duel. It cannot stack.
- Sword and short sword basic Slash attacks that damage a survivor have a 10% bleed chance unless protected by the same intact metal armour at impact. Bleeding deals 1 HP at the beginning of each of the next three activations. Reapplying refreshes the timer.
- Both bow attacks override terrain accuracy. Shoot costs 4 AP at 40% (range 1-4). Long Shot costs 6 AP at 90% (range 2-6), with +1 base damage and the usual skill cooldown. Terrain damage and shield checks still apply.
