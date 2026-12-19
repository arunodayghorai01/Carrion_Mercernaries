# TAC-01 · Facing, flanking, formations and reactions

| Field | Value |
|---|---|
| State | In review |
| Target | v0.2.0 proposed |
| Updated | 2026-12-19 |
| Owners | Combat, tactical AI, rendering and interface |
| Dependencies | [Battle release](UX-01.md), [BAT-02](BAT-02.md), [AI-01](AI-01.md), [SIM-01](SIM-01.md) |

## Player goal and current behaviour

Pin a shield bearer with a spearman, manoeuvre an axeman behind the defender and decide whether to spend AP turning or risk a rear attack. Sprite direction, directional fence cover and Spearwall already exist. This proposal adds a persistent combat facing independent of animations and camera movement.

## Proposed work

1. **Facing.** Store one of six hex directions per fighter. Start facing the opposing deployment. Movement faces the last step and deliberate attacks face the target. Hovering, taking a hit and forced displacement preserve facing. Preview a manual turn before paying for it.
2. **Flanking.** Use three front hexes, two side hexes and one rear hex. For more distant attackers, use the final incoming edge of the existing shot ray. Keep terrain cover separate. Show angle, shield chance and final hit chance before committing.
3. **Reactions.** Mark threatened movement steps. Prototype one opportunity attack per fighter between activations when an enemy voluntarily leaves adjacent melee reach. Check that the reactor is alive, able to fight, has stamina and has a legal attack. Process reactions in initiative order and recheck each after the previous result. Forced movement never triggers another reaction. Keep Spearwall's existing entry rule distinct.
4. **Formations.** Start with two adjacent allies facing the same way. Shield Wall requires intact shields. Spear Line requires braced spears. Highlight connected members and show which approaches they defend. Break links on routing, death, incompatible facing or loss of equipment. Test formation behaviour before adding numerical bonuses.
5. **AI and feedback.** Extend Hold and Protect to defend exposed sides. Compare the cost of a flanking route with a direct attack. Show facing wedges, reaction sources and broken links. Preserve fog of war and deterministic replay.

## Starting values for review

| Approach | Shield block chance | Melee accuracy adjustment |
|---|---|---|
| Front | Existing chance | None |
| Side | Half the existing chance | +5 percentage points |
| Rear | No shield roll | +10 percentage points |

Propose 1 AP for a manual pivot to any direction. Keep movement and attack facing changes free. Apply no extra damage multiplier. Start with an opportunity attack costing the weapon's normal stamina and no AP, limited to one per activation cycle. Test these values separately. Multiple Spearwalls should resolve in initiative order and stop when the mover dies or leaves the threatened hex. Decide whether front-only Spearwall replaces the current six-direction stance after a side-by-side playtest.

## Acceptance checks

- [ ] Rotate all six facings through front, side and rear attacks. Verify shield loss, no shield, ranged cover and actual rolls against the preview.
- [ ] In a 2v1 fight, compare a frontal attack with a flank. Rotate the defender and confirm the exposed side changes immediately.
- [ ] Cross overlapping reaction zones. Stop a route on death, displacement or immobilisation. No pushback loops, duplicate attacks or stamina charges for cancelled reactions.
- [ ] Break and reform a shield pair and spear line. Verify the indicator and AI update after a casualty, routing or a facing change.
- [ ] Replay mixed manual and delegated 6v8 battles at all speeds. Check that a hidden enemy never appears in a threat overlay.

## Revision history

| Date | Change | Reason |
|---|---|---|
| 2026-12-19 | Proposed staged tactics prototype | Isolate directional combat before combining it with reactions and formations. |
