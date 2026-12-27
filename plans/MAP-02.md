# MAP-02 · Cover effectiveness

| Field | Value |
|---|---|
| State | In development |
| Target | v0.0.5 playtest |
| Updated | 2026-12-19 |
| Dependencies | MAP-01 terrain, BAT-02 forecasts, AI-01 positioning, SIM-01 fatigue |

## Player goal and current behaviour

Protect a wounded mercenary behind a fence or in wreckage. Give the opposing archer a choice between shooting now and spending AP and stamina to find a better angle.

The [live rules](../docs/COMBAT_RULES.md#partial-cover) let arrows cross fences with directional protection. Wrecks and shrubs slow movement. Solid objects can already block a shot, and a scout spotting the enemy cannot clear an obstructed shot for an archer.

## First pass

Apply to Shoot and Long Shot on the five layered skirmish maps, including Random. Leave Classic, duels, melee, Spearwall, movement, visibility and friendly fire unchanged. Cover is passive and costs no AP or stamina.

| Target situation | Hit chance reduction | Shoot | Long Shot |
|---|---:|---:|---:|
| Clear shot, shrub or fence gap | 0 points | 40% | 90% |
| Fence on the final edge into the target hex | 10 points | 30% | 80% |
| Target standing in broken cart debris | 20 points | 20% | 70% |
| Obstructed attack line | Attack unavailable | Blocked | Blocked |

Examples assume a fresh, steady shooter in range. Use the existing deterministic shot ray. A fence only protects a target immediately behind the crossed edge. Flanking past that edge removes protection. Wreckage protects its occupant from any direction. Intervening wreckage grants no bonus. Shrubs stay movement-only. Preserve existing Woods rules without adding another modifier.

1. Check visibility, range, attack line, AP, stamina and cooldown. Reject illegal commands without spending resources or advancing combat randomness. Do not identify hidden blockers.
2. Take the strongest applicable cover. Halve its penalty once if the shooter stands higher than the target. A fence and wreck together therefore cost 20 points on level ground or 10 from above. Solid obstructions still use the current height test.
3. Subtract cover from the existing forecast after morale and fatigue. Clamp to 0–100%. Use the same roll for previewed odds and resolution. A legal shot can miss and still spends its normal resources. Keep damage, shield block and armour mitigation unchanged.
4. Show the incoming protected edge or a debris icon for the selected shot. Display source, reduction and final odds. Report a cover interception only when the roll would have hit without cover. Use the existing miss animation with an impact on the obstacle where visible.
5. Use the same forecast in AI decisions. Compare shooting now with taking an affordable step to a clearer angle. Prefer protected positions against visible archers when otherwise equivalent. Never use hidden contacts.

## Decisions awaiting review

- Test the 10 and 20 point reductions against the low base accuracy of Shoot. If ordinary shots become too weak, adjust cover before changing bow stats.
- Review all-direction debris protection and the high-ground discount. Keep destructible cover, crouching and new terrain types outside this first pass.

## Acceptance checks

- [x] Reproduce the table in all six directions. Check reversed shots, fence gaps, distant fences, ray ties and flanking.
- [x] Check level, uphill and downhill shots, overlapping sources, Woods, morale, exhaustion, shields and armour. Match previews to resolution at exact roll boundaries.
- [x] Verify blocked shots consume nothing. Legal misses spend AP, stamina and applicable cooldown exactly once.
- [x] Test a scout revealing an obstructed enemy, hidden blockers, AI repositioning and unchanged melee, duel and Classic behaviour.
- [x] Inspect both window sizes. Replay identical seeds at 1×, 2× and 4×. Compare side-swapped squads for hit rates, cover use, stalled turns and battle duration.

Evidence from [cover tests](../tests/test_cover.py), [battlefield tests](../tests/test_battlefield.py), headless previews and [simulation results](../log.md). AI archers consider one safe step while retaining the same shot. Wounded fighters can move into adjacent cover against visible archers.

- [ ] Live playtest. Review crowded markers and whether fences and wrecks appear often enough near likely firing lanes. The initial AI sample exposed only 8 of 174 arrows to cover.

## Reproducible spectator demo

**Current broken-cart check, 2026-12-27.** Use TestAutoBattle.cmd with four default Archers per side on Crow's End Village. After deployment press B, enter 19, press Enter and then V before giving orders. Desktop tactics mode has Hilda fire Long Shot at Kest in round three. The wreck reduces 90% to 70% and intercepts a roll of 86. Look for COVER and the interception message at contact. The separate standard-mode simulation intercepts Hilda's Bow shot at Kest in round six (37 against 17%).

**Current replay, 2026-12-27.** The historical interception below no longer reproduces. With four default Archers per side, seed 3 and spectator control in the test harness, Varro fires twice at Hilda in round four. The rolls are 81 and 18 against 40%. Commands and logs agree at 1x, 2x and 4x. The controlled wreck test in tests/test_cover.py separately verifies interception. Normal play remains manual.

**Crowded preview.** The separate mixed 6v8 tactics replay reaches round six after 119 commands. Edda can target Varro at 45% while adjacent Kest is blocked. The scaled test checks both hover previews, right-click cancellation, terrain and one committed shot on copies of the same state.

**Historical v0.0.5 replay.** Deploy four default Archers on each side on Crow's End Village with seed 3. Enable spectator mode (V) before issuing any orders. In round 4, a broken cart intercepts Varro's Long Shot at Aldric. Verified at 1×, 2× and 4× in v0.0.5.

## Revision history

| Date | Change | Reason |
|---|---|---|
| 2026-12-19 | Initial proposal | Add partial protection to existing objects while preserving hard blockers. No gameplay change. |
| 2026-12-19 | Development started at the player's request | Use one hit roll and the existing shot ray. Preserve visibility, damage and resource rules. |
| 2026-12-19 | First playable v0.0.5 build | Retained proposed values. Live balance and cover placement remain open. |
