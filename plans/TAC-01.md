# TAC-01 · Facing, flanking, formations and reactions

| Field | Value |
|---|---|
| State | In development |
| Target | v0.2.0 prototype |
| Updated | 2026-12-20 |
| Owners | Combat, tactical AI, rendering and interface |
| Dependencies | [Battle release](UX-01.md), [BAT-02](BAT-02.md), [AI-01](AI-01.md), [SIM-01](SIM-01.md) |

## Player goal and current behaviour

Pin a shield bearer with a spearman, manoeuvre an axeman behind the defender and decide whether to spend AP turning or risk a rear attack. Sprite direction, directional fence cover and Spearwall already exist. This proposal adds a persistent combat facing independent of animations and camera movement.

## Proposed work

1. **Facing.** Store one of six hex directions per fighter. Start facing the opposing deployment. Movement faces the last step and deliberate attacks face the target. Hovering, taking a hit and forced displacement preserve facing. Preview a manual turn before paying for it.
2. **Flanking.** Use three front hexes, two side hexes and one rear hex. For more distant attackers, use the final incoming edge of the existing shot ray. Keep terrain cover separate. Show angle, shield chance and final hit chance before committing.
3. **Reactions.** Mark threatened movement steps. Prototype one opportunity attack per fighter between activations when an enemy tries to flee or otherwise step off a threatened hex, including circling. Check that the reactor is alive, able to fight, has stamina and has a legal attack. Process reactions in initiative order and recheck each after the previous result. Forced movement never triggers another reaction. Keep Spearwall's existing entry rule distinct.
4. **Formations.** Start with two adjacent allies facing the same way. Shield Wall requires intact shields. Spear Line requires braced spears. Highlight connected members and show which approaches they defend. Break links on routing, death, incompatible facing or loss of equipment. Test formation behaviour before adding numerical bonuses.
5. **AI and feedback.** Extend Hold and Protect to defend exposed sides. Compare the cost of a flanking route with a direct attack. Show facing wedges, reaction sources and broken links. Preserve fog of war and deterministic replay.

## Implemented prototype values

| Approach | Shield block | Melee aim | Power | Extra morale on HP loss, defender / attacker |
|---|---|---|---|---|
| Front | Full | None | 1.00x | 0 / 0 |
| Side | Half | +5 points | 1.15x | -5 / +2 |
| Rear | None | +10 points | 1.50x | -15 / +5 |

Propose 1 AP for a manual pivot to any direction. Keep movement and attack facing changes free. Stack elevation and direction before rounding. A rear wound suspends the defender's links until their next activation. See the [combat rules](../docs/COMBAT_RULES.md#experimental-skirmish-tactics). Start with an opportunity attack costing the weapon's normal stamina and no AP, limited to one per activation cycle. Test these values separately. Multiple Spearwalls should resolve in initiative order and stop when the mover dies or leaves the threatened hex. Decide whether front-only Spearwall replaces the current six-direction stance after a side-by-side playtest.

## Phase B delivery plan | 20 December 2026

These are proposed experiments. Keep F2 opt-in throughout development. Use the final [Phase A](UX-01.md) control and capture a Tactics-on run before adding bonuses to isolate the existing directional rules.

