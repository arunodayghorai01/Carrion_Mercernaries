# Changes

## v0.0.7 - Mercenary Commands and Delegated AI (2026-12-19)

This Windows source release adds [individual orders](README.md#mercenary-orders) to skirmishes. Follow the [installation guide](README.md#install-and-play) and launch Play.cmd. Existing players can reinstall in their Python 3.12 environment. No new dependencies are required.

### Command your squad

- Select an ally on the map or in the turn queue. **Hold** anchors their current hex. **Protect** pauses for a teammate selection and tries to keep archers' firing lanes clear. **Advance** closes on visible enemies while looking for an affordable attack.
- **Clear** keeps the fighter under autonomous AI. **D** switches individual control. **V** delegates the whole company or takes everyone back. Taking control clears orders and leaves already committed actions intact.
- Inspect a fighter for their current order and fallback reason. Routing overrides orders. Losing a protected teammate returns the protector to autonomous AI. Order history lasts one battle.

### Verification and limits

The [AI-01 checks](plans/AI-01.md) cover 3v3 protection, 6v8 handoffs, hidden enemies and matching playback at 1x, 2x and 4x. Ten simulated battles across five maps accepted all 1,711 commands. All 144 automated tests passed.

Protect changes positioning and grants no automatic interception. Live input, audio, hardware performance and tactical balance still need playtesting. This is a source release with a Windows launcher.

## v0.0.6 - Tactical Awareness (2026-12-19)

This Windows source release adds skirmish movement previews. Follow the [installation guide](README.md#install-and-play). Existing players can reinstall in their current Python 3.12 environment. No new dependencies or combat balance changes.

### Try the preview

1. Start a skirmish and press **1** or select **Move**. Hover a reachable hex to see remaining AP, stamina, fatigue, affordable actions and whether an attack is in reach.
2. Match numbered arrows to the sidebar. Gold shows partial cover against that archer. Red shows an exposed angle. The arrows include possible Long Shots regardless of the enemy's current AP or cooldown.
3. Watch for red Spearwall hexes. The forecast stops at the first known reaction and assumes the mover survives and holds ground. Pushback and newly spotted enemies can change where the move ends.
4. Click to commit or right-click to cancel. Previewing spends no resources or combat rolls.

### Verification and limits

All 133 tests passed. The [100-match comparison](plans/BAT-02.md) matched v0.0.5 commands and outcomes across five maps. AI fighters reached better partial cover in 43 of 681 qualifying activations. Movement priorities remain under review for v0.0.7.

The 6v8 layout was inspected in rendered frames at 1280x720 and 800x450. Live controls, audio and hardware performance still need playtesting. This release contains source code and Play.cmd. A standalone executable is planned.

## v0.0.5 — Cover & Protection · 2026-12-19

This source release includes the stamina and cover updates developed since the v0.0.1.1 tag. Follow the [Windows installation guide](README.md#install-and-play). Existing players can reinstall with the editable install command in the same virtual environment.

### Combat and controls

- Resolve, gear and a seeded roll set turn order at deployment. The order persists across rounds. An enemy can open a duel.
- Movement, weapons and reactions consume stamina. Fatigue affects aim at 73% remaining and reduces damage and AP at later stages. Press T to rest or Space to recover 2 stamina per unused AP. See [stamina and Resolve](docs/COMBAT_RULES.md#stamina-and-resolve).
- On layered skirmish maps, a fence on the last edge reduces bow accuracy by 10 percentage points. Occupying broken cart debris reduces it by 20. Use only the stronger penalty and halve it when shooting downhill. Duels and Classic retain their original terrain rules.
- Target previews show cover and final odds. A visible arrow impact indicates that cover prevented a hit. AI archers consider a clearer firing angle and wounded units seek protection from visible archers.

### Verification and limits

- The suite includes deterministic combat, playback, menu navigation and cover tests. Try the [round 4 spectator example](plans/MAP-02.md#reproducible-spectator-demo).
- Use the same game version, seed and starting kits for replay. Older command sequences can diverge because initiative and action costs changed.
- Live input, hardware audio, crowded markers and balance remain under review. Only 8 of 174 shots faced partial cover in the first ten side-swapped AI matches. No campaign persistence or standalone executable is included.


## v0.0.1 — Iron and Blood · 2026-12-18

First versioned source build. Start with the [Windows setup guide](README.md). The playable scope is a one-on-one battle on a fixed field. The v0.1 squad milestone remains open.

### Original features

- Customise classes, weapons, armour and shields on both sides. Fight the Tithebreaker or the editable Fen Warden.
- Use Spearwall, Long Thrust, Cleave, Long Shot, Feint, Shield Bash and Crush. Track bleeding, off-hand loss and defensive effects in the HUD and combat log.
- Inspect the [prototype checklist](docs/FUTURE_FEATURES.md), [combat reference](docs/COMBAT_RULES.md) and [full change history](log.md).

### Known limits

- No standalone executable, save system, procedural campaign or multi-unit battles yet.
- The game renders at 1280 × 720 and scales to the window. Status effects and injuries reset on rematch.
- The historical user-supplied image is unused by the game. Review distribution rights before public release.

### Development history

- Added the playable two-unit duel, fixed 20 by 16 field, guard, pursuit AI, camera and Windows launcher.
- Established the Python scaffold, 13 project agent profiles, design references and setup checks.
- Added five selectable units, supplied peasant sprite, weighted terrain, ranged attacks, AI and matchup tests.
- Added elevation costs, terrain hit rolls, downhill damage and attack previews.

- Iron and Blood adds selectable gear, resistance and wear, shield blocks, weapon skills, impact effects, AI damage estimates and the combat log.
- Reserved the supplied single pose for the Tithebreaker boss. Corrected facing, movement depth and sprite foot anchors.
- Replaced separate battle controls with an icon bar, AP meter, equipment-specific attacks, hover previews and cooldowns.
- Added weapon-specific attack and skill animation tracks, contact-timed impact effects and articulated Tithebreaker attacks.
- Replaced the supplied boss image with an original crowned Tithebreaker, including a shared shield crest and low-health colours. Added seven transparent sprite sheets and a reproducible exporter.
- Added the customizable Fen Warden, an enemy-only boss with Fen Fury, editable colours and heraldry, weapon-dependent animation and F5 armoury reload.
