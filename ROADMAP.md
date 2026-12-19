# Blood and Mud

**19 December 2026 | v0.0.3-dev | The Living Battlefield is in playtesting.** The next milestone is the v0.1 battle release. The main menu opens custom skirmishes (K), the duel armoury (D), the Field Manual and session settings. See [controls](README.md), [combat rules](docs/COMBAT_RULES.md) and the [feature tracker](docs/FUTURE_FEATURES.md#development-queue).

## First playable battle

| Area | Working in the current build | Remaining before sign-off |
|---|---|---|
| Duel | Fixed 20 x 16 field, weapon skills, bosses, armour, shields, wounds and deterministic replay | Keep existing regression tests passing as shared rules change. |
| Field (MAP-01) | Connected seeded maps, distinct starts, three projected elevations, zoom, pan and hex selection | Check edge selection with a physical mouse at different window sizes. Independent heights and line of sight belong to MAP-02. |
| Company (BAT-01, BAT-02) | Editable 1-8 soldiers on either side, including 6v8. Individual AP, gear, morale, targeting, previews, cancellation and a scrollable turn queue. | Verify every mouse and keyboard action against both reachable and blocked targets. Stamina remains open under SIM-01. |
| Autonomy (AI-01) | Target selection, archer spacing, Spearwall avoidance, individual delegation and spectator mode | Verify live control handoffs in 6v8. Review the uneven battle outcomes below. Explicit squad orders remain proposed. |
| Morale (SIM-01) | White flags, morale modifiers, routing, edge losses and an optional victory when all remaining enemies are routed and at least four hexes from every ally | Add stamina, exertion and recovery. Surrender and persistent retreat consequences remain open. |
| Presentation (UX-01) | Illustrated skill tray, movement, attacks, impact feedback, deaths, corpses, log, sound cues, pause, 1x/2x/4x and casualty report | Check audio on hardware, crowded scenes and playback timing. Detailed wound and gear recovery reports are deferred. |
| Release | Scripted navigation, restart and automated playback checks | Run the offline release checks below. |

## Verification on 19 December

- 69 tests passed and Ruff passed. [Skirmish tests](tests/test_skirmish.py) cover 100 map seeds, 100 default 2v2 AI battles, asymmetric teams, command replay, playback speed, routing and pursuit. [Elevation tests](tests/test_elevation.py) cover projection, edge picking and camera changes.
- A separate 6v8 simulation ran seeds 0-99 using automatic decisions on both sides. Six allies won 15 battles and eight opponents won 85. No draws, round caps, rejected commands or stalls occurred. Both rosters repeated swordsman, archer, spearman and axeman in that order. The run continued pursuit automatically.
- This tests one unequal matchup. Compare mirrored squads and swap deployment sides before deciding on balance changes. The run exercised the simulation only. It did not measure display performance or human controls.

## In development - v0.0.3 - The Living Battlefield

Five selectable battlefields, Random and Classic are playable. The duel remains available. Live hardware checks, art polish and vision balance remain open. See the [delivery plan and acceptance checks](docs/FUTURE_FEATURES.md#the-living-battlefield).

1. MAP-02 and MAP-01. Separate ground, height, objects and fence edges. Verify movement and sight on a fixed test field.
2. BAT-02 and AI-01. Give players and AI the same visibility rules. Test hidden contacts, blocked shots, routing and pursuit.
3. MAP-01 and UX-01. Add seeded map variants, selection, preview and terrain art. Validate all five maps with small and large squads.

Confirmed rules for MAP-02: ruined houses are inaccessible, fences cannot be vaulted, and carts, fences and houses are indestructible. Class and equipped armour determine vision. Friendly fire is deferred.

This proposed sequence puts battlefield work ahead of stamina. The v0.1 release checks below remain open.

## Recommended next work for v0.1

1. **SIM-01 stamina.** Agree on exertion and recovery values, then show fatigue costs before actions. Check movement, attacks, heavy armour, rest, AI planning and replay against the same rules.
2. **6v8 playtest.** Start, finish and restart offline with direct control and spectator mode. Switch control between actions. Check that speed, pause and restart never duplicate damage or leave queued effects. Verify both pursuit choices.
3. **Release checks.** Check input and UI at 1280 x 720 and 800 x 450, audio with and without a device, and frame times at 1920 x 1080. Record results and failing seeds in [the project log](log.md).
4. **Confirm scope.** The original checklist also calls for personality and flanking. Decide whether these block v0.1 or stay with MEM-01 and TAC-01. Keep release sign-off open until resolved.

## Campaign sequence

| Target | Planned work |
|---|---|
| v0.2 | Squad tactics, facing, formations, reactions, independent elevation, sight and cover |
| v0.3 | [Lasting injuries](docs/STATUS_EFFECTS.md), treatment, equipment, persistent companies and saves |
| v0.4 | Recruitment, upkeep and camp |
| v0.5 | Travel and a changing regional map |
| v0.6 | Contracts, markets and reputation |
| v0.7 | Memories, loyalty and succession |
| v0.8 | Factions, wars and rival companies |
| v0.9 | Fortress and sieges |
| v1.0 | Campaign polish, accessibility, performance and distribution |

These are planning targets. Squads currently persist through rematches only while the editor stays open.
