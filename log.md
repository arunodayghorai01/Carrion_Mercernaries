# The Carrion Company — project log

This is the running record of project changes. Add dated entries above the previous work. Preserve the history. The in-game L key opens the separate combat log.

## 2026-12-18 — Spearwall counterattack animation

- Replaced the gold line and dot in main.py with a planted spear thrust in src/carrion/animation/attacks.py. The arm draws back, drives the spear into the entry hex and returns to the brace. Misses angle away. Damage, armour changes and pushback appear at contact. Repelled fighters face the spear while sliding back.
- Added a weapon visibility option in src/carrion/rendering/field.py to keep the shield visible without drawing two spears. Combat rules and odds are unchanged.
- Added contact timing and six-direction hit and miss checks in tests/test_animations.py. All 44 tests and Ruff passed. Inspected simulated pushback and stationary frames at 1280×720 and 800×450 in reports/thrust*.png. Live playback speed was not assessed.

## 2026-12-18 — Spearwall stance fix

- Updated src/carrion/combat/duel.py to lock movement for 6 AP until the owner's next turn. Every approach from outside the ring rolls independently for a hit (90%) and one hex of pushback (70%). Armour still mitigates hits. Survivors can retry with remaining AP.
- Updated main.py, src/carrion/ui/action_bar.py and src/carrion/rendering/field.py to remove movement prompts while braced, tilt the spear forward 20 degrees from idle and show both pushed and stationary reactions.
- Updated README.md, docs/COMBAT_RULES.md and docs/STATUS_EFFECTS.md. Added threshold, re-entry and movement checks in tests/test_weapon_rules.py.
- Verified 42 tests and Ruff. Inspected simulated Move → Spearwall → Move clicks at 1280×720 and 800×450 in reports/brace*.png. Verification covers the current two-fighter duel only.

## 2026-12-18 — v0.0.1 source release preparation

- Set the package version in pyproject.toml and identified the game window as v0.0.1. Reorganised README.md around setup, controls, Fen Warden customisation and verification. Removed obsolete default-enemy guidance.
- Added release scope and limitations to CHANGELOG.md. Identified the current build in ROADMAP.md and docs/FUTURE_FEATURES.md. The v0.1 squad milestone is still ahead.
- Publication groups the local changes below into gameplay, original sprite exports and release documentation. Excludes the old local Duel.gif, virtual environment, reports, caches and saves. No balance changes.
- Verified the editable installation reports 0.0.1. All 38 tests, dependency checks and Ruff passed. Removed trailing whitespace in the feature review.

## 2026-12-18 — Built versus remaining feature review

- Expanded [docs/FUTURE_FEATURES.md](docs/FUTURE_FEATURES.md) against the supplied game design. Classified all 30 prototype checklist items, mapped v0.1–v1.0 goals, documented additional duel mechanics and technical gaps, and identified scope differences between the prototype and the development queue.
- Reviewed the local build and reran the test suite. All 38 tests passed. Documentation only. No gameplay changes.

## 2026-12-18 — Project-wide future features documentation

- Created [docs/FUTURE_FEATURES.md](docs/FUTURE_FEATURES.md) with the playable baseline, 18 proposed feature IDs, dependencies, development order, acceptance scenarios, open decisions, exploratory ideas and a reusable development note template.
- Linked the backlog from README.md and ROADMAP.md. Connected docs/STATUS_EFFECTS.md to FX-01 and added planning guidance to AGENTS.md.
- Documentation only. No gameplay, balance, save data or assets changed. Checked local links, unique feature IDs and dependency order.

## 2026-12-18 — Deferred status effects

- Added [docs/STATUS_EFFECTS.md](docs/STATUS_EFFECTS.md) and linked it from ROADMAP.md. Separated six live mechanics from ten proposed effects and recorded candidate weapon triggers, resistance values, interactions, recovery actions, HUD work and testing plans.
- Documentation only. No gameplay or balance changes. Checked local links and the first-pass effect count.

## 2026-12-18 — Weapon skills, injuries and project logging

