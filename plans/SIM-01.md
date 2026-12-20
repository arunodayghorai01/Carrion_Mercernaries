# SIM-01 · Fatigue, Endurance & Resolve

| Field | Value |
|---|---|
| State | In development · balance provisional |
| Target | v0.0.4-dev |
| Updated | 2026-12-19 |
| Planning owner | [Quartermaster](../docs/TEAM.md) |
| Related work | BAT-01 turn order, BAT-02 controls, AI-01 decisions, UX-01 presentation |

## Player goal and current behaviour

Choose when to spend energy, rest or press an attack. See which fighter acts first and why. The [current skirmish](../docs/FUTURE_FEATURES.md#sim-01--stamina-morale-and-retreat) has AP, morale, routing and pursuit. Both battle modes now use stamina across activations and Resolve for opening initiative. All numbers below are provisional playtest values.

## Development scope

1. Give each fighter stamina and Resolve. Apply armour and shield penalties together.
2. Order the opening round by descending initiative across both teams. Show the calculation in the turn queue. Skip casualties and activate each survivor once.
3. Charge stamina for movement, attacks, skills and reactions. Keep existing AP costs. Reject unaffordable actions and charge only traversed steps.
4. Apply exhaustion penalties and add Rest. Keep a recovery option available at zero stamina.
5. Have AI compare route costs, reserve energy for reactions, rest when safe and consider exhausted targets.
6. Show stamina bars, condition, Resolve, initiative and projected AP and stamina costs. Add a Rest icon, breathing cues and recovery log entries.
7. Test both battle modes, replay consistency and 6v8 balance. Record results before tuning.
8. Update controls, rules, tracker, roadmap and project log before release review.

## Balance values in playtesting

| Unit | Stamina | Resolve |
|---|---:|---:|
| Peasant | 80 | 30 |
| Swordsman | 100 | 60 |
| Spearman | 100 | 55 |
| Axeman | 120 | 50 |
| Archer | 90 | 65 |
| Tithebreaker | 140 | 75 |
| Fen Warden | 160 | 85 |

| Equipment | Maximum stamina reduction | Initiative reduction |
|---|---:|---:|
| Unarmoured | 0 | 0 |
| Gambeson | 5 | 2 |
| Leather | 8 | 4 |
| Chainmail | 15 | 8 |
| Brigandine | 20 | 12 |
| Plate | 30 | 18 |
| Wooden shield | 5 | 2 |
| Iron shield | 10 | 5 |

**Opening initiative** = Resolve − equipment reductions + morale modifier + seeded roll from 0 to 10. Break ties by higher remaining stamina, then a seeded draw. For example, a swordsman in chainmail with an iron shield, neutral morale and a roll of 6 scores 53.

| Activity | Proposed stamina cost |
|---|---|
| Movement per hex | Road 2, grass 4, woods 6, mud 8, shallow water 10 |
| Elevation | Uphill ×2, downhill ×0.75 |
| Basic attacks | Sword 8, spear 10, axe 14, mace 15, bow 6 |
| Skills | Shield Bash 12, Feint 10, Long Thrust 14, Cleave 21 (A3), Long Shot 12, Crush 24 |
| Defence | Guard 4, Spearwall 18 plus 5 per reaction |

| Remaining stamina | Condition | Accuracy penalty | Damage penalty | AP before injuries |
|---|---|---:|---:|---:|
| Above 73% | Fresh | 0 | 0 | 8 |
| Above 48% through 73% | Winded | 3 points | 0 | 8 |
| Above 23% through 48% | Fatigued | 8 points | 8% | 7 |
| Above 8% through 23% | Exhausted | 18 points | 18% | 6 |
| 0–8% | Collapsing | 33 points | 28% | 4 |

Accuracy penalties subtract percentage points from hit chance. At 73% stamina, an 80% hit chance becomes 77%. Damage penalties reduce damage proportionally. Disable skills below 8% stamina, subject to the usual affordability check.

**Recovery.** Restore 10 at activation start. Ending a turn returns 2 per unused AP. Rest consumes the remaining turn for 30 instead, without a defence bonus. Guard grants a proposed 5 recovery bonus. Unconsciousness stays outside this plan.

## Implementation decisions for playtesting

Roll once at deployment and preserve order across rounds. Keep morale resistance unchanged. Apply fatigue before action costs, recover before activation AP, and allow Rest for any remaining AP. Count a shrub as 2 extra stamina and a wreck as 4. Require 23 STA to brace, including the first reaction. Halt unaffordable spear reactions. Bow accuracy starts at 40% or 90% before modifiers. AP has a floor of 2. See [implemented rules](../docs/COMBAT_RULES.md#stamina-and-resolve).

## Decisions awaiting review

- Should opening order persist, or should each round recalculate it with current fatigue and morale? Recalculation rewards recovery but makes future turns less predictable.
- Should Resolve also resist morale loss? Define morale and fatigue modifiers before balancing initiative.
- Playtest bow accuracy, fatigue pacing and integer damage rounding in both modes.
- Review the value of Rest after attacking and the 5 STA reaction reserve.

## Acceptance checks

- [x] Check opening order, ties and deaths against the visible queue and repeat with the same seed.
- [x] Compare light and heavy gear on the same route. Verify cancelled actions and interrupted movement against previews.
- [x] Test all stamina thresholds, zero-stamina recovery, Rest, Guard and repeated Spearwall reactions.
- [x] Verify player and AI costs match and replay outcomes agree at 1×, 2× and 4×.
- [ ] Check routing, pursuit and blocked escape routes. Record mirrored 6v8 results and any stalled seeds.
- [ ] Check bars, tooltips, targeting and turn portraits at 1280×720 and 800×450.

Evidence comes from [endurance tests](../tests/test_endurance.py), [skirmish tests](../tests/test_skirmish.py) and [playback comparisons](../tests/test_battlefield.py). See the [log](../log.md) for simulation and headless review. Live input and exhausted pursuit playtesting remain open.

## Revision history

| Date | Change or decision | Reason and evidence |
|---|---|---|
| 2026-12-19 | Captured the initial proposal for review | Player requested stamina, fatigue, recovery, AI, previews and opening Resolve. Balance and later rounds remain undecided. |
| 2026-12-19 | Delayed fatigue and softened penalties | Lowered the 75%, 50%, 25% and 10% thresholds, skill cutoff and each nonzero accuracy and damage penalty by two percentage points. AP amounts and action costs stay unchanged. |
| 2026-12-19 | First playable implementation | Opening initiative fixed for the battle. Both modes share expenditure, recovery, fatigue and Rest. Balance review pending. |
