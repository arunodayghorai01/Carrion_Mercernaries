# Duel combat rules

The fixed board uses odd-row offsets. Deployment initiative determines who acts first. Each activation starts with up to 8 AP and ends on wait, rest, guard or fewer than 2 AP. Guard costs 2 AP and ends the turn. It reduces the next successful hit by up to 3 before expiring on the next activation. The duel ends on death or after 100 rounds.

## Experimental skirmish tactics

Opportunity attacks apply in all skirmishes. Facing, formations and overlapping Spearwall reactions are always active during play.

Six directions run clockwise from east. The final incoming edge determines which side of the defender an attack reaches. The values below apply in Tactics mode only.

| Approach | Hexes | Melee aim | Shield block | Base power | Extra defender morale | Extra attacker morale |
|---|---:|---:|---|---:|---:|---:|
| Front | 3 | Unchanged | Full | 1.00x | 0 | 0 |
| Side | 2 | +5 points | Half | 1.15x | -5 | +2 |
| Rear | 1 | +10 points | None | 1.50x | -15 | +5 |

Normal strikes, skills, arrows and reactions use these power and morale values. Bows keep their own accuracy and cover rules. Spearwall retains its fixed hit and push rolls. Multiply weapon and skill power by the directional and elevation factors together, then round once to the nearest integer with halves up. Woods, guard, fatigue, shield absorption and armour still apply. A downhill rear strike with a 4-power sword has 4 x 1.5 x 1.5 = 9 power before mitigation.

Only HP damage earns the extra morale changes. A side wound normally costs the defender 13 morale and gives the attacker 6. A rear wound normally costs 23 and gives 9. These totals include the usual -8 and +4 for wounding. Other events such as armour breaking and the 0 to 100 morale limits still apply. Misses and hits fully absorbed by a shield give no directional morale change.

A rear wound disrupts a surviving defender until the start of their next activation. All their Shield Wall and Spear Line links break immediately. An individual brace remains active. Links can form again only if the usual facing, adjacency, equipment and stance requirements still hold. Repeated hits do not extend the effect past the next activation.

- Movement faces the step taken. Deliberate strikes face their target. Being hit or pushed does not turn the defender. Q previews a 1 AP pivot. Braced fighters cannot pivot. A spare AP remains spendable on turning.
- Any attempted step, including a routed escape, from a threatened adjacent hex, including circling to another adjacent hex, can trigger one normal melee strike per eligible enemy between their activations. Resolve in initiative order before the step. Spend normal strike stamina and no AP. Bows, routed units, spent reactors, fences and insufficient stamina exclude reactions. A strike pins the mover on the departure hex until the activation ends, even on a miss. Only completed steps cost movement AP and stamina. Other legal actions remain available. Forced pushes do not provoke strikes.
- Spearwall still checks all approaches on entry. Overlapping walls react in initiative order until displacement, death or routing. Movement is charged once. A reaction risk preview uses visible contacts and assumes survival.
- Adjacent aligned allies with intact shields form Shield Wall. A braced spear pair forms Spear Line instead. Turning, separating, routing, death, broken equipment and lost stances can disrupt a link. The UI reports broken links. Links currently influence AI positioning without a stat bonus.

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
- Both bow attacks start with fixed base accuracy. Shoot costs 4 AP at 40% (range 1-4). Long Shot costs 6 AP at 90% (range 2-6), with +1 base damage and the usual skill cooldown. Terrain damage and shield checks still apply.

## Stamina and Resolve

