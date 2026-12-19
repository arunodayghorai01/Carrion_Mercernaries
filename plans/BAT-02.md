# BAT-02 · Preview a move before committing

| Field | Value |
|---|---|
| State | Verified |
| Target | v0.0.6 |
| Updated | 2026-12-19 |
| Owners | Interface, combat and QA |
| Dependencies | [MAP-02](MAP-02.md), [SIM-01](SIM-01.md), AI-01 |

## Player goal and current behaviour

Should a wounded spearman reach a wreck, brace behind a fence or rest? Move mode now shows what the destination offers before the player spends AP. In the first ten side-swapped AI battles only 8 of 174 shots faced cover. That sample does not tell us how often a useful protected tile was available.

## Playable changes

1. In skirmish Move mode, hover an affordable destination. Show remaining AP and stamina, projected fatigue stage and whether the equipped attack or stance is affordable. Keep detailed checks tied to the chosen route.
2. Draw incoming arrows from visible enemy archers with a clear, in-range shot at that hex. Show each direction's cover separately using the existing fence, wreck and height rules. A protected approach from the west must not imply protection from the east.
3. Mark the first threatened step into a known Spearwall. Show costs through that step and label onward movement as conditional. Do not predict undiscovered contacts, consume rolls or reveal hidden enemies.
4. Measure available cover, chosen cover, shots against cover, interceptions, Rest use and rounds per battle. For each activation threatened by a visible archer, count whether at least one affordable destination improves protection. Separate cases where that move still permits an attack.

## Design decisions

**First playable case.** Start a fresh Spearman with Gambeson and a wooden shield at 8 AP and 90 STA. Hover an adjacent level grass hex. The preview should read 6 AP and 86 STA remaining, with Spearwall available. Change the destination to level mud. At 5 AP and 82 STA remaining, the same stance should be greyed out with its 6 AP requirement. Cancel and confirm the fighter still has 8 AP and 90 STA.

**Delivery order.** Build the route forecast first, add visible threats and interruption markers second, then run the comparisons. Share the forecast with [delegated orders](AI-01.md) so manual and automatic movement use the same costs and risks.

Start with hover previews in Move mode only. Keep the existing 10 and 20 point reductions. If useful cover is scarce, review map placement. If it is available but rarely chosen, review AI choices and readability. Defer new obstacles and changes to damage until the comparison is complete.

## Acceptance checks

- [x] Put two archers on opposite sides of a fence. Check six directions, higher ground and a blocked ray against the actual forecast after moving.
- [x] Compare predicted and actual AP, STA and fatigue for an uninterrupted route and the first interrupted step. Verify cancellation leaves the battle and random streams unchanged.
- [x] Move an unseen enemy between two unseen tiles. Compare previews, including icons and tooltips, for identical information.
- [x] Run 100 seeded matches across five maps using ten seeds per map and both deployment directions. Record rosters, results, round caps, stalls and rejected commands separately. Compare with v0.0.5 on identical inputs.
- [x] Inspect a crowded 6v8 fight at 1280×720 and 800×450. Check that previews clear after cancellation, actor changes and delegation.

## Evidence on 19 December 2026

The [automated scenarios](../tests/test_awareness.py) and a rendered 6v8 fixture at 1280x720 and 800x450 cover the checks above. Live input and hardware review remain open. Arrow lines include potential Long Shots regardless of enemy cooldown or AP. After a threatened step the budget assumes survival and the displayed position assumes no pushback.

Run [the comparison script](../tools/simulation/check_awareness.py) with --baseline reports/base.json using the v0.0.5 src directory on PYTHONPATH. Restore the working tree import path and run the same script with --compare reports/base.json reports/dev.json. The reports directory must exist. Seeds 0 to 9, both 6v8 and 8v6 per map, repeat Swordsman, Archer, Spearman, Axeman with default equipment. The two runs matched commands, final fighters, AP, logs and RNG state after sorting unordered morale milestones. There were 50 wins per side and no caps, stalls or rejected commands.

| Map | Threatened | Better cover | Attack retained | Reached | Covered / shots | Interceptions | Rest | Rounds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Merchant's Road | 436 | 247 | 73 | 19 | 11 / 323 | 2 | 24 | 203 |
| Greenfields | 407 | 0 | 0 | 0 | 0 / 346 | 0 | 3 | 169 |
| Blackwood Forest | 319 | 0 | 0 | 0 | 0 / 294 | 0 | 16 | 199 |
| Crow's End Village | 314 | 149 | 41 | 10 | 21 / 296 | 4 | 16 | 196 |
| Golden Harvest | 466 | 285 | 101 | 14 | 41 / 392 | 1 | 4 | 184 |
| Total | 1942 | 681 | 215 | 43 | 73 / 1651 | 7 | 63 | 951 |

Count each non-routed activation once if a visible bow has a potential line at its start. Better cover increases a penalty on a remaining line without worsening another or opening a new one. Exclude known reaction stops and moves that only break sight. Attack retained means at least one qualifying tile allows a strike or skill against a known target. Reached counts the actor landing on a qualifying tile during the activation, regardless of intent. Review this choice in AI-01 before tuning cover values. These results describe this roster and seed sample only.

## Revision history

| Date | Change | Reason |
|---|---|---|
| 2026-12-19 | Proposed destination previews and a repeatable balance comparison | [v0.0.5 playtest results](../log.md) |
| 2026-12-19 | Added grass and mud comparison and delivery order | Define the forecast shared with AI-01. |
| 2026-12-19 | Implemented the hover preview and compared 100 battles | Review live readability and AI use of protection. |
| 2026-12-19 | v0.0.6 source release | Automated and rendered checks passed. Live playtesting remains open. |
