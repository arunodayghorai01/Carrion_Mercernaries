# Changes

## v0.0.1 — Iron and Blood · 2026-12-18

First versioned source build. Start with the [Windows setup guide](README.md). The playable scope is a one-on-one battle on a fixed field. The v0.1 squad milestone remains open.

### Current release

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