Both modes use the [SIM-01 unit, equipment, action and fatigue tables](../plans/SIM-01.md#balance-values-in-playtesting). These values are live in the development build and subject to tuning.

- Initiative equals base Resolve minus armour and shield penalties plus floor((morale − 75) / 5) and a seeded integer from 0 through 10. Everyone currently deploys at neutral morale. Higher initiative acts first. Ties favour higher stamina, then a seeded shuffle. Order persists through rounds. Casualties and lost units are skipped. Resolve does not alter morale losses.
- Armour and shields reduce maximum stamina for the battle, even after breakage. Movement charges for steps actually taken, including a repelled entry. Ridge and grass cost 4 STA. Linked roads cost 2. Shrubs add 2 and wrecks add 4 before uphill doubling or downhill multiplication by 0.75. Round each step to the nearest integer, halves up.
- A strike or skill uses pre-action fatigue and costs stamina even on a miss. Subtract the stage accuracy penalty after morale, including bow shots. Reduce damage after terrain and guard, before armour and shield mitigation. Round halves up. Low single-digit damage can stay unchanged after rounding. Spearwall keeps its separate 90% hit and 70% push rolls. It requires 23 STA to start, spends 18 and consumes 5 per reaction, including misses. The stance ends when another reaction is unaffordable.
- At activation recover 10 STA, then calculate AP from fatigue, injuries and morale with a floor of 2. Mid-turn fatigue affects the next attack immediately and AP on the next activation. Guard costs 4 STA and restores 5. Wait restores twice the unused AP. Rest (T) consumes the remaining turn for 30 STA. Recovery cannot exceed maximum stamina. Guard and Rest receive no unused-AP bonus.

In the A3 trial, Cleave costs 21 STA (previously 22) for both manual and automated attacks, including duels. Its AP cost, damage and injury rolls are unchanged. Fatigue thresholds and activation recovery remain unchanged.

## Morale and squad turns

The duel tracks morale for display only. In First Skirmish each fighter starts at 75, capped at 0–100. The white flag is rolled at 90 and fully extended at 10. Morale changes are logged. Multiple effects can stack on one event.

| Trigger | Gain | Loss |
|---|---|---|
| Direct HP damage | Attacker +4 | Victim −8 |
| Successful shield block | Defender +3 | |
| Armour breaks | Attacker +5 | Defender −10 |
| Shield breaks through wear | Attacker +4 | Defender −8 |
| Kill | Killer +12, living teammate +6 | Fallen ally within 4 hexes −20, otherwise −10 |
| Boss | Boss kill +20 instead of +12 | Face enraged boss −8 |
| Bleeding or lost arm | | −3 per bleed tick, −20 for arm loss |
| HP thresholds | Narrow escape +5 if surviving below 25% with damage at least equal to remaining HP | Below 50% −10, below 25% another −15 |
| Formation | Ally within 3 hexes engages adjacent enemy +3, numerical advantage +5 | Two adjacent foes −12, outnumbered −8, last survivor −15, ally breaks −10 |

Formation, boss rage, narrow escape and HP thresholds trigger once per fighter per battle. Enemy boss presets are available in both modes. The last-survivor penalty applies only when a casualty leaves exactly one teammate. A nearby ally can trigger the engagement bonus once per fighter.

| Score | Effect in skirmish |
|---|---|
| 90–100 Confident | +5 percentage points to attack accuracy |
| 70–89 Steady | Normal |
| 50–69 Concerned | −3 points |
| 30–49 Shaken | −5 points |
| 10–29 Wavering | −10 points and −1 AP at activation |
| 0–9 Broken | Automatically move away from the nearest threat, or wait if trapped |

Accuracy modifiers apply to normal attacks and weapon skills. Spearwall retains its independent rolls. A routed skirmisher drops guard and Spearwall and automatically follows a low-AP path to any outer row or column, preferring safe routes. If the unit recovers to 10 or more before reaching the edge, it can act normally again. A routed fighter on an edge, including one who breaks there, is immediately Lost for this battle. The fighter leaves the board and turn order with HP intact. No kill, corpse or death penalty is credited. A side with no remaining fighters loses. A rematch restores the configured roster. Duels still display morale only.

Battle(seed, kind, kit) retains the 2v2 default. Battle(seed, rosters=(allies, enemies)) accepts two lists of 1–8 Fighter templates. Each match rebuilds fresh fighters. IDs follow interleaved roster order starting with an ally, followed by remaining soldiers on the longer side. Battle.side maps each ID to 0 or 1. Restarting with the same roster and seed preserves deployment. Command(actor, action, target, cell) accepts an enemy ID for strike or skill, a destination for move and neither for guard, wait, rest or wall. Invalid commands return False without advancing the RNG. Use the same starting equipment and accepted commands to replay a seed. The cap is 100 rounds.

### End battle or pursue

When all remaining enemies are Routed and every opposing pair is at least four hexes apart, the skirmish pauses after playback. Enter accepts victory and records Command(actor, "end_battle") for replay. Enemies still present become Lost with the condition Allowed to flee, without additional kills or damage. Esc continues pursuit. The offer stays dismissed until the conditions fail and become true again. Ordinary elimination takes precedence.

## Bow positioning

Shoot and Long Shot gain 10 percentage points if the shooter is higher than the target, once regardless of height difference. Existing morale, fatigue and cover rules follow. If any on-field enemy occupies a neighbouring hex, multiply final aim and the pre-cover threshold by 0.30 and round each half up. This applies once regardless of enemy count or which enemy is targeted. The gap between thresholds is the interception chance. A fresh level shot with fence cover under pressure hits on 1-9 and strikes the fence on 10-12. Long Shot still requires at least two hexes.

## Partial cover

Shoot and Long Shot use partial cover on the five layered skirmish maps and Random. Classic, duels, melee, Spearwall, visibility and movement are unchanged. The existing attack line test runs first. An obstructed attack is illegal and costs nothing.

| Source | Level or uphill | Shooting downhill |
|---|---:|---:|
| Clear shot or shrub | 0 | 0 |
| Fence on the final ray edge into the target | −10 points | −5 points |
| Target occupies broken cart debris | −20 points | −10 points |

Use the strongest source once. Shooting from any higher elevation halves the penalty once. A fence near the shooter or debris along the path gives no protection unless it meets the table condition. Subtract the penalty after fatigue and morale, to a minimum of zero. Damage, armour and shield calculations remain unchanged.

Use a single 1–100 roll. For example, a fresh, steady archer shooting through a final fence edge on level ground hits on 1–30, strikes the fence on 31–40 and misses on 41–100. All three outcomes spend the usual AP, stamina and applicable cooldown. Only a hit can roll for a shield block.

## Living Battlefield - v0.0.3-dev

Outside Classic and Duel, connected road steps cost 1 AP. Shrubs add 1 and wrecks add 2 before the uphill multiplier. Shrubs provide no protection. Broken carts provide partial cover. Trees, rocks, covered carts and ruined houses are impassable. Fences block crossing and melee, including long thrusts and Spearwall. Shots can pass over fences with a possible accuracy penalty. Props are permanent.

Personal sight in hexes starts at 6 for Peasant and Axeman, 7 for Spearman, Swordsman and Tithebreaker, 8 for the Warden and 9 for Archer. Unarmoured adds 1, Chainmail and Brigandine subtract 1, Plate subtracts 2. Other equipment is neutral. These provisional values follow the equipped suit even at zero durability.

Vision combines all active observers on a side. Eye height is terrain plus one. Terrain and solid objects at or above an intervening ray block sight. Standing units allow sight. Bows shoot over allies without penalty. Intervening enemies still block arrows on layered maps. Melee lines remain blocked by standing units. A spotted target still requires personal range and a clear attack line. A move stops after the step that reveals a new enemy. Pursuit requires seeing all surviving enemies. V shows the entire battlefield in spectator mode. Friendly fire remains disabled.