- **Combat** — src/carrion/combat/duel.py adds Spearwall at 6 AP alongside Long Thrust. Checks every movement step, interrupts on the first adjacent entry, applies spear damage through armour and returns the mover to the prior hex. Untravelled steps cost nothing. Moving cancels the stance. Guard preserves it. Unused walls expire on the owner's next activation.
- **Injuries** — Added off-hand loss and bleeding to fighters, turn processing and combat events. Cleave rolls 25% against intact chainmail, brigandine or plate and 50% otherwise. Losing an arm disables the shield and costs 2 AP per activation. Basic sword and short sword slashes roll 10% against other targets. Bleeding costs 1 HP for three activations and refreshes without stacking. Only HP damage to a survivor can trigger an injury.
- **Archery** — Shoot has fixed 40% accuracy for 4 AP. Renamed Aimed Shot to Long Shot and set fixed 90% accuracy for 6 AP. Retained range, damage bonuses, cooldown, armour and independent block rolls.
- **AI** — src/carrion/ai/duelist.py can brace against approaching melee opponents and guard the stance. Shared forecasts apply bow accuracy to attack choices.
- **Interface and effects** — main.py and src/carrion/ui/action_bar.py add slot 6 and W for spears, stance and injury indicators, highlighted threatened hexes, a thrust and pushback animation, and weapon-specific tooltip percentages.
- **Tests** — Updated bow expectations in tests/test_action_bar.py and tests/test_gear.py. Added tests/test_weapon_rules.py covering AP budgets, entry interruption, expiry, cancellation, metal protection, injury duration, exact probability boundaries and both bow costs. Simplified Cleave's conditional following lint feedback.
- **Documentation** — Established log.md, required updates in AGENTS.md, added README.md controls and expanded docs/COMBAT_RULES.md. CHANGELOG.md remains a historical reference.
- **Verification** — 38 tests passed. Ruff passed. Checked the spear selector and activated Spearwall in a simulated window. Local screenshots are in reports/wall*.png. Off-hand loss is a duel status with gameplay penalties. There is no separate severed-limb animation or persistent campaign injury.
- **Delivery** — Local working tree only. This update has not been published.

## Earlier milestones — reconstructed in development order

The entries below summarise available project history and prior work. Exact edit times and a complete per-file audit trail were unavailable.

1. **Foundation** — Created 13 agent profiles under .codex/agents, development guidance, roadmap, design and architecture documents, Python packaging, Pygame-ce environment, Git ignore rules, source packages, data and asset directories, and setup tests.
2. **Blood and Mud** — Added Play.cmd, main.py, combat/duel.py, ai/duelist.py, rendering/field.py and tests/test_duel.py. Implemented player controls, AP, movement, melee, armour, guard, enemy pursuit, turns, victory, defeat, restart and animation. Expanded the 60-hex prototype to 20 by 16 with 24 rocks, zoom, panning and camera focus. Recorded an early Duel.gif.
3. **Classes and terrain** — Added five unit types, selection screen, the supplied peasant reference, bows, route previews and terrain-aware pathfinding. Added woods, water, ridges and mud. Introduced elevation-based hit rolls, double uphill costs, 1.5x downhill damage, previews and deterministic replay tests.
4. **First skills** — Added Shield Bash, Feint, Long Thrust, Cleave and Aimed Shot, two-round skill recovery, AI skill selection, action hints and regression coverage.
5. **Repository** — Preserved remote README and ignore rules and published the 84-file playable baseline to arunodayghorai01/Carrion_Mercernaries on main as ea6e1304a76f0549ebebc38d3b02ad602de85353. Later milestones were local.
6. **Iron and Blood** — Added combat/gear.py, ui/armoury.py, six armour choices, six weapons, shields, penetration, resistance, wear, block overflow, mace Crush, dynamic equipment previews, damage sparks, inspection HUD, battle log and equipment-aware AI. Added tests/test_gear.py and updated old armour expectations.
7. **Tithebreaker** — Reserved the supplied sprite for a fixed enemy boss, introduced Last Levy, corrected facing, per-step movement, drawing order and ground anchors. Added tests/test_boss.py.
8. **Action bar** — Created ui/action_bar.py with icons, AP segments, weapon-specific actions, shortcuts, tooltips and cooldowns. Moved restart out of the combat slots. Added tests/test_action_bar.py.
9. **Animation** — Added animation/attacks.py with distinct attack and skill motion, weapon trails, independent body layers, timed arrows, impact and HP transitions. Tested both sides and six directions in tests/test_animations.py.
10. **Original sprites** — Replaced the supplied image at runtime with rendering/tithebreaker.py and original character layers. Added the crown shield, low-health colours and defeat alignment fixes. Created tools/export_sprites.py and transparent sheets under assets/sprites/original. Preserved the unused reference and documented provenance in assets/README.md.
11. **Fen Warden** — Added data/fen_warden.json, combat/warden.py, validated F5 reload, configurable colours, antlers, crest, gear, health and Fen Fury. Shared boss animation and armoury support, fixed exported defeat clipping, generated the eighth sheet and added tests/test_warden.py. Verified 28 tests before the weapon update.
