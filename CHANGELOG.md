# Changes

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