1. **Shield Wall.** Trial +10 percentage points of shield block against frontal hits for linked fighters with intact shields. No stacking per neighbour or bonus on side and rear attacks. Recalculate before each hit. Test two and three fighters, broken shields, pivoting and rear disruption against the forecast.
2. **Spear Line.** Keep the existing initiative order and one reaction per eligible spear per entry. Trial a 1 STA discount on the first linked frontal reaction per fighter per activation cycle, from 5 to 4 STA. Keep the original brace reserve and entry rolls. Recheck links and eligibility after every strike. No extra attacks or charges after pushback, routing or death.
3. **Cohesion and disruption.** Trial 2 points less morale loss on ordinary wounds while linked. A hostile loss of the last link costs a proposed 3 morale once per fighter per activation cycle. Exclude voluntary movement, pivots and stance expiry. Rear wounds retain their existing penalty without an additional break penalty on the victim. Do not propagate penalties recursively through routed allies. Test repeated breaks and reforming for morale exploits.
4. **AI coordination.** Compare adjacent aligned posts, protecting archers and controlling approaches against attack cost and flank risk. Respect Hold, Protect, fog and available AP. Verify units can abandon a dangerous formation without oscillating. Check both AI sides with the same scenarios.
5. **Playback.** Animate pivots, shield blocks, coordinated thrusts, rear hits and broken links from resolved combat events. Show active bonuses and reasons for lost links. Compare identical inputs at 1x, 2x and 4x for consistent damage, stamina and morale. Verify readable effects at both window sizes.
6. **Validation.** Run the final tactical build on five maps, seeds 0 to 9 and 6v8, 8v6 and 6v6 per seed. Extend the simulation tool to record tactics mode, facing, reaction use, disruption, formation turns, break reasons, damage prevented and morale changes. Compare the 150 tactical matches with both controls. Add scripted formation-heavy encounters separately if natural links are rare.
7. **Default decision.** Recommend enabling Tactics by default only after deterministic replay, correct previews, no unresolved stalls or invalid actions, acceptable performance, clear controls for new players and no dominant formation or automatic rout chain. Review side bias, casualties and duration by map and matchup. Keep standard mode available. If evidence is inconclusive retain opt-in.

## Acceptance checks

- [ ] Rotate all six facings through front, side and rear attacks. Verify shield loss, no shield, ranged cover and actual rolls against the preview.
- [ ] In a 2v1 fight, compare a frontal attack with a flank. Rotate the defender and confirm the exposed side changes immediately.
- [ ] Cross overlapping reaction zones. Stop a route on death, displacement or immobilisation. No pushback loops, duplicate attacks or stamina charges for cancelled reactions.
- [ ] Break and reform a shield pair and spear line. Verify the indicator and AI update after a casualty, routing or a facing change.
- [ ] Replay mixed manual and delegated 6v8 battles at all speeds. Check that a hidden enemy never appears in a threat overlay.

## Prototype evidence

F2 at battlefield selection enables the [experimental rules](../docs/COMBAT_RULES.md#experimental-skirmish-tactics) in the local development build. [Regression tests](../tests/test_tactics.py) exercise 36 facing/approach pairs, two attackers, ranged cover, reaction ordering and cancellation, paid pivots, link breakage, fog and a mixed 6v8 replay at three speeds.

Before the directional damage update, ten additional autonomous 6v8 battles used seeds 3 and 7 on all five presets with the baseline kits. All 1,587 commands were accepted in 7 to 11 rounds, with 51 pivots and 62 opportunity strikes. Five braces produced no Spearwall contacts in this sample. Scripted overlapping-wall tests cover holds and pushback. Full tactical balance, formation AI and live readability still require review. Links have no numerical buff. Spearwall retains all six approaches.

The directional update adds tests for exact wound morale, armour, full blocks, zero power, high ground, formation recovery, reaction damage, visible rear targets, finishing blows and Hold orders. Broader tactical balance and formation playtesting remain open.

After the update, the same ten tactical fixtures finished in 6 to 10 rounds with 1,438 accepted commands. Of 346 deliberate attacks, 241 were frontal, 61 side and 44 rear. There were also 42 opportunity attacks. These fixtures check behaviour and stability. The 150 standard matches still matched the pre-prototype baseline, excluding timings.

## Revision history

| Date | Change | Reason |
|---|---|---|
| 2026-12-19 | Proposed staged tactics prototype | Isolate directional combat before combining it with reactions and formations. |
| 2026-12-19 | Added directional power, morale, temporary disruption and AI targeting | Make exposed sides consequential without bypassing armour. |
| 2026-12-20 | Planned Phase B formation experiments and default decision | Keep provisional bonuses distinct from verified behaviour. |
