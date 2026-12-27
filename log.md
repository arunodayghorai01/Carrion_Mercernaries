# The Carrion Company — project log

## 2026-12-20 - MAP-01 and MAP-02 battlefield scenery prototype

- Added assets/environment/models/ with bake.py, seven baked PNGs, anchors.json and README.md. Updated src/carrion/rendering/terrain.py to use original procedural trees, burnt ruins, carts, rocky peaks, hillside relief and textured road connections on named boards. Added optional art dependencies in pyproject.toml. Updated assets/README.md, README.md and docs/FUTURE_FEATURES.md.
- Added tests/test_environment_models.py. Checked padding, anchors, repeat rendering and unchanged board data on all five named presets. Inspected Merchant's Road seed 3 at native scale and 800x450. Ruff and 185 tests passed. No simulation changes. Fixed-camera sprites, with zoom and occlusion review still pending. Local concept collections excluded from publication.

## 2026-12-20 - UX-01 A4 lifecycle, reports and saved controls

- Updated main.py, src/carrion/combat/{duel,results,skirmish,tactics}.py and src/carrion/ui/{action_bar,controls,skirmish,title}.py. Added hit records and grouped casualty reports, capped overkill, prevented post-cap bleed, exposed the full post-battle journal and isolated rematches. Added clickable Menu and Esc controls, seven editable battle shortcuts and explicit local preference saves.
- Added tests/test_lifecycle.py and accounting checks in tools/simulation/check_awareness.py. Updated README.md, ROADMAP.md, plans/{README,UX-01}.md and docs/{ARCHITECTURE,BATTLE_BASELINE,FUTURE_FEATURES}.md. 183 tests, Ruff and pip check passed. All 300 standard battles reconciled. Checked offscreen native and reduced layouts and clicked through pause and resume. Hardware and live audio checks pending. Settings only, no battle saves.

## 2026-12-20 - UX-01 A3 fatigue and casualty review

- Preserved the tactical prototype and A1/A2 baseline in ce3ff59. Updated src/carrion/combat/{duel,skirmish}.py and src/carrion/ai/{orders,positioning}.py. Cleave costs 21 STA, AI considers melee reserves and scouting fatigue, and ordinary approaches use firing lanes to break ties. Added a Long Thrust escape from the Merchant's Road seed 13 guard deadlock.
- Extended tools/simulation/check_awareness.py with seed ranges and per-kit pacing. Added tests/test_pacing.py. Replayed both earlier 150-battle baselines, isolated AI choices and tested recovery and Cleave separately. Scratch runners and simulation JSON remain under ignored reports/. Added docs/A3_MATCHES.csv and updated docs/{BATTLE_BASELINE,AI_DESIGN,COMBAT_RULES,FUTURE_FEATURES}.md, README.md, ROADMAP.md and plans/{README,UX-01,SIM-01}.md.
- Editable install, dependency check, Ruff and 178 tests passed. In 300 paired battles deaths fell from 1692 to 1653 and severe fatigue ends fell from 419 to 395. No final caps, stalls or rejected commands. Original seeds remain 4.0% above pre-A1/A2 deaths. Monitor larger squad wins and sword/spear fatigue. Live input, audio, hardware and release checks remain open. Development build only.

## 2026-12-20 - UX-01 A1 and A2 defensive AI trial

- Added src/carrion/ai/positioning.py and updated src/carrion/ai/orders.py, src/carrion/combat/awareness.py and src/carrion/combat/skirmish.py. Share bow sight checks, preserve attacks when seeking shelter, screen archers, avoid known reactions, protect firing lanes and track movement origins. Combat values unchanged.
- Updated tools/simulation/check_awareness.py and added tests/test_positioning.py. Ruff, pip check and 171 tests passed. Across 150 standard matches partial cover rose from 70/1033 to 160/1051 and full bow escapes from 381/2837 to 920/3194. Ten delegated Tactics smoke matches finished. One forced return from a hidden Spearwall remained.
- Updated README.md, ROADMAP.md, docs/AI_DESIGN.md, docs/BATTLE_BASELINE.md, docs/FUTURE_FEATURES.md, plans/README.md and plans/UX-01.md. Balance pending review of 860 versus 808 deaths and reduced Rest. No live graphical, audio or hardware checks in this simulation pass.

## 2026-12-20 - Phase A and B planning

- Expanded plans/UX-01.md and plans/TAC-01.md with ordered work, provisional formation values, paired simulations and default-mode criteria. Updated plans/README.md, ROADMAP.md and docs/FUTURE_FEATURES.md. These are plans only. No game rules changed.
- Checked document links and whitespace. Gameplay and hardware tests were skipped for this documentation update. Formation values, live testing and default selection remain open.

## 2026-12-20 - Consolidated environmental concept assets

- Collected the environmental catalogue in assets/environment/README.md alongside assets/environment/concepts/. Recovered the completed bridge image and added the missing cart, supply and settlement images. docs/ENVIRONMENT_ASSETS.md now points to the catalogue.
- The folder contains 34 individual proposed PNG illustrations grouped by terrain, vegetation, rocks, landforms, structures, props and settlements. Checked catalogue links and PNG integrity. Seamless tiling, placement metadata, runtime integration and visual approval remain open. Gameplay checks were skipped because no game code changed.

## 2026-12-19 - TAC-01 flank and rear damage, morale and disruption

- Updated src/carrion/combat/gear.py, duel.py and tactics.py. In optional Tactics battles, side and rear attacks multiply power by 1.15 and 1.50. Combined elevation rounds once. Wounds add defender/attacker morale changes of -5/+2 and -15/+5. Rear wounds suppress links until the defender activates. Impact angle survives pushback.
- Updated src/carrion/combat/skirmish.py and src/carrion/ai/orders.py to score visible attacks and flank routes using damage, stamina, block, kill potential, morale and formation disruption. Updated src/carrion/ui/skirmish.py for preview values and disruption status. Excluded the new inactive flag from legacy digests in tools/simulation/check_awareness.py.
- Added regression coverage in tests/test_tactics.py. Updated README.md, docs/AI_DESIGN.md, docs/ARCHITECTURE.md, docs/COMBAT_RULES.md, docs/FUTURE_FEATURES.md and plans/TAC-01.md. Editable installation, dependency check, Ruff and 162 tests passed. All 150 standard battles matched the baseline apart from timings. Ten tactical 6v8 battles completed with 1,438 accepted commands, 61 side and 44 rear attacks. Inspected previews at 1280x720 and 800x450. Broader tactical balance and live playtesting remain open. No publication.

## 2026-12-19 - Character and armour concept planning

- Added assets/characters/concepts/ with 12 named character illustrations, assets/characters/armour-concepts/ with six family comparisons and assets/characters/fittings/ with 12 individual six-panel fitting sheets. Added assets/characters/CONCEPTS.md for provenance and usage.
- Added docs/CHARACTER_CONCEPTS.md, docs/ARMOUR_CONCEPTS.md and docs/CAMPAIGN_UI_CONCEPT.md. Updated docs/FUTURE_FEATURES.md with proposed review and acceptance checks. Recorded the user’s campaign travel storyboard and battlefield reference in the planning notes.
- Checked file counts, PNG readability on sample sheets and local document links. All designs and individual attributes, abilities and effects remain proposals. Illustrations can vary between panels. No rigged models, runtime sprites or simulation changes were made. Gameplay tests and live visual checks were skipped for concept-only work.

## 2026-12-19 - UX-01 measurements and optional TAC-01 prototype

- Extended tools/simulation/check_awareness.py and added tools/simulation/profile_frames.py. Recorded the baseline in docs/BATTLE_BASELINE.md. Both 150-match standard runs matched except timings. Larger squads won 84 of 100. Better partial cover was reached 70 of 1,033 times. Median AI decision time was 3.02 ms. No changes to standard balance.
- Cached fog in src/carrion/ui/skirmish.py. The Windows 1920x1080 preview p95 fell from 12.27 to 7.10 ms. Added F2 selection in src/carrion/ui/battlefields.py, pivot controls and facing, formation and reaction feedback in skirmish UI. Inspected 6v8 frames at 1280x720 and 800x450.
- Added src/carrion/combat/tactics.py and updated combat/duel.py, combat/skirmish.py, combat/awareness.py and ai/orders.py under src/carrion. Optional rules include six directions, directional blocks, side and rear accuracy, opportunity strikes, overlapping Spearwalls, dynamic links and AI movement choices. No formation stat bonus. Ten additional tactical matches accepted 1,587 commands.
- Updated main.py, pyproject.toml and src/carrion/ui/title.py for v0.1.0-dev. Updated README.md, ROADMAP.md, docs/ARCHITECTURE.md, docs/COMBAT_RULES.md, docs/FUTURE_FEATURES.md, plans/README.md, plans/UX-01.md and plans/TAC-01.md. Added tests/test_tactics.py. All 154 tests, Ruff and dependency checks passed. Mixed 6v8 replay matched at three speeds. Live input, audio, longer performance runs and tactical tuning remain open. No publication.

## 2026-12-19 - v0.0.7 Mercenary Commands and Delegated AI source release

- Feature commit 64639bd includes individual orders, controls, documentation and tests described below. Finalised 0.0.7 in pyproject.toml and v0.0.7 in main.py and src/carrion/ui/title.py.
- Updated CHANGELOG.md, README.md, ROADMAP.md, docs/FUTURE_FEATURES.md, plans/README.md and plans/AI-01.md with release notes, verified checks and outstanding playtests. Prepared main and the annotated v0.0.7 tag. Local tooling and Duel.gif remain outside the release.
- Reinstalled the release and verified package metadata. All 144 tests, Ruff, dependency checks and 157 local documentation references passed. Refreshed the local code graph. Prior 6v8 renders and simulations apply to this release. Live hardware, input, audio and tactical balance remain under review.

## 2026-12-19 - AI-01 Mercenary Commands and Delegated AI v0.0.7-dev

- Added src/carrion/ai/orders.py for per-fighter jobs, visible threat evaluation, fallback explanations and command-boundary history. Updated src/carrion/ui/skirmish.py with Hold, Protect, Advance, Clear, selection pause, marked posts and targets, queue indicators, manual handoffs and a separate UI journal. Existing autonomous combat remains the default.
- Updated main.py, src/carrion/ui/title.py and pyproject.toml for 0.0.7.dev0. Updated README.md, ROADMAP.md, docs/AI_DESIGN.md, docs/FUTURE_FEATURES.md, plans/README.md and plans/AI-01.md for controls, lifecycle, verification and remaining playtests.
- Added tests/test_orders.py. Editable installation, dependency checks, Ruff and 144 tests passed. Matched 3v3 playback at 1x, 2x and 4x and tested 6v8 takeover. Ten 6v8 simulations accepted all 1,711 commands. Inspected 1280x720 and 800x450 renders and adjusted order prompts and markers. History is session-only. Live hardware, audio and balance review remain open. No release published.

## 2026-12-19 - v0.0.6 Tactical Awareness source release

- Feature commit 74b4313 contains the skirmish previews, tests, comparison tool and four development plans described below. Finalised the package and display version in pyproject.toml, main.py and src/carrion/ui/title.py.
- Updated README.md, CHANGELOG.md, ROADMAP.md, docs/FUTURE_FEATURES.md, plans/README.md and plans/BAT-02.md with controls, evidence, release status and the next AI review. Prepared main and the annotated v0.0.6 tag. Local tooling, generated reports and Duel.gif remain outside the release.
- Reinstalled 0.0.6 and verified package metadata. All 133 tests passed, along with Ruff, dependency checks and 150 local documentation references. Refreshed the local code graph. The prior 100-battle comparison and rendered 6v8 checks apply to this build. Live controls, audio and hardware performance remain open.

## 2026-12-19 - BAT-02 Tactical Awareness v0.0.6-dev

- Added src/carrion/combat/awareness.py and shared skill and stance checks in src/carrion/combat/duel.py. Updated src/carrion/ui/skirmish.py for movement budgets, numbered potential bow lines, individual cover penalties and known Spearwall stops. Kept combat tuning and AI unchanged.
- Updated main.py, src/carrion/ui/title.py, pyproject.toml, README.md, ROADMAP.md, docs/ARCHITECTURE.md, docs/FUTURE_FEATURES.md, plans/README.md and plans/BAT-02.md for the development build, controls, interfaces and comparison results.
- Added tests/test_awareness.py and tools/simulation/check_awareness.py. Sorted unordered milestones for reproducible replay comparisons. All 100 matched v0.0.5 with no stalls, rejected commands or round caps. Of 681 activations with better partial cover, 215 allowed an attack from cover and 43 reached a qualifying tile.
- Editable installation, dependency check, 133 tests and Ruff passed. Inspected 6v8 frames at 1280x720 and 800x450 and moved archer numbers above crossing arrows. Live hardware, audio and release review remain open. Hidden contacts, pushback and enemy decisions remain uncertain. No release published.

## 2026-12-19 - Four builds through v0.2.0

- Expanded plans/BAT-02.md and plans/AI-01.md with playable examples and sequencing. Added plans/UX-01.md and plans/TAC-01.md for the battle release and tactical combat. Updated plans/README.md, ROADMAP.md and docs/FUTURE_FEATURES.md.
- Checked local links and whitespace. No game code or version changes. Gameplay tests and hardware checks were skipped for planning. Tuning, release format and performance criteria remain proposals.

## 2026-12-19 - Proposed development after v0.0.5

- Added plans/BAT-02.md and plans/AI-01.md. Linked them from plans/README.md, ROADMAP.md and docs/FUTURE_FEATURES.md. Proposed destination previews and cover measurements before delegated orders. Both targets await review. No gameplay, version or balance changes.
- Checked local document links and whitespace. Gameplay tests and live checks were skipped for this planning-only update.

## 2026-12-19 - v0.0.5 source release

- Finalised 0.0.5 in pyproject.toml and v0.0.5 in main.py and src/carrion/ui/title.py. Updated README.md, CHANGELOG.md, ROADMAP.md, docs/FUTURE_FEATURES.md, plans/README.md and plans/MAP-02.md with the release scope, installation, demo and remaining playtests.
- Reconnected the local checkout to origin/main. Release changes include the planner profile, plans, SIM-01, MAP-02, documentation and tests described below. Local Graphify tooling, generated reports, virtual environments and Duel.gif remain outside the source release.
- Release checks cover package metadata, tracked documentation links, headless duel and skirmish navigation, 127 tests, Ruff and dependency consistency. Physical input, audio and balance sign-off remain open.

## 2026-12-19 - MAP-02 playable partial cover

- src/carrion/combat/battlefield.py, gear.py and duel.py apply final-edge fence and occupied wreck protection to bow forecasts, with the strongest penalty halved downhill. One roll distinguishes hits, intercepted arrows and ordinary misses. No change to melee, shields, damage, Classic or duel rules.
- src/carrion/combat/skirmish.py and src/carrion/ui/skirmish.py add AI cover choices, projected shots with known occupants, half and full shield markers, crossed arrows, fence highlights, odds, impact animation and visible interception reports. Updated main.py, src/carrion/ui/title.py and pyproject.toml for v0.0.5-dev. Reinstalled 0.0.5.dev0 locally.
- Updated plans/README.md, plans/MAP-02.md, docs/ARCHITECTURE.md, docs/COMBAT_RULES.md, docs/FUTURE_FEATURES.md, README.md and ROADMAP.md. Added tests/test_cover.py. All 127 tests, Ruff and dependency checks passed. Refreshed the local Graphify code graph. Inspected headless previews at 1280×720 and 800×450 in reports/cover*.png.
- Ten 6v8 and 8v6 AI matches used seeds 0–4 in preset order and repeating swordsman, archer, spearman and axeman kits. All finished in 6–14 rounds with no rejected commands. Larger side won 9. Of 174 shots, 106 hit, 5 faced fences and 3 faced wrecks. No interception in that sample. Four default archers per side on Crow's End Village seed 3 produced a wreck interception in round 4 at all three spectator speeds. Live input, crowded markers and cover frequency need playtesting. No publication.

## 2026-12-19 - MAP-02 cover proposal

- Added plans/MAP-02.md and linked it from plans/README.md, docs/FUTURE_FEATURES.md and ROADMAP.md. Proposed fence and wreck protection, high-ground interaction, AI choices and acceptance checks. Compared the design with current sight, attack and terrain rules. No combat changes. Cover values and milestone remain under review.

## 2026-12-19 - SIM-01 playable development build

- src/carrion/combat/duel.py and skirmish.py share stamina pools, load, terrain and action costs, interrupted movement, Spearwall reactions, Rest, recovery and fatigue at 73%, 48%, 23% and 8%. Opening Resolve order uses a seeded roll and stays fixed. src/carrion/ai/duelist.py and the skirmish AI consider reserves and resting.
- main.py, src/carrion/ui/action_bar.py, skirmish.py, title.py and src/carrion/rendering/field.py show initiative, stamina, fatigue, costs, a crescent Rest control and faster tired breathing. Updated pyproject.toml and reinstalled 0.0.4.dev0 locally.
- Updated README.md, ROADMAP.md, docs/ARCHITECTURE.md, docs/COMBAT_RULES.md, docs/FUTURE_FEATURES.md, plans/README.md and plans/SIM-01.md. Playtest assumptions include opening-only initiative, no morale resistance change, a 2 AP minimum, 23 STA required to brace and Rest with any remaining AP.
- Added tests/test_endurance.py. Updated tests/test_skirmish.py and tests/test_battlefield.py for scripted actor order, cancellation, initiative and playback state. All 109 tests, Ruff and pip check passed. Refreshed the local Graphify code graph. Inspected headless captures in reports/sta*.png at 1280×720 and 800×450 plus the default duel window.
- AI sample across five presets in menu order, cycling swordsman, archer, spearman and axeman per team. Seeds 0–19 with equal six-unit rosters yielded 7 first-side and 13 second-side wins. Seeds 0–4 with six versus eight and reversed sides yielded 9 larger-team wins. No rejected commands or capped battles in these 30 runs. Live controls, fatigue pacing, balance and exhausted pursuit remain under review. No publication.

## 2026-12-19 - SIM-01 fatigue tuning

- Revised plans/SIM-01.md for review. Fatigue now starts at 73% in the draft. Each threshold, the skill cutoff and nonzero accuracy and damage penalties dropped by two percentage points. AP amounts, costs, recovery and Resolve are unchanged.
- Reviewed the draft boundaries and skill cutoff. No gameplay changes or playtest. Balance remains provisional.

## 2026-12-19 - Development plans and Quartermaster

- Added plans/README.md, plans/TEMPLATE.md and plans/SIM-01.md. Captured stamina and opening Resolve for review, with proposed values, open decisions and acceptance checks. Linked the plan from ROADMAP.md and docs/FUTURE_FEATURES.md.
- Added .codex/agents/planner.toml and registered Quartermaster in docs/TEAM.md. Updated tests/test_setup.py to require the planner and 14 profiles after the previous count check failed.
- Verified profile parsing, local file links, Ruff and all 93 tests. Refreshed the local Graphify code graph. The agent has not been invoked in a new session. No automatic background updates or gameplay changes.

## 2026-12-19 - Roadmap and stamina priorities

- Updated ROADMAP.md to separate playable v0.0.3-dev features from live verification, release preparation and unresolved v0.1 scope. Flagged untracked game files and the package version mismatch.
- Updated docs/FUTURE_FEATURES.md with current test evidence, SIM-01 design decisions still needed and proposed v0.0.4 acceptance checks. Stamina, its balance values and the milestone name remain proposals.
- Documentation only. All 93 tests and Ruff passed. Live hardware checks and clean-checkout verification remain open.

## 2026-12-19 - Development status and graph review

- Ran the local Graphify code update for graphify-out/ and reviewed the battlefield, skirmish, title and terrain outlines. Graphify found no incremental code differences and skipped 44 unsupported files.
- Reviewed ROADMAP.md, docs/ARCHITECTURE.md and docs/FUTURE_FEATURES.md. All 93 tests and Ruff passed. No gameplay changes. Live input, audio, balance and hardware performance checks remain open. The local Git branch currently reports no commits.

This is the running record of project changes. Add dated entries above the previous work. Preserve the history. The in-game L key opens the separate combat log.

## 2026-12-19 - UX-01 battle pause screen

- main.py, src/carrion/ui/title.py and src/carrion/ui/skirmish.py suspend duel and skirmish playback on Esc. The existing raven screen offers Continue Game, session Settings and confirmed desktop exit. Duel animation time excludes pause duration. Right-click cancels targeting. Seed entry and pursuit keep their modal shortcuts.
- README.md and docs/FUTURE_FEATURES.md record controls and scope. tests/test_title.py covers both battle loops, mouse and keyboard, retained commands, targeting and exit confirmation.
- 93 tests passed and Ruff passed. Inspected 1280 x 720 and 800 x 450 headless images. No live hardware check or save-on-exit. Settings persist for the current session only.

## 2026-12-19 - The Living Battlefield playable build

- src/carrion/combat/{battlefield,duel,skirmish}.py adds preset generation, layered terrain, movement and attack rules, shared sight, contact, pursuit visibility, AI scouting and replay inputs. Classic and duel retain their existing maps.
- src/carrion/rendering/terrain.py and src/carrion/ui/{battlefields,skirmish,squads,action_bar,title}.py plus main.py add original procedural placeholder scenery, previews, selection, fog, sight readouts, filtered combat information and development labels. No external artwork added.
- README.md, ROADMAP.md and docs/{ARCHITECTURE,COMBAT_RULES,FUTURE_FEATURES}.md record controls, rules, interface and results.
- tests/{test_battlefield,test_title}.py and tools/simulation/check_maps.py cover map validation, combat, replay, menu flow and AI regression. 91 tests passed and Ruff passed. 500 simulated battles finished without caps or illegal actions. Reviewed native and reduced captures. Headless 1080p drawing averaged 6.13 ms without simulation or display. Graphify refreshed locally.
- Open work includes live hardware checks, balance, art refinement, footprint orientations and additional hidden-information testing. No persistent replay export. Friendly fire deferred.

## 2026-12-19 - Battlefield design decisions

- ROADMAP.md and docs/FUTURE_FEATURES.md record ruined buildings, no vaulting or destruction, class and armour vision, and deferred friendly fire. Checked both planning files for consistency. Vision numbers remain open. No runtime changes or tests.

## 2026-12-19 - Living Battlefield delivery plan

- ROADMAP.md and docs/FUTURE_FEATURES.md expand MAP-01, MAP-02, BAT-02, AI-01 and UX-01 with carts, wreckage, houses, five proposed map presets, visibility and validation. Planning only. Reviewed Graphify and checked document links. No gameplay changes or runtime tests.

## 2026-12-19 - Battlefield obstacles and vision proposal

- docs/FUTURE_FEATURES.md records the MAP-02 proposal and related generation, targeting, AI and visual checks. Reviewed current terrain costs, Woods modifiers and AI design through Graphify. No game code, balance or milestone status changed. Implementation and runtime checks await design feedback.

## 2026-12-19 - Raven title and submenus

- main.py and src/carrion/ui/{title,skirmish,squads}.py open the title on launch, route players into either mode and back, and provide a Field Manual, session settings and quit confirmation. assets/ui/raven.png and assets/ui/README.md preserve the supplied artwork and provenance. Updated README.md, ROADMAP.md and docs/FUTURE_FEATURES.md.
- tests/test_title.py covers menu selection, defaults, confirmation and a headless round trip through both modes, including the return-from-duel variable collision fixed during integration. 72 tests passed. Inspected reports/menu-* captures at 1280x720 and 800x450. No physical input or audio check. Preferences reset on exit.

## 2026-12-19 - Roadmap and build audit

- ROADMAP.md and docs/FUTURE_FEATURES.md separate verified First Skirmish features from historical duel counts and pending release checks. Stamina is the recommended next feature. No game rules changed.
- 69 tests and Ruff passed. Additional headless 6v8 runs used Battle seeds 0-99 and repeated swordsman, archer, spearman and axeman on each side. AI decisions continued pursuit. Allies won 15, opponents won 85. No draws, caps, rejected commands or stalls. This sample does not isolate team size, loadout or deployment effects. Human input, hardware audio and 1080p frame times remain unverified.

## 2026-12-19 - Optional end battle prompt

- src/carrion/combat/{duel,skirmish}.py and src/carrion/ui/skirmish.py add the four-hex routed-enemy prompt, replayable victory and pursuit. docs/COMBAT_RULES.md and docs/FUTURE_FEATURES.md record the threshold and choices.
- tests/test_skirmish.py covers all-pairs distance, morale, replay, AI pause, pursuit and reopening. 69 tests and Ruff passed. Inspected reports/offer.png and offer800.png at native and reduced scale. Four hexes chosen as the inclusive minimum. No manual playtest.

## 2026-12-19 - Routed skirmish exits

- src/carrion/combat/duel.py and src/carrion/combat/skirmish.py distinguish routed, lost and dead units. Routed units seek an edge and leave combat without a kill or corpse. src/carrion/ui/skirmish.py updates the board, queue, indicators and result. docs/COMBAT_RULES.md and docs/FUTURE_FEATURES.md record SIM-01.
- tests/test_skirmish.py covers four edges, pre-exit recovery, trapped units, occupancy, kill credit and victory. 67 tests and Ruff passed. Inspected headless reports/routed1280.png and reports/lost800.png. Skirmish only, no campaign persistence or manual playtest.

## 2026-12-19 - Pinned turn order

- src/carrion/ui/skirmish.py pins NOW, labels upcoming turns, marks round wrap, removes casualties and supports wheel and arrow navigation. Portrait selection focuses the camera and clears targeting without changing activation. README.md documents controls.
- tests/test_skirmish.py checks scrolling, round wrap, deaths, camera focus and AP preservation. 64 tests and Ruff passed. Inspected 2v2 and 8v8 headless captures in reports/turn*.png at native and reduced scale. No physical mouse playtest. Only the active fighter can act.

## 2026-12-19 - Custom skirmish squads

- src/carrion/ui/squads.py and src/carrion/ui/skirmish.py add a 1–8 per side roster editor, selected soldier removal and gear editing, scrollable portraits, full reports and Tab to revisit setup. src/carrion/combat/skirmish.py uses explicit teams, interleaved turns, two optional reserve spawns, group morale and AI checks. Default 2v2 and separate duels retained.
- Updated README.md, ROADMAP.md, docs/COMBAT_RULES.md and docs/FUTURE_FEATURES.md. tests/test_skirmish.py covers editing, removal, bounds, restarts through fresh battle construction, delegation and asymmetric matches. 18 extra seeded AI runs finished across six sizes. Scripted editor, restart and return navigation worked. Inspected reports/large1280.png, large800.png, deployed800.png and total800.png. No physical mouse playtest. Presets last only until leaving setup. Large-team balance remains unverified.

## 2026-12-19 - Raised terrain in duels and skirmishes

- src/carrion/rendering/terrain.py, src/carrion/rendering/field.py, main.py and src/carrion/ui/skirmish.py share projected hex columns, shaded banks, cover, elevation-aware picking, movement and exposed tile outlines. Added pointer zoom, middle drag, C and Home in skirmishes. README.md documents the controls. Combat rules and map seeds are unchanged.
- tests/test_elevation.py checks fixed and generated tile centres, cliff faces and camera transforms. Inspected reports/close1280.png, close800.png, wide800.png and elevation27.png in headless mode. Fixed-angle projection with sprite fighters, no free rotation or physical mouse test.

## 2026-12-19 - First Skirmish development build

- main.py, src/carrion/combat/{duel,skirmish}.py and src/carrion/ui/{action_bar,morale,skirmish}.py add a separate K mode with alternating 2v2 turns, seeded connected fields, squad targeting, delegation, spectator controls, death playback, generated tones and casualty totals. Duel flags track morale without altering duel odds. Skirmish morale affects aim, AP and flight.
- Updated README.md, ROADMAP.md, docs/ARCHITECTURE.md, docs/COMBAT_RULES.md and docs/FUTURE_FEATURES.md. tests/test_skirmish.py covers seed replay, terrain, targeting, casualties, morale, archers, wall avoidance and playback. Fixed a log-order regression discovered during implementation.
- 56 tests and Ruff passed. Seeds 0-99, swordsman and archer versus spear and axe, 56 allied wins and 44 enemy wins, zero draws, caps, stalls or illegal AI commands. Inspected reports/first1280.png, first800.png, summary.png and scripted armoury, seed entry and duel captures. Dummy mixer and no mixer completed. No real-device audio or human playtest. Fixed companion and enemy kits, automatic flight stays on board, no campaign or loot transfer. Development snapshot only.

## 2026-12-19 - Compact skill tray

- src/carrion/ui/action_bar.py lowers the boxed tray, shrinks icons to 46x44 and keeps names in the detail panel. tests/test_action_bar.py checks both layouts and the inactive gap.
- 46 tests and Ruff passed. Inspected headless reports/compact1280.png and reports/compact800.png. No live playthrough.

## 2026-12-19 - Illustrated duel action bar

- src/carrion/ui/action_bar.py uses assets/icons/skills.png and assets/icons/README.md documents the approved art. Cached 15 tiles, centred clickable slots, hotkeys, AP badges and hover status. Combat unchanged.
- tests/test_action_bar.py covers weapon mappings and spear hit targets. 45 tests and Ruff passed. Inspected dummy display captures in reports/cc_tmp at 1280x720 and 800x450. No interactive playthrough.

## 2026-12-18 — Code graph refresh

- Refreshed local graphify-out/graph.json, graph.html and GRAPH_REPORT.md. Checked 39 tracked Python files. All with top-level functions or classes appeared in the graph. Graphify skipped 44 unsupported files. No semantic media extraction.
- All 44 tests and Ruff passed. No gameplay changes.

## 2026-12-18 — Spearwall counterattack animation

- Replaced the gold line and dot in main.py with a planted spear thrust in src/carrion/animation/attacks.py. The arm draws back, drives the spear into the entry hex and returns to the brace. Misses angle away. Damage, armour changes and pushback appear at contact. Repelled fighters face the spear while sliding back.
- Added a weapon visibility option in src/carrion/rendering/field.py to keep the shield visible without drawing two spears. Combat rules and odds are unchanged.
- Added contact timing and six-direction hit and miss checks in tests/test_animations.py. All 44 tests and Ruff passed. Inspected simulated pushback and stationary frames at 1280×720 and 800×450 in reports/thrust*.png. Live playback speed was not assessed.

## 2026-12-18 — Project Graphify setup

- Installed graphifyy 0.9.131 in .venv and added .codex/skills/graphify/, .codex/hooks.json and AGENTS.md guidance. The hook uses the local executable. Run update manually after code edits.
- Ignored graphify-out/ in .gitignore. Local code extraction produced 284 nodes and 605 edges. No semantic indexing of documents or images. Graphify skipped 44 unsupported files.
- Verified hook-check, duel.py outline, HTML generation, pip check, 44 passing tests and Ruff. No game or visual changes.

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

## 2026-12-20 - WEB-01 browser preview

- main.py, src/carrion/ui/{runtime,controls,title,skirmish}.py add cooperative frames, browser preferences and confirmed battle return. Desktop run remains synchronous.
- PlayBrowser.cmd, tools/build_web.py, pyproject.toml stage a Pygbag preview or ZIP. README.md, docs/ARCHITECTURE.md and docs/FUTURE_FEATURES.md describe usage and acceptance. tests/test_web.py checks isolated staged navigation and storage with simulated web mode.
- 186 tests passed. Inspected desktop-rendered web home at 1280x720 and pause at 800x450. Removed stale Esc Quit hint, then reran six title/web tests successfully. Changed-file Ruff passed. Repository Ruff reports an existing unsorted import in concurrently edited terrain.py. Graphify refreshed.
- Package server DNS failure prevented installing Pygbag. No WebAssembly ZIP, live browser, browser audio, font or performance verification. Local concepts excluded. No deployment.

## 2026-12-22 — RUST-01 initial battlefield port

- rust/{Cargo.toml,.gitignore,src/lib.rs,reference.py,tests/parity.rs}, docs/{ARCHITECTURE,FUTURE_FEATURES}.md and log.md. Added standalone Rust hex movement, sight, cover and Python comparison harness. Python remains the playable runtime.
- 186 Python tests passed. Reference emitted 2,644 lines. Graphify refreshed. Ruff flagged pre-existing terrain.py import order. Cargo unavailable and static.rust-lang.org DNS failed, so compilation and differential checks remain unverified. No visual changes or device checks. Remaining systems listed in FUTURE_FEATURES.

## 2026-12-22 — RUST-01 overnight verification

Cargo generated rust/Cargo.lock. Offline Windows build succeeded via ~/.cargo/bin/cargo.exe. Both integration tests passed including Python parity for the fixture. No gameplay edits or visual checks. Full game remains Python.

## 2026-12-22 - RUST-01 optional desktop battlefield

- rust/src/{lib,main}.rs, rust/tests/parity.rs, rust/battles.py and src/carrion/combat/{native,battlefield,duel}.py add an opt-in worker, Python-compatible route order and seeded report comparisons. Fixed staged browser smoke failure by excluding builds without the Rust workspace. README.md, docs/ARCHITECTURE.md, docs/FUTURE_FEATURES.md and log.md updated. Graphify refreshed locally.
- Offline release build and three Cargo integration tests passed, including five paired battles (889 commands per backend). Cargo warned about denied incremental cache cleanup. Python default 186 passed in 35.58s, Rust enabled 186 passed in 78.74s (overlapping runs, not a controlled benchmark). Scoped Ruff passed. Repository Ruff still flags terrain.py I001. Native interactive and live browser checks skipped. Python remains default pending acceptance and performance work.

## 2026-12-22 - RUST-01 expanded desktop integration

- rust/src/{lib,main,terrain,combat,desktop}.rs, rust/tests/parity.rs, rust/{battles,desktop_check}.py and src/carrion/combat/{native,battlefield,duel,gear,results,skirmish,tactics}.py. Reuse snapshots until board data changes. Ported Classic and preset generation and deployment, Classic routes, initiative, damage and forecast rules, AI scoring and report calculations. The host retains seed streams and turn control.
- src/carrion/rendering/terrain.py and src/carrion/ui/{controls,skirmish}.py connect Rust settings validation and serialization, tone synthesis, projection and picking. Preserved settings schema and atomic file replacement. Corrected terrain import spacing. Updated README.md, docs/ARCHITECTURE.md, docs/FUTURE_FEATURES.md and log.md. Refreshed Graphify.
- Offline Cargo passed 3 unit and 3 integration tests including snapshot mutations, 200 maps and 12 paired 6v8 battles. Both pytest runs passed 186 tests (28.93s default and 34.18s Rust, concurrent with other checks). Ruff and strict Clippy passed. Disabled incremental compilation for the final Cargo check following Windows cache cleanup warnings. Dummy desktop check passed 12 PCM comparisons, 320 projections, 1600 picks, cross-backend settings and both desktop modes.
- Rustup failed twice while preparing the wasm32-unknown-unknown standard library download (Windows error 2). No Rust browser build or live browser acceptance. Interactive hardware play and audio remain unverified. Python remains the default. Turn execution, effects, AI planning, rendering and I/O still require Python.

## 2026-12-22 - UX-01 attack and reaction playback

- src/carrion/animation/{attacks,playback}.py and src/carrion/ui/skirmish.py reuse weapon-specific clips, delay damage and falls until contact, show movement reactions in order, and add pivot, brace, guard and recovery feedback. src/carrion/combat/{skirmish,tactics}.py expose transient impacts and contact locations. Fixed a fatal departure hiding the attacker when sight was lost.
- tests/test_animations.py, tools/simulation/check_animations.py, docs/{BATTLE_ANIMATIONS.md,opportunity-frames.png,ARCHITECTURE.md,FUTURE_FEATURES.md} and log.md record coverage. Full pytest 187 passed. Rust-enabled animation and tactics subset 22 passed. Ruff passed. Six tactical simulations per backend yielded 893 commands each. Separate controlled tests covered opportunity strikes, misses, blocks, cancellation, overlapping walls and pushback. Checked all six sword departure angles at 1x, 2x and 4x with dummy drivers. Interactive hardware, browser and small-window approval remain open.

## 2026-12-22 - UX-01 remaining battle motions

- main.py, src/carrion/ui/skirmish.py, src/carrion/animation/{poses,attacks}.py and src/carrion/rendering/{field,tithebreaker}.py implement shared defensive poses, gait changes, bow recovery, injury effects, guard and rest, panic, yield and timed collapse. Gaits, guarded-miss parries and exhaustion slumps are cosmetic. No new combat statuses or save changes.
- tests/test_animations.py checks triggers, pose changes, both facing directions, boss landings and exit playback. tools/simulation/preview_animations.py renders docs/battle-motion.gif. Updated docs/{BATTLE_ANIMATIONS,FUTURE_FEATURES,ARCHITECTURE}.md and log.md.
- 190 Python tests and 30 Rust-enabled targeted tests passed. Ruff passed. Six seeded battles per backend each totaled 893 commands. Dummy desktop smoke checks passed. A scripted duel rendered 12 fall frames at both 1280x720 and 800x450. Reviewed the motion sheet and corrected foot placement and landing orientation. Device audio, live browser and physical play checks remain open.

## 2026-12-23 | UX-01 tabletop battle presentation

- Added assets/characters/company-busts.png and documented provenance in assets/characters/CONCEPTS.md. Wired the atlas into tools/build_web.py and src/carrion/rendering/{miniatures,field}.py. Updated src/carrion/animation/{poses,attacks}.py for torso motion, planted bases and separate equipment. Updated src/carrion/ui/{trim,skirmish,action_bar}.py for portraits, meters and leather/brass panels. No rule changes.
- Added atlas coverage in tests/test_animations.py. Updated docs/FUTURE_FEATURES.md and docs/battle-motion.gif, captured docs/tabletop-battle.png and docs/tabletop-close.png. Reviewed 1280x720 and reduced 800x450 renders plus a motion frame.
- pytest 191 passed, Ruff clean, six seeded battles with 893 commands and 32 sample types, desktop smoke passed, offline Cargo 6 passed with incremental cache cleanup warnings. Graphify updated. Live hardware and browser visuals remain unchecked. Archetypes share faces and painted armour, including one fixed Warden design.

## 2026-12-23 | UX-01 named figures, armour and terrain

- assets/characters/{recruits.png,CONCEPTS.md}, assets/environment/{battlefield.png,README.md}, src/carrion/rendering/{miniatures,scenery,terrain}.py and tools/build_web.py now share 16 starting faces and 20 scenery tiles. Applied material shading for five armour types, unarmoured fallback, meadow plants and seeded lighting. No simulation changes.
- tests/{test_animations,test_web}.py, docs/FUTURE_FEATURES.md and docs/{recruit-armour,tabletop-battle,tabletop-close}.png cover the change. Checked 1280x720 and 800x450 renders. 192 tests passed, Ruff clean, six battles with 893 commands, 32 sample types, graph refreshed. Browser build and APK atlas contents verified. Chrome reached the loader but access to pygame-web.github.io was denied. No live browser gameplay result. Non-roster names retain class art and the Warden has one design.

## 2026-12-23 | UX-01 active fighter and left-drag camera

- main.py and src/carrion/ui/{runtime,skirmish}.py separate clicks from drags and keep HUD controls immediate. Skirmish adds pan margins at fit. src/carrion/animation/poses.py highlights the idle actor on a stationary base with a 1.55 second cycle independent of playback speed. No combat rules changed.
- README.md, docs/FUTURE_FEATURES.md, docs/active-turn.gif, tests/{test_elevation,test_animations}.py document and verify the interaction. 195 tests passed, Ruff clean, desktop smoke passed, Graphify refreshed. Inspected 1280x720 and 800x450 headless renders. Physical mouse and live browser testing remain unverified.

## 2026-12-23 | UX-01 painted tabletop weapons

- assets/characters/{weapons.png,CONCEPTS.md}, src/carrion/rendering/{weapons,miniatures}.py, src/carrion/animation/{attacks,poses}.py and tools/build_web.py integrate six painted weapons from public-domain museum references. The same grips drive idle, parry, spearwall, attack and bow poses. Combat timing and rules unchanged.
- tests/{test_animations,test_web}.py, docs/{FUTURE_FEATURES.md,weapon-review.png,battle-motion.gif}. Verified native and reduced renders in both directions, 196 tests, Ruff, desktop smoke, 6 seeded fights with 893 commands and 32 sample types. Graph refreshed. Live browser not checked. Engraving is less visible at fit zoom.

## 2026-12-23 - Two-handed Claymore

- Under src/carrion, combat/{gear,duel,warden}.py, ui/{action_bar,armoury,squads}.py, animation/{attacks,poses}.py and rendering/{miniatures,weapons}.py replace Sword with Claymore, lock shields, retain Feint and damage, and add a support grip to the enlarged sword art. Legacy Warden Sword presets map to Claymore without shield.
- Updated tools/simulation/check_animations.py, README.md, docs/{BATTLE_ANIMATIONS,FUTURE_FEATURES}.md and tests/test_{action_bar,animations,duel,endurance,gear,skirmish,tactics,warden,weapon_rules}.py. Shield scenarios explicitly equip a short sword.
- 197 pytest checks passed, then 3 Warden checks including the added migration case passed. Ruff and rust/desktop_check.py passed. Inspected native and reduced sprites both ways. No live browser or full-window visual review. Balance after losing shield remains unmeasured.

## 2026-12-23 - Skirmish-only menu and sound research

- Removed standalone Duel flow and D shortcut from main.py and src/carrion/ui/title.py. Kept shared combat and test helpers. Preserved pre-edit launcher locally in logs/main-before-duel-removal.py.txt. Updated README.md, docs/FUTURE_FEATURES.md, tests/test_title.py, tests/test_web.py and rust/desktop_check.py. Campaign untouched.
- assets/audio/README.md records 15 Freesound candidates, licenses and proposed playback checks. No downloaded recordings or audio changes. Workspace DNS blocked downloads. Listening and final selection remain open.
- 198 pytest tests passed including staged browser flow. Desktop smoke passed. Reviewed title renders at 1280x720 and 800x450. Live browser and audio playback checks skipped.

## 2026-12-23 - Bow positioning and offline combat audio

- src/carrion/combat/{awareness,duel,gear,skirmish}.py, src/carrion/ai/{orders,positioning}.py and src/carrion/ui/skirmish.py let arrows pass allies, grant +10 aim points downhill and scale remaining accuracy by 30% once for adjacent enemy pressure. Shared Battle.forecast includes roster context. Threats, cover thresholds, logs and previews updated.
- src/carrion/audio/combat.py, assets/audio/{combat/*.wav,README.md}, tools/{bake_combat_audio,build_web}.py and the skirmish UI schedule four variations each across six weapons and eleven related cues. Freesound download unavailable (DNS and no browser connection). All 68 samples are original procedural substitutes including provisional synthesized voices.
- README.md, docs/{COMBAT_RULES,ARCHITECTURE,FUTURE_FEATURES}.md and tests/test_{awareness,battlefield,cover,weapon_rules,web,combat_audio}.py updated. 204 pytest checks, Ruff and desktop smoke passed, Graphify refreshed. Dummy mixer decoded all 68 WAVs and queued plate strikes from all six weapons. Hardware listening, live browser audio and balance playtesting remain open.

## 2026-12-23 - Muffled vocals and footstep-only movement

- src/carrion/ui/skirmish.py removes walking mail noise. src/carrion/audio/combat.py limits step cadence and lowers step and voice gain. tools/bake_combat_audio.py and assets/audio/combat/{pain,death,step}_0..3.wav edit the existing clips for softer steps and muffled voices.
- tests/test_combat_audio.py covers accelerated movement and chainmail. assets/audio/README.md and docs/FUTURE_FEATURES.md record decisions and candidate recordings. External DNS and local audio transfer were unavailable, so shortlisted files and generated alternatives could not be saved locally. No speaker audition.
- Verified 12 reproducible WAV edits, reduced high-frequency energy, 206 pytest passes, Ruff and desktop smoke. Refreshed Graphify.

## 2026-12-23 - TAC-01 opportunity attacks on adjacent movement

- src/carrion/combat/{tactics,skirmish}.py now shares movement resolution in both modes. Each voluntary step from a threatened tile checks eligible melee defenders before moving, including circling. Standard retains single-wall entry and no facing. Preserved the reaction budget, escape and forced-movement exceptions. README.md, plans/TAC-01.md and docs/{COMBAT_RULES,FUTURE_FEATURES}.md updated.
- tests/test_{tactics,positioning,skirmish}.py reproduce the missed enemy reaction and check all six directions and safe movement after a spent reaction. 207 tests, Ruff, desktop smoke passed. Dummy SDL verified opportunity playback before movement for both teams with F2 on and off. Graphify refreshed. Live balance and browser playtesting remain open.

## 2026-12-23 - Sword grip sprites

- src/carrion/rendering/{hands,miniatures,weapons}.py and src/carrion/animation/{attacks,poses}.py add original shaded leather fingers, thumb, wrist cuffs, grip-aligned hilts, shoulder-connected Claymore support and revised windup. Shared weapon hand rendering also applies to other weapons. No combat rule changes.
- tests/test_animations.py covers mirrored hand counts and support position. docs/{BATTLE_ANIMATIONS.md,FUTURE_FEATURES.md,sword-grips.png} record review. Inspected headless idle and attack frames at native, enlarged and 800x450-equivalent scale. 208 tests, Ruff and desktop smoke passed. Refreshed Graphify. Live browser motion not reviewed.

## 2026-12-23 - UX-01 full-width skirmish UI and scrolling skill tray

- src/carrion/ui/{action_bar,skirmish,trim}.py implement full-width map, portrait queue, compact orders, optional details, path dots and risk callouts. Added five visible cards, independent scrolling with arrows/wheel/Page Up and Down, fixed End Turn, and safe leather texture colours. Existing combat abilities and rules retained. No unlock tree.
- tests/{test_action_bar,test_weapon_rules}.py check card bounds, mapping, scrolling, Spearwall, Turn and callout placement. Updated README.md and docs/{ARCHITECTURE,FUTURE_FEATURES}.md. docs/{skirmish-hud,skirmish-tray}.png are staged review captures from the game using existing project assets.
- 210 pytest tests, Ruff and desktop smoke passed. Reviewed 1280x720 and 800x450 Pygame renders and refreshed Graphify. Actual browser and live mouse feel not checked. Uses current artwork and custom trim rather than replacing the terrain art.

## 2026-12-23 TAC-01 - Hold routed movers on opportunity strikes

Updated src/carrion/combat/tactics.py, skirmish.py and awareness.py plus src/carrion/ui/skirmish.py. Fleeing triggers eligible strikes in either mode. A hit or miss stops departure for the activation. Only completed steps cost movement resources. The preview marks the blocked step.
Updated tests/test_tactics.py, tests/test_animations.py, README.md, docs/COMBAT_RULES.md, docs/FUTURE_FEATURES.md and plans/TAC-01.md. Ruff, 212 tests, Rust desktop checks and graph refresh passed. Inspected headless 1280x720 and scaled 800x450 renders. No live playthrough. Existing reaction and stamina limits still apply.

## 2026-12-23 TAC-01 - Always-on tactics
Removed the deployment toggle and F2 binding in src/carrion/ui/battlefields.py. Enabled tactics for new games and restarts in src/carrion/ui/skirmish.py. Updated tests/test_tactics.py and tests/test_lifecycle.py to distinguish rematches from replaying historical commands. Internal simulation still supports legacy rules. Updated README.md, docs/COMBAT_RULES.md and docs/FUTURE_FEATURES.md. Ruff, 212 tests, desktop checks and graph refresh passed. Inspected deployment controls at 1280x720 and scaled 800x450 headlessly. No manual playthrough.

## 2026-12-23 WORLD-01 - Blackwater Vale travel preview
main.py and src/carrion/ui/title.py open the session campaign via C. src/carrion/campaign/travel.py handles hourly road travel, tolls, provisions and stopping. src/carrion/ui/atlas.py renders original procedural placeholder art and six settlements, route previews and time controls. README.md and docs/FUTURE_FEATURES.md document the preview. Updated tests/test_title.py, tests/test_web.py and added tests/test_atlas.py. Ruff, 214 tests, desktop checks and graph update passed. Inspected 1280x720 and scaled 800x450 renders. No live browser playthrough. No disk save, combat encounters, weather or generated geography yet.

## 2026-12-23 SAVE-01 - Campaign persistence plan
Added plans/SAVE-01.md and linked ROADMAP.md and docs/FUTURE_FEATURES.md. Proposed journey saves, recovery, browser and desktop storage, company outcomes and world continuity. Checked links and example arithmetic. Documentation only. No runtime tests or implementation.

## 2026-12-23 WORLD-01 - Regional camera and travel scenery
main.py passes wheel cursor coordinates. src/carrion/ui/atlas.py adds camera tracking, zoom, drag, projected town picking, time lighting and party markers. src/carrion/rendering/vale.py draws original prototype terrain and buildings using the existing project models. Updated tests/test_atlas.py, README.md and docs/FUTURE_FEATURES.md. Checked 1280x720 close view and 800x450 overview headlessly. Ruff, 215 tests, desktop checks and graph update passed. No live playthrough. The 2D region still uses fixed road travel.

## 2026-12-23 WORLD-01 - Road bandits
src/carrion/campaign/bandits.py defines two patrols, interception, evasion, ambush rosters and one-time settlement. main.py, src/carrion/ui/atlas.py and src/carrion/ui/skirmish.py connect the map, encounter prompt, tactical fight and return. Updated tests/test_atlas.py, README.md and docs/FUTURE_FEATURES.md. Ruff, 217 tests, desktop checks and graph update passed. Inspected native and scaled encounter renders and simulated a headless Bridge Wolves victory through arrival. Fixed patrol roads, fresh squads and session-only outcomes. No live browser playthrough.

## 2026-12-23 WORLD-01 - Party orders and six patrols
src/carrion/campaign/bandits.py adds four gangs. src/carrion/campaign/travel.py and src/carrion/ui/atlas.py add hourly road waypoints, automatic halts, turning back, town redirection and marker spacing. Updated tests/test_atlas.py, README.md and docs/FUTURE_FEATURES.md. Verified all patrols both ways, food and toll accounting, and headless native detail and 800x450 overview. Ruff, 219 tests, desktop checks and graph update passed. No live playthrough. Orders snap to completed hours and remain road-bound.

## 2026-12-23 WORLD-01 - Point movement and party vision
src/carrion/campaign/overland.py adds shared coordinates, bridge paths, cross-country movement, forage and night sight. src/carrion/campaign/bandits.py adds local detection and interception. src/carrion/rendering/vale.py shares river geometry. src/carrion/ui/atlas.py handles ground orders, sight shading, patrol rings and warnings. Updated tests/test_atlas.py, README.md and docs/FUTURE_FEATURES.md. Ruff, 222 tests, desktop checks and graph refresh passed. Inspected headless 1280x720 and 800x450 renders. No manual playthrough. Sight is radial without terrain occlusion. Bandits still follow their patrol roads.

## 2026-12-24 - Static Vercel deployment configuration
Added vercel.json for a static Pygbag build and extraction to dist/site. Updated tools/build_web.py to retain combat WAV files and README.md with deployment checks. The remote build script at 2c291d9 predates the local audio staging. Ruff, desktop checks, 222 tests and graph refresh passed. Uncached build timed out after 75 seconds. A temporary offline test using the existing HTML and favicon verified extraction, index and APK integrity with current sources. No live deployment, clean Linux install or browser sound test.

## 2026-12-24 - Vercel static game build
Added vercel.json, updated tools/build_web.py to permit WAV assets and documented deployment in README.md. Local checks passed on the development workspace, including 222 tests and offline archive extraction. The uncached build timed out. Production deployment remains unverified.

## 2026-12-24 - Synchronize playable build with GitHub
Prepared the local game, combat audio, weapon art, browser builder, tests, plans and runtime documentation on top of 6931144. Preserved the earlier remote Vercel entry above. Excluded machine settings, standalone art studies and generated build folders. Ruff, 222 tests and desktop checks passed locally. Live deployment not verified.

## 2026-12-24 - Test-only auto-battle controls

TestAutoBattle.cmd opts into CARRION_TEST_AUTOBATTLE=1 for the launcher session. Updated src/carrion/ui/runtime.py, skirmish.py and title.py to hide delegation controls and hints and ignore their input in ordinary desktop and browser play. README.md documents the launcher. Updated tests/test_{awareness,battlefield,lifecycle,orders,skirmish}.py for explicit opt-in and blocked inputs. 224 tests passed, UI and test lint passed, and both toolbars were visually checked. Browser mode simulated only.

## 2026-12-25 - Blackwater Vale campaign and visual production planning

Added plans/CAMPAIGN.md, plans/CAMPAIGN-CONTENT.md and plans/CAMPAIGN-ART.md. Linked from plans/README.md and docs/FUTURE_FEATURES.md. Proposed 12 campaign packages, six settlements, twelve services, fourteen contracts and staged asset preparation. Checked plan links, Markdown table widths, package and quest counts, fixture arithmetic and the six-hour toll-free route with travel.route. No runtime edits, asset generation, purchases or approvals. Full game tests and visual inspections were skipped for this documentation-only change. Art decisions, balance, implementation and live platform validation remain open.

## 2026-12-25 - Blackwater Vale campaign concept art

Created four AI-generated review mockups and provenance notes in assets/campaign/concepts/blackwater-vale, with local archive dist/Blackwater-Vale-Campaign-Art.zip. Checked the rendered images and example prices. Town crowd and clothing continuity need art review. Flattened concepts only, no gameplay or release integration.

## 2026-12-25 - First town campaign journey

Added src/carrion/campaign/company.py and src/carrion/ui/town.py. Updated src/carrion/ui/atlas.py, src/carrion/campaign/bandits.py and main.py for T town entry, recruits joining ambushes, finite trade, a timed delivery, roster, rest and dawn payroll. Local concept art is shown with live controls and map fallback. Added tests/test_town.py and plans/CAMPAIGN-PROGRESS.md. Updated README.md and docs/FUTURE_FEATURES.md. Fixed stale font cache during pygame reinitialisation. 227 tests passed. After final hint and price preview changes, 13 targeted tests and Ruff passed. Inspected 800x450 and 1280x720 renders. Session only, no lasting casualties, no live browser verification. Hourly campaign automation enabled, first unattended execution unverified.

## 2026-12-25 - SAVE-01 desktop quickslot

Added src/carrion/campaign/snapshot.py and desktop_save.py. Integrated desktop map F5/F9 confirmations in src/carrion/ui/atlas.py. Updated README.md and plans/CAMPAIGN-PROGRESS.md. Version 1 JSON stored in per-user blackwater.sqlite3 next to settings. Saves journey, off-road steps, town IDs, patrols, company, stock, payroll and delivery state. Retains previous valid revision. Loading rejects incompatible versions and pauses without advancing offline time. Tests in tests/test_campaign_save.py and tests/fixtures/blackwater-v1.json. Full suite 232 passed before final fixture test, then 19 focused tests passed including rollback. Ruff passed. Inspected map footer at 1280x720 and confirmation at 800x450. Desktop only, single slot, no live browser or mid-battle saving. Next add named slots and metadata with migration coverage.

## 2026-12-25 - SAVE-01 named desktop storage

src/carrion/campaign/desktop_save.py adds save_manual(path, state, campaign, name, expected_head=...) and manuals(path, campaign). Caller supplies stable campaign ID and case-sensitive slot name. Creation defaults to no overwrite. Confirm with the listed head revision. SQLite adds manual rows atomically, retains previous readable state and leaves legacy quicksave rows untouched. Listing returns decoded snapshots and UTC timestamps, flags recovery and omits unreadable or incompatible slots. No snapshot schema change.
tests/test_campaign_save.py covers legacy database with schema-one fixture, same name across campaigns, stale confirmations, recovery and unchanged quicksave. 7 save tests and 234 full tests passed, Ruff clean, graphify-out/ refreshed locally. No visual changes or browser checks. Next add campaign identity wiring and a reversible manual slot picker with overwrite confirmation and explicit unavailable-slot feedback before Continue. F5/F9 remain quickslot only.

## 2026-12-25 - SAVE-01 desktop manual picker

src/carrion/ui/atlas.py and src/carrion/ui/save_picker.py add a reversible F6 map panel with named saves, revision checks, paused restore, recovery warning and mouse controls. README.md documents keys. tests/test_campaign_save.py covers a hired companion en route to Greyford, cancellation and mouse loading in a fresh Atlas. 235 pytest tests passed, Ruff clean. Inspected rendered picker at 1280x720 and confirmation at 800x450. graphify-out/ refreshed. Desktop only, single blackwater-vale campaign namespace. Unreadable slots omitted. No browser or live window check. Next add title Continue with reliable ordering across quick and manual saves, then rotating autosaves.

## 2026-12-25 - SAVE-01 Continue, automatic rotation and desktop transfer

main.py, src/carrion/ui/title.py, src/carrion/ui/atlas.py and src/carrion/ui/save_picker.py connect desktop Continue [R], confirmation over a live journey, disabled empty state, paused recovery and read-only F6 autosave browsing. Arrival and successful resupply settle payroll before writing. src/carrion/campaign/desktop_save.py tracks commit order in SQLite history and keeps three automatic snapshots per campaign separately from manual and quick saves. Dated legacy manual saves outrank undated legacy quicksaves. Schema-one JSON unchanged. tools/campaign_transfer.py and README.md cover create-only export and import.
tests/test_title.py and tests/test_campaign_save.py cover keyboard/mouse routing, empty state, rotation, isolation, corrupt heads, arrival, work and older autosave loading. Full suite 238 passed. Added portable test afterwards, passed separately. Ruff clean. Fresh-process fixture import/export and paused resume at 11 with Ines passed in temporary storage. Inspected title and F6 renders at 1280x720 and 800x450. graphify-out/ refreshed. No live browser or interactive window check. Desktop UI still uses a single campaign namespace. Next implement IndexedDB transactions and browser transfer, then campaign management and persistent battle results. No art decisions changed.

## 2026-12-25 - UX-01 A5 roadmap validation

tools/simulation/profile_frames.py now checks actual spectator activity, resets each phase and supports configurable samples and hidden runs. src/carrion/audio/combat.py drops invalid cached sounds on device loss. tests/test_combat_audio.py reproduced the playback exception and now passes. docs/BATTLE_BASELINE.md records Windows 1080p results. Preview, 1x and 4x p95 were 15.20, 17.76 and 20.86 ms over 1200 frames each. Missing SDL driver check passed. Full pytest 240 passed, Ruff clean, graphify-out/ refreshed. No game visuals changed. A5 remains open for visible timings, physical controls and listening. Next profile render and scaling separately. Campaign checkpoint unchanged, browser persistence still pending.

## 2026-12-25 - SAVE-01 isolated browser storage prototype

tools/campaign_store.js exposes openValeStore(validate) with read(campaign), write(campaign, kind, slot, body, expectedRevision) and close(). Validation must return true synchronously. IndexedDB commits newest-first records per campaign, retaining two revisions per quick/manual slot and three autosaves. Expected revision defaults to create-only for quick/manual saves. Success waits for commit.
tests/campaign_store.html passed in isolated headless Edge over loopback with a stub validator. Verified concurrent creation conflict, invalid input rejection, fallback retention, rotation, isolation and reopen. README pytest 240 passed, Ruff clean, graphify-out/ refreshed. No game visuals changed. No gameplay integration or schema change. Next bridge Pygbag to Snapshot.decode, test the actual Greyford fixture and corrupt-head recovery, then wire browser save/resume and portable transfer. Desktop checkpoint unchanged.

## 2026-12-25 - CAM-01 / CAM-05 recruit recovery

main.py and src/carrion/campaign/encounter.py bind available recruits to ally slots, checkpoint desktop encounters before and after combat and apply a company-local battle sequence once. src/carrion/campaign/company.py and src/carrion/ui/town.py keep Fallen or Lost hires on payroll but out of battle until successful town rest. src/carrion/campaign/snapshot.py writes schema 2 and migrates schema 1 with no recovering hires and zero resolved encounters. Withdrawal without a final report applies the existing gold penalty only.
tests/test_encounter.py, tests/test_browser_save.py and tests/test_campaign_save.py cover real reports, migration, duplicate rewards, stale seeds, roster and transfer. 32 focused tests passed including atlas and town. Ruff clean. Inspected build/roster1280.png and build/roster800.png. graphify-out/ refreshed. Automatic approval review blocked full-suite verification due to an external Visual Studio telemetry connection with unknown payload. Do not retry that action without resolving the risk. Founders, equipment and formation remain pending. Next extend stable identity to founders. No permanent deaths, web autosave or art changes.

## 2026-12-25 - CAM-05 founding soldiers and mixed casualties

src/carrion/campaign/company.py defines permanent company-local founder-1, founder-2 and founder-3 (sword, spear and bow). src/carrion/campaign/bandits.py and encounter.py field ready IDs in order and reconcile every ally by frozen slot. src/carrion/campaign/snapshot.py accepts founder IDs in schema 2 recovery lists. Earlier saves imply healthy founders. Older readers cannot load saves with wounded founders. src/carrion/ui/town.py shows readiness and rest status. src/carrion/ui/atlas.py blocks empty fights while preserving Evade. No permanent deaths or changes to automatic testing or manual controls.

tests/test_encounter.py covers mixed casualties through reload, shifted slots, rest and zero-ready keyboard/mouse handling. 38 tests passed across encounter, campaign_save, browser_save, town, atlas and title. Ruff and pip check clean. Graphify updated. Headless main.py (Play.cmd target), simulated C, T and roster click with injected founder injury, inspected scaled build/founders1280.png and build/founders800.png. No physical desktop or WASM playthrough. Full suite still deferred due to prior telemetry review. Next persist equipment by soldier ID with save migration and validation, then formation and reserves.

## 2026-12-25 - CAM-05 Issued gear

src/carrion/campaign/company.py assigns each issued item one owner by permanent ID. src/carrion/ui/town.py lets players swap weapons and armour, stow and transfer shields through Company. Two-handed swaps stow conflicting shields. src/carrion/campaign/snapshot.py upgrades schemas 1 and 2 to 3 with original kits and rejects incomplete or conflicting assignments. bandits.py and encounter.py use these kits and reject stale ownership. Durability remains battle-local.

tests/test_encounter.py covers migration, mixed kit, deployment, withdrawal, reload and malformed owners. tests/test_campaign_save.py and local tests/test_browser_save.py use a future version sentinel. 39 focused tests passed locally and 35 with isolated checkpoint sources. Ruff clean and Graphify updated. Headless main.py C > T > Company > Spearman > Swap weapon > Claymore confirmed shield stowed at build/kit800.png and build/kit1280.png. Full suite deferred due to unresolved telemetry review. No hardware or WASM run. Next persist formation order and reserves.

## 2026-12-25 - CAM-05 Deployment order and reserves

src/carrion/campaign/company.py keeps ordered field slots separate from roster and payroll. Reserves keep their equipment and wages. Recovering members skip combat without losing their place. src/carrion/ui/town.py adds keyboard and mouse slot swaps, reserve and rejoin in Company. src/carrion/campaign/snapshot.py migrates schemas 1 to 3 to schema 4 with original order, preserving existing gear. Deployment uses existing Merchant's Road spawn positions, not custom tile placement.

tests/test_encounter.py checks migration, order, reserve swaps, wounds, payroll, kit, invalid formations, stale reports and distinct non-rock positions. 40 focused local tests passed and 36 isolated checkpoint tests passed. Ruff clean and Graphify updated. Headless main.py C > T > Company mouse swap and reserve, plus keyboard Visit check, confirmed spear first and archer in reserve. Inspected build/formation800.png and build/formation1280.png. No hardware or WASM run. Full suite deferred due to telemetry review. Next verify repeated journeys across desktop and browser saves with gear and reserves, then CAM-06 finite trade.

## 2026-12-25 - CAM-01 Repeated resumes

tests/test_campaign_save.py resumes each boundary twice in SQLite with permanent gear and reserves. Replaying delivery, payroll and victory leaves balances unchanged. The 12-crown toll is paid once and a halted overland march finishes identically. Local tests/test_browser_save.py runs the same journey through Python browser recovery. 42 focused tests passed locally and 37 on isolated checkpoint sources. Ruff clean. Browser runtime, hardware and full suite remain unverified due to missing WASM runtime and earlier telemetry review. Next CAM-06 fixed quotes and load limits.

## 2026-12-25 - CAM-06 Finite town markets

src/carrion/campaign/company.py validates a complete buy or sale before changing either purse or inventory. Quotes bind prices, time, town, stock, cargo, cash and revision. Fixed provisional load limit 20, iron 3, tools 2, all other bundles and sealed parcels 1. Existing overweight cargo may be sold. src/carrion/campaign/snapshot.py migrates schemas 1-4 to 5 with trade revision zero. src/carrion/ui/town.py shows limits, projected load and balance, refusal reasons and maximum purchase. Single-good town UI with multi-good checkout supported in simulation.

tests/test_town.py, tests/test_campaign_save.py and tests/test_encounter.py cover atomic rejection, stale quotes, click confirmation, same-stall losses for every good in both towns, migration, reload and resale. 45 local focused tests and 40 isolated checkpoint tests passed. Python browser recovery twice after a sale rejected its stale quote. Ruff and pip check clean. Graphify refreshed. Headless main.py C > T > Market > Iron > maximum > buy confirmed six iron, 72 crowns and load 18/20. Inspected build/market800.png and build/market1280.png. Full suite deferred per telemetry review. No hardware or live WASM run. Next CAM-06 travelling trader and later regional restocking.

## 2026-12-25 - CAM-06 Travelling trader

src/carrion/campaign/company.py tracks a single trader on the six-hour Dunmere to Greyford road, departing Greyford at 08:00 and reversing at each end. Provisional constants set 45 crowns, 3 of each good and load 32. src/carrion/ui/atlas.py shows T or click during contact. src/carrion/ui/town.py uses the existing quote and market flow, Esc returns to paused travel and Space continues. No combat, rewards or restocking on contact. src/carrion/campaign/snapshot.py adds independent inventory in schema 6.

tests/test_town.py checks contact at 11:00, rejection, return trip, no change in patrol state, reload twice and stale quotes. tests/test_campaign_save.py and tests/test_encounter.py retain legacy migration fixtures. Schema 5 manually upgraded. 47 focused tests passed locally and 42 isolated. Ruff clean, Graphify updated. Inspected simulated main.py road contact and purchase at build/trader2-800.png and build/trader5-1280.png. Live hardware and WASM remain untested. Full suite deferred for prior telemetry review. Next CAM-07 delivery journal and outcomes.

## 2026-12-25 - CAM-07 The Sealed Roll journal

src/carrion/ui/atlas.py and town.py open a paused journal via J or click. It lists issuer, destination, fee, remaining time and return conditions. src/carrion/campaign/company.py records one final outcome. Refusal and early return require confirmation in Dunmere. An overdue parcel still occupies space until returned without payment. src/carrion/campaign/snapshot.py schema 7 preserves existing paid receipts. Older saves cannot distinguish a past unpaid return from a fresh offer.

tests/test_campaign_save.py and tests/test_encounter.py cover migration, journal pause, cancellation, refusal, abandonment, expiry, return, exact deadline payment and two reloads with no extra payout. 51 focused local tests and 46 isolated checkpoint tests passed. Ruff clean and Graphify refreshed. Inspected headless main.py journal click at build/journal-800.png and build/journal-1280.png. Hardware and live WASM untested. Full suite deferred for prior telemetry review. Next separate reusable contract templates from saved instances and extend journal beyond this delivery.

## 2026-12-25 - CAM-07 Contract templates and receipts

src/carrion/campaign/contracts.py separates The Sealed Roll and The Red Sash templates from stable company-local instances. company.py, encounter.py and snapshot.py save issuer, fallback, targets, acceptance, deadline, progress, ending, escrow, events and receipt in schema 8. Older saves preserve delivery outcomes and already defeated targets. src/carrion/ui/town.py offers the bounty at Eastbank and a second journal page. Defeating the Red Sashes credits only the existing 35-crown patrol fee. Live capture and employer clues await prisoner support.

tests/test_campaign_save.py and tests/test_encounter.py cover migration, refusal, abandonment, expiry, pre-cleared targets, victory replay after two loads and inconsistent records. 54 focused tests passed locally and 49 isolated. Ruff clean and Graphify refreshed. Inspected simulated main.py build/sash-800.png and build/sash-1280.png. No hardware or WASM playthrough. Full suite deferred for prior telemetry review. Next CAM-08 split watches and interruption.

## 2026-12-25 - CAM-08 Interruptible town rest

src/carrion/campaign/company.py, src/carrion/ui/town.py and atlas.py preserve one-step rest and add optional split watches with at least three hours to dawn. Pause one hour into the second watch. Only the completed first watch spends a ration. T resumes the decision. Leave early without recovery or finish for one more ration, dawn wages and recovery. Desktop autosaves both transitions. src/carrion/campaign/snapshot.py schema 9 validates paused camp time and location. Earlier saves start outside camp.

tests/test_campaign_save.py and tests/test_encounter.py check migrations, interrupted rest, blocked travel, both exits, two reloads, no repeated healing or wages, low rations and invalid times. 57 focused local tests and 52 isolated checkpoint tests passed. Manual schema 8 migration and Python browser recovery passed. Ruff, pip check and Graphify update passed. Inspected simulated main.py with temporary saves at build/camp4-800.png and build/camp6-1280.png. No physical desktop or live WASM run. Full suite deferred for prior telemetry review. Next assign distinct duties per soldier per watch. This first slice has safe town rest only, no raids or disputes.

## 2026-12-25 - CAM-08 Individual watch duties

src/carrion/ui/town.py offers Watch 1 and Watch 2 assignments under Camp. Select an assigned soldier again to clear. src/carrion/campaign/company.py enforces one duty per present, healthy member per watch, including present reserves. encounter.py removes injured soldiers from planned duties. snapshot.py schema 10 migrates existing saves with empty schedules. A completed watch uses one herb bundle instead of a ration for cooking, converts linen to bandages for crafting and can treat one casualty with bandages already on hand. Missing materials skip work. Inspecting gear and guarding safe towns reserve time only. No persistent gear wear or danger added here.

tests/test_campaign_save.py and tests/test_encounter.py cover migration, assignment conflicts, keyboard controls, early leave, completed work, interrupted saves, repeat loads, single payroll and recovery. 60 focused tests passed locally and 55 isolated. Ruff clean and Graphify refreshed. Inspected headless main.py duty picker at build/duty7-800.png and build/duty7-1280.png. No hardware or live WASM playthrough. Full suite deferred for prior telemetry review. Next safe camp interruptions and disputes before regional economy.

## 2026-12-25 - CAM-08 wage dispute

src/carrion/campaign/company.py previews actual dawn payroll and pauses the second watch for a shortfall when at least three hours remain. src/carrion/ui/town.py previews payment and arrears. Leave to find funds or carry debt to dawn. Shorter rests explicitly show the debt choice up front.

tests/test_campaign_save.py verifies both decisions across repeated desktop reloads, completed work, healing and later debt collection once. 62 focused local tests and 57 isolated passed. Ruff and pip check clean. Graphify refreshed. Inspected headless main.py with temporary saves at build/wages4-800.png and build/wages6-1280.png. Full suite deferred for prior telemetry review. No hardware or live WASM run. Next strengthen interrupted watch handling and regional supply dependencies.

## 2026-12-25 - CAM-08 meal reservations

src/carrion/campaign/company.py, snapshot.py and src/carrion/ui/town.py count only outstanding watches, substituting available herbs for assigned cooks. The preview and save validator now agree when the first watch uses the last ration. tests/test_campaign_save.py checks partial and fully supplied cooks, short stocks, early departure, resume and invalid remaining meals. 65 focused local tests and 60 isolated passed. Ruff and pip check clean, Graphify refreshed. Inspected temporary headless main.py at build/meals4-800.png and build/meals6-1280.png. Hardware, WASM and the full suite remain unverified. Next CAM-09 finite production and shipment accounting.

## 2026-12-26 - CAM-09 finite supply between Dunmere and Greyford

src/carrion/campaign/{supply,company,snapshot}.py and ui/town.py track provisional linen and tools flows, schema 11 and shortage prices. tests/test_campaign_save.py and test_encounter.py cover migration, seven-day disruption, delivery and loss replay, elapsed parity and two profitable trading round trips without patrols. 68 focused local and 63 isolated tests passed, Ruff and pip check passed. Inspected headless main.py shortage list at 800x450 and quote at 1280x720. Full suite, physical display and WASM unverified. Next show inbound cargo and delays. Live raids and war still need event sources.

## 2026-12-26 - CAM-09 market arrival report

src/carrion/ui/town.py shows the inbound load, origin and due time or delay at the two markets. tests/test_town.py verifies both directions, trader exclusion, read-only preview and removal after delivery. 69 focused local and 64 isolated tests passed, Ruff and pip check passed. Inspected main.py at 800x450 with a simulated closure. Full suite, physical display and WASM remain unverified. Next connect road events to shipment losses and delays, then check net trading income with live travel costs and patrols.

## 2026-12-26 - CAM-09 patrol disruptions and trading costs

src/carrion/ui/atlas.py and campaign/company.py delay imports at affected road endpoints for a provisional 72 hours per fresh patrol contact. tests/test_campaign_save.py checks a real Bridge Wolves encounter, shortage and one recovery, plus hourly reload parity with two evasions. Two direct round trips net +8 crowns after Ines and full reprovisioning. The Eastbank detour nets -8 (40 margin less 24 tolls, 4 payroll and 20 provisions). Long-term income remains unproven. 72 focused local and 67 isolated tests passed, Ruff and pip check passed. No layout changes. Full suite, hardware and WASM pending. Next CAM-10 local warrants and restitution. War and direct cargo theft still need event sources.

## 2026-12-26 - CAM-10 local warrant foundation

src/carrion/campaign/{company,snapshot}.py and ui/town.py separate town standing, faction scores and local heat in schema 12. A reported theft with a witness changes local standing and heat. Payment costs a provisional 10 crowns per point. tests/test_campaign_save.py and test_encounter.py cover migration, sale preserving warrant, wrong jurisdiction, insufficient funds, stale amount and reload after payment. 73 local and 68 isolated focused tests passed after correcting legacy migration order. Ruff and pip check passed. Inspected main.py with injected warrant at 800x450 including a contract deadline and payment. Full suite, hardware and WASM pending. Next connect live witnessed choices and faction consequences with previews. No playable theft source yet.

## 2026-12-26 - CAM-10 witnessed market theft

src/carrion/campaign/company.py and ui/town.py offer a provisional guild merchant encounter in Dunmere and Greyford. Inspect before choosing. Taking one herb changes real stock, town standing, local heat and guild reputation. tests/test_campaign_save.py checks preview, transfer, sale, reload, payment and stale replay. 74 focused local and 69 isolated tests passed. Ruff passed after import sorting and targeted retest, pip check passed. Inspected main.py at 800x450 through theft and local payment. Full suite, physical display and WASM pending. Next shared histories. Pursuit and permits remain open.

## 2026-12-26 - CAM-11 first shared treatment and personal favor

src/carrion/campaign/{company,snapshot}.py and ui/town.py record first completed treatment per patient and medic pair in schema 13. The patient can return one bandage for a provisional loyalty point once. tests/test_campaign_save.py and test_encounter.py cover replay, legacy defaults and interrupted versus continuous watch timing. Fixed the initial timestamp mismatch by recording watch boundaries. 75 focused local and 70 isolated tests passed, Ruff and pip check passed. Inspected main.py roster favor and result at 800x450 with seeded memory. Full suite, hardware and WASM pending. Next connect rescues and unpaid wages to relationships. Permanent death and succession remain undecided.

## 2026-12-26 - CAM-11 rescue and payroll memories

src/carrion/campaign/{company,encounter,snapshot}.py and ui/town.py save the first victory rescue per pair (first survivor helps fallen allies, excluding lost soldiers) and first missed payroll per hire in schema 14. Loyalty gains one per rescue pair and loses one while pay remains outstanding. Returning a medic favor can be undone if pack space allows. tests/test_campaign_save.py and test_encounter.py check repeated loads, settlement and undo without duplication. 76 focused local and 71 isolated tests passed, Ruff and pip check passed. Inspected seeded main.py roster rescue and favor undo at 800x450. Full suite, physical display and WASM pending. Next CAM-12 settlement identity. Permits, pursuit, richer rivalries and gated succession remain open.

## 2026-12-26 - CAM-12 settlement identity and control

src/carrion/campaign/{company,snapshot}.py and ui/town.py save control revisions separately from stable town IDs in schema 15. tests/test_campaign_save.py and test_encounter.py cover migration, scripted Greyford transfer mid-delivery, stale takeover rejection, inventory and party preservation, supplies and one payment from the new authority after reload. 77 focused local and 72 isolated tests passed, Ruff and pip check passed. Inspected scripted Greyford and contract screens through main.py at 800x450. Full suite, hardware and WASM pending. Next rival road activity, reports and live changes of control. No autonomous occupation or resident simulation yet. CAM-10 permits and pursuit remain queued.

## 2026-12-26 - CAM-12 autonomous Greyford siege

src/carrion/campaign/{company,snapshot}.py and ui/town.py run one provisional rival campaign from hour 222 with a day of road disruption and two days of occupation. Schema 16 defers it on older saves. tests/test_campaign_save.py and test_encounter.py verify hourly reloads during takeover, one parcel payment, continued provisioning and return to Dunmere, delayed linen delivery and restored council. 78 focused local and 73 isolated tests passed, Ruff and pip check passed. Inspected main.py at 800x450 with accelerated time. No separate Greyford resident roster exists to verify. Full suite, hardware and WASM pending. Next local permits and pursuit. Rival strategy and map heraldry remain open.

## 2026-12-26 - CAM-10 local passage and pursuit

src/carrion/campaign/{company,snapshot}.py and ui/{town,atlas}.py offer a provisional 3-crown local permit or a one-time 2h pursuit on departure per warrant. Only restitution removes heat. Schema 17 saves passage status. tests/test_campaign_save.py and test_encounter.py cover road and cross-country resumes, jurisdiction, permit replay and payment. 81 focused local and 76 isolated tests passed, Ruff and pip check passed. Fixed stale permit warning found at 800x450 and replayed main.py theft through payment. Full suite, physical display and WASM pending. Next standing discounts, resident persistence and rival reports on map. Death, succession and final art decisions deferred.

## 2026-12-26 - CAM-12 merchant records and player relief

src/carrion/campaign/{company,snapshot}.py and ui/{atlas,town}.py add schema 18 merchant IDs with trade counts, a provisional map pennant and a siege response. Net sales of two linen to Greyford before capture repel the rival and grant local and guild standing once. tests/test_campaign_save.py and test_encounter.py cover buyback, both outcomes, preservation and reload. 83 local and 78 isolated focused tests passed, Ruff and pip check passed. Moved the pennant clear of the wagon after main.py inspection at 800x450. Residents limited to two merchants. Next discounts and travel speed parity. Physical display, audio, full suite and WASM pending.

## 2026-12-26 - CAM-10 standing discounts and CAM-02 speed parity

src/carrion/campaign/company.py and ui/town.py offer one crown off with positive guild and local standing and no local warrant. tests/test_campaign_save.py checks stale quotes, same-stall loss, reload and one identical 1x/4x journey including Bridge Wolves at hour 17. 85 local and 80 isolated focused tests passed, Ruff and pip check passed. Inspected accelerated main.py discount at 800x450. Separately 24 local lifecycle, orders and combat audio tests passed with dummy drivers.

Reviewed CAM-01 through CAM-12, ROADMAP, docs/BATTLE_BASELINE and FUTURE_FEATURES. Further acceptance work includes CAM-02 concealment, CAM-03 return selection, CAM-04 hiring capacity, CAM-08 raids and CAM-11 relationships. A5 visible performance, pointer and listening checks, full suite and WASM remain open. Permanent death, succession and final art remain gated.

## 2026-12-26 - CAM-03 return selection

src/carrion/ui/town.py restores the selected product and building on Back. tests/test_town.py checks Herbs to Market to town to the same map state with no clock change or automatic re-entry. Kept confirmation defaults after the initial broad fix broke refusal navigation. 86 local and 81 isolated focused tests passed including refusal, Ruff and pip check passed. Inspected highlighted Market in main.py at 800x450. Next CAM-02 terrain visibility and CAM-04 recruitment limits. Full suite, physical device and browser runtime pending.

## 2026-12-26 - CAM-02 woodland sight and peak obstructions

src/carrion/campaign/{overland,bandits}.py share terrain centers with rendering/vale.py. Woodland and peaks screen patrol markers, alerts and scouting beyond provisional close contact. ui/atlas.py explains rejected peak or water orders. tests/test_atlas.py checks concealed Wolves, rejected crossing preserving orders and identical free-march contacts at 1x and 4x. 88 local and 83 isolated focused tests passed, Ruff and pip check passed. Compared hidden and visible Wolves in main.py at 800x450. No separate ranged patrol targeting exists. Cover uses approximate terrain clusters. Next recruitment capacity. Full suite, hardware and WASM pending.

## 2026-12-26 - CAM-04 final recruitment slot

src/carrion/campaign/company.py and ui/town.py use a provisional five-person roster including wounded and reserves. The inn removes hired IDs and displays remaining capacity. tests/test_town.py checks cancellation, full roster rejection, double-click and two reloads. 89 local and 84 isolated focused tests passed, Ruff and pip check passed. Inspected main.py inn before and after hiring Beric at 800x450. Two named candidates only, no rotating pool yet. Next inspect incomplete watch outcomes. Full suite, hardware and WASM pending.

## 2026-12-26 - CAM-08 watch supply forecast

src/carrion/campaign/company.py and ui/town.py project watch-start herbs, linen and bandages using an isolated first watch. tests/test_campaign_save.py checks preview purity, paused reload, no same-watch use of freshly crafted bandages and one second-watch treatment. 90 local and 85 isolated focused tests passed, Ruff and pip check passed. Inspected main.py second-watch screen at 800x450. Next assess field-camp danger and guard duties outside town shelter. Full suite, hardware and WASM pending.

## 2026-12-26 - CAM-08 halted field camp

src/carrion/campaign/bandits.py and ui/{atlas,town}.py offer T at a cross-country halt. Provisional hourly patrol checks interrupt an unguarded watch. Assigned guards conceal camp. Fight and Evade remain manual. Only completed watches spend supplies or treat injuries, with no free field recovery. Existing contact saves need no schema change. tests/test_campaign_save.py checks first and second watch raids, safe town, guard protection, evasion, reload and one battle payout. 93 local and 88 isolated focused tests passed, Ruff and pip check passed. Inspected accelerated main.py warning and encounter at 800x450. Next audit saved travel and interruption boundaries. Physical display, full suite and WASM pending.

## 2026-12-26 - CAM-01 save after evasion

Reproduced desktop Continue restoring the Bridge Wolves after evading a field raid. src/carrion/ui/atlas.py now checkpoints after Evade. tests/test_campaign_save.py loads the raid, evades through dawn and resumes twice with 86 crowns, 35 rations, 11 movement ticks and no active encounter. 94 local and 89 isolated focused tests passed, Ruff and pip check passed. No UI layout change. Next verify field interruptions through browser persistence. Full suite, physical device and WASM remain open.

## 2026-12-26 - CAM-01 browser interruption recovery

Reviewed local browser slot and transfer code in main.py, ui/{atlas,web_slot}, campaign/browser_save and tools/{campaign_store.js,build_web.py}. A resumes the last autosave with confirmation. S/L quicksave and I/O portable transfer remain separate. tests/test_browser_save.py and test_web.py cover the staged Python entry point, double recovery, evasion through payroll and manual slot isolation. 97 local and 97 isolated focused tests passed, Ruff, pip check and Node syntax passed. tests/web_quickslot.html passed in isolated loopback Edge. Inspected simulated browser controls and resume at 800x450. No local CDN WASM runtime available, existing dist archive untouched. Full suite and hardware remain pending. Next hidden enemy and battle lifecycle audit.

## 2026-12-26 - UX-01 hidden 6v8 battle information

tests/test_lifecycle.py compares standard and tactical six-versus-eight fixtures after relocating and renaming a hidden enemy. No targeting, preview, frame, AI choice, message or journal differences in either case. 58 local and 58 isolated focused tests passed including lifecycle, controls, awareness, orders, skirmish and audio. Ruff and pip check passed. Next isolate drawing, scaling and presentation timings. Physical input, live audio and full-suite review pending.

## 2026-12-26 - UX-01 6v8 performance and eligibility

src/carrion/combat/skirmish.py checks a single enemy for attack eligibility. tests/test_lifecycle.py reconciles against full visibility on both sides. tools/simulation/profile_frames.py separates update, drawing, scaling and flip. docs/BATTLE_BASELINE.md records hidden 1080p runs of 1200 frames per phase per ruleset. 106 local and 106 isolated tests passed, Ruff and pip check passed. Peak phase p95 was 10.08 ms with dummy audio. Live performance, physical controls, full suite and WASM remain unverified. Next release fixtures and launch guidance.

## 2026-12-26 - Desktop release fixture and campaign save guide

Ran main.run in isolated SDL dummy subprocesses at 800x450 and 1280x720. Scaled clicks from title through squad counters, map and deployment produced six allies, eight opponents and no delegated fighters. Inspected both frames. Checked launcher contents and version caption. Updated browser recovery keys and deployment guidance. Release and battle selection passed 61 tests locally and 61 in the review copy. Ruff and pip check passed. Physical display, audio and clean installed launch remain open. Next check market basket acceptance.

## 2026-12-26 - CAM-06 multi-item market checkout

Market > Trade several goods opens a buy or sell basket at town and road stalls. Click or Right adds, right-click or Left removes, Back discards. The projected balance and load use the same validation as confirmation. Tested cancellation, stale balance rejection, double confirmation, snapshot round trip and loss on immediate resale at both markets. Existing stock, merchant, pack and price rejection cases passed. Inspected 800x450 market and purchase frames. Campaign selection 98 passed locally and 98 in the review copy. Ruff and pip check passed. Next audit contract journal acceptance and deadlines.

## 2026-12-26 - CAM-07 overnight cutoff and journal

Dunmere previews the exact delivery day and hour before accepting. The active journal identifies the final hour. Bounty road and fee text now read the target patrol. Tested acceptance at 21:00, arrival and reload at 05:00 versus 06:00 next day, repeated turn-in and two further reloads. Only the on-time branch paid once. Inspected contract and journal at 800x450. Campaign selection 100 passed locally and 100 in review. Ruff and pip check passed. Live prisoner alternative still needs a capture outcome. Next independent check is camp cost preview across dawn.

## 2026-12-26 - CAM-08 field camp preview at first interruption

Field camp distinguishes supplies required to start from meals used before the first unguarded raid. Wages, duration and parcel warnings use the predicted stop hour. Verified a 05:00 raid and guarded 06:00 dawn with a cook, including no preview mutations and displayed costs equal to actual spending. Inspected both at 800x450. Campaign selection 102 passed locally and 102 in review. Ruff and pip check passed. Next check long-run regional stock conservation and recovery.

## 2026-12-26 - CAM-09 seeded active market conservation

Seeds 3, 17 and 41 ran 30 dawn cycles of Dunmere-Greyford trade, road delays, shipment interception, repeated event rejection and provisioning. Checked cash, physical inventory, manifests and company trade counters each day. Daily snapshot reload matched uninterrupted execution. Both shortages cleared after eight quiet days. Campaign selection 105 passed in each copy. Ruff and pip check passed. This fixture drives the market and travel model. Full regional food production remains outside the two goods simulated. Next audit legal passage and local standing under saved jurisdiction changes.

## 2026-12-26 - CAM-10 local passage across changes of ruler

Greyford warrant view names the authority, passage status, remaining balance and standing after payment. Theft shows both standing changes. Tested permits and pursuit through rival occupation and council restoration with SQLite saves at both transitions. No duplicate cost or delay. Local restitution preserved Dunmere heat and guild reputation and restored eligible pricing. Inspected at 1280x720 and 800x450. Campaign and desktop launch selection 110 passed locally and 110 in the review copy. Ruff and pip check passed. Next check CAM-11 personal history under repeated care and roster changes.

## 2026-12-26 - CAM-11 shared history and reserve favors

Company > soldier > Shared history and favors now lists each helper separately, with care time, rescue record, missed pay and individual reversible favors. Reproduced an open visit retaining the old roster during direct restore and cleared the visit when loading. Three treatments by two medics created two memories. Repeated loads preserved the reserve ID, loyalty, one-time repayment and independent undo for the second medic. Inspected at 1280x720 and 800x450. Campaign and desktop selection 111 passed locally and 111 in review. Ruff and pip check passed. Next audit occupation reports and supply timing. Death and succession remain open decisions.

## 2026-12-26 - CAM-12 Greyford road report

Journal > Greyford road report shows authority, linen stock and shortage, relief needs and timing, and both supply lanes. Verified pause and reload across siege, occupation, council restoration and noon delivery. The two delayed units arrived at dawn, then a distinct three-unit dispatch arrived at noon. Inspected 800x450 and 1280x720. Campaign and desktop launch selection passed 112 in each copy. Ruff and pip check passed. Next check scaled controls beyond deployment in normal battle.

## 2026-12-26 - UX-01 scaled controls after deployment

Normal main.run 6v8 at 800x450 and 1280x720 now exercises mouse down and release, pause, 1x/2x/4x cycle, details, action tray paging and movement selection with right-click cancellation. V and D stayed manual. No battle command issued during inspection. 109 focused tests passed locally and 109 in review. Ruff and pip check passed. SDL dummy results do not sign off live input or audio. Next audit both pursuit outcomes and restart effects.

## 2026-12-26 - UX-01 full pursuit lifecycle

Seed 1 Greenfields 6v8 reached the pursuit choice in standard and tactical rules using only the dedicated test harness. Both decisions passed with the modal holding state, no extra hit on release, replay parity for all hits and reports, and fresh restart without flight flags, delegation or pending audio. Battle selection 113 passed locally and 113 in review. Ruff and pip check passed. Live input and audio remain open. Next independent gap is numbered town navigation and return focus.

## 2026-12-26 - CAM-03 numbered service navigation

Number keys open town services only. Repeated digits do not confirm purchases or decisions. Escape restores service, item, roster and duty focus. Fixed a refusal-cancellation regression by retaining the default confirmation return behavior. Checked every listed service at all six towns, no elapsed time, unchanged snapshots and no re-entry. Inspected at 1280x720 and 800x450. Campaign and desktop selection 113 passed in each copy. Ruff and pip check passed. Next audit CAM-04 recruit comparisons.

## 2026-12-26 - CAM-04 recruit comparisons and pay forecast

Use Left and Right or the comparison button at the Black Reed to inspect current equipment, role, recovery, loyalty and daily wage against a candidate. The offer shows the next payroll, remaining funds and shield restriction, with an equipment shortcut after hire. Compared Beric with recovering reserve Ines and confirmed the 24 crown charge once, 10 due, 56 projected balance. Inspected at 1280x720 and 800x450. Campaign and desktop selection 114 passed in each copy. Ruff and pip check passed. No new traits or art assigned. Next check two-handed swaps and shield ownership previews.

## 2026-12-26 - CAM-05 equipment swap preview

Equipment rows simulate the operation on a separate ownership table. Preview names the recipient and warns when either soldier must stow a shield. Verified both directions, already equipped, blocked shield, stash and no snapshot change while browsing. Inspected at 800x450 and 1280x720. Campaign and desktop launch selection 115 passed locally and 115 in review. Ruff and pip check passed. Next audit food trading against the single ration counter and the existing provision action.

## 2026-12-26 - CAM-06 finite ration bundles and schema 19

Added separate finite merchant food stores at both stalls and the travelling trader. The party uses only Journey.food. Provisional six-ration bundle costs four and sells for two. Checked stale quotes, storage bounds, both purses, no same-shop or immediate provision profit, legacy migration and desktop to Python browser to desktop recovery. Inspected at 1280x720 and 800x450. Campaign and desktop selection 119 passed locally and 119 in review. Ruff and pip check passed. No packaged WASM claim. Next review availability and restocking without duplicating the provision action.

## 2026-12-26 - CAM-09 dawn food supply

Each town adds one bundle at dawn up to six, preserving surplus sold by players. Road traders retain their own stocks. An empty Dunmere store replenished once across repeated loads and matched elapsed versus hourly advancement through 30 days. No free company food or cash. Inspected the restock notice at 800x450 and 1280x720. Campaign and desktop selection 120 passed in each copy. Ruff and pip check passed. Next inspect Greyford wagon escort dependencies and existing encounter hooks.

## 2026-12-26 - CAM-07 Charcoal for the Wall and schema 20

Greyford offers an escort on the direct Highwatch road. The journal and encounter preview distinguish provisional intact delivery (30) from recovered cargo (15). Verified victory, defeat, draw, withdrawal and evasion via saved contact and deterministic result fixtures. Repeated report application and browser bridge reloads paid once. Refusal, abandonment, cancellation, no shortcut and missing-arrival rejection passed. Inspected at 1280x720 and 800x450. Campaign and desktop selection 127 passed in both copies. Ruff and pip check passed. Manual combat retained. Next verify the escort through the complete desktop game loop and revisit remaining contract dependencies.

## 2026-12-26 - SAVE-01 checkpoint contract decisions at the gameplay entry point

Reproduced Continue reverting an escort payment to the earlier arrival. Atlas now checkpoints new contract events immediately. In main.run at 800x450 and 1280x720, travelled from Dunmere, accepted at Greyford, evaded the Hill Crows, resumed at hour 21, collected 15 at Highwatch and resumed with 135 crowns and the same receipt. Synthetic keyboard and elapsed time, isolated saves, no forced result. Browser bridge verified delivery payment, repeated restore and no rotation on browsing. Campaign and desktop selection 129 passed locally and 129 in review. Ruff and pip check passed. Next audit save boundaries for town equipment and trade.

## 2026-12-26 - SAVE-01 committed town transactions and visible storage warnings

Automatic saves now follow committed visit changes including hiring, market transactions, equipment swaps and completed rest. Compared snapshots on activation only. Verified desktop Continue after each change, stable rotation while browsing, and browser auto recovery after trade. Simulated storage failure on desktop and browser preserved the purchase in memory and warned on the active screen. 130 campaign and launch tests passed in each copy before adding both error cases. Then all eight browser-save tests passed in both copies. Ruff and pip check passed. Next inspect the remaining campaign menu and save-on-exit requirements.

## 2026-12-26 - SAVE-01 desktop pause menu and exit recovery

M opens the desktop map menu. Esc prompts when the current snapshot differs from the last save. Resume, F6, Save and leave and Leave without saving preserve the quickslot. Simulated disk-full failure stayed on the journey with a visible error. Verified exact road progress after retry. Main loop saved and resumed a changed routing preference after escort payment at both 800x450 and 1280x720. Inspected both sizes. Campaign and launch selection 133 passed locally and 133 in review. Ruff and pip check passed. Next check browser exit parity and error recovery.

## 2026-12-26 - SAVE-01 browser exit parity

Browser Save and leave waits for storage acknowledgement. A simulated quota failure kept the paused journey visible and retry returned to title. Cancelling quickload preserved progress. Checked the staged Python entry point with simulated browser storage and inspected 800x450 and 1280x720 renders. 133 focused tests passed in each working and isolated copy, Ruff and pip check passed. Packaged WASM remains unverified without the runtime. Next check desktop title slot selection.

## 2026-12-26 - SAVE-01 desktop title load

F6 or the Load target opens a load-only slot picker. Continue still selects the latest save. Verified keyboard and mouse write attempts leave named revision unchanged, cancellation and confirmed entry-point load restore the paid escort journey. Inspected title and picker at 800x450. 134 focused tests passed per working and isolated copy, Ruff and pip check passed. Next audit remaining recovery scenarios and battle baseline.

## 2026-12-26 - SAVE-01 quicksave recovery in desktop picker

The picker now lists the Blackwater quicksave even when it is the only slot. A damaged latest revision between preview and confirmation rejected the stale choice. A second confirmation recovered the previous revision without replacing a same-named manual slot. Inspected the recovery notice at 800x450. 135 focused tests passed in each copy including desktop entry and web staging, Ruff and pip check passed. Next review crowded battle scenes.

## 2026-12-27 - MAP-02 fence projection recovery

Recovered the interrupted renderer change. Flat-board fence endpoints match the two shared corners for all six directions on odd and even rows, including reversed endpoints. Inspected synthetic Merchant's Road seed 3 manual 6v8 frames at 800x450 and 1280x720. 139 focused tests passed in both working and isolated copies, including the desktop loop. Ruff and pip check passed. Next verify the separate village crowd and four-Archer interception fixtures. Physical input and audio remain open.

## 2026-12-27 - UX-01 and MAP-02 village replay checks

Seed 3 mixed tactics 6v8 at round six, command count 119. Synthetic scaled input at 800x450 and 1280x720 distinguished Varro (45%) from blocked Kest. Right-click preserved AP, stamina, RNG and commands. Terrain issued nothing and an aimed click fired once. Inspected both sizes. Separately the historical 4v4 default Archer interception did not reproduce. Spectator harness at 1x, 2x and 4x gave identical logs and commands with Varro firing twice at Hilda in round four. Controlled wreck coverage still passes. No combat tuning. 140 focused checks passed per working and isolated copy including desktop launch loop, Ruff and pip check passed. Next check the remaining live fixture and release gaps. No physical input, live audio, visible 1080p or clean installed build claimed.

## 2026-12-27 - MAP-02 current broken-cart replay

Four default Archers per side on Crow's End Village. Seed 19 intercepts Hilda versus Kest in round three in desktop tactics (Long Shot, 86 vs 70%) and round six in standard simulation (Bow, 37 vs 17%). Confirmed feedback timing at contact, no HP loss and equal traces at 1x, 2x and 4x. Inspected synthetic frames at both target sizes. Seed 3 historical mismatch confirmed in both modes. 143 focused tests passed per copy including the desktop loop, Ruff and pip check passed. Next exercise the exact test-harness menu route.

## 2026-12-27 - UX-01 desktop harness cart route

The main.py loop with the dedicated test flag accepted synthetic title, squad editor, village selection, B 19 Enter, V and 4x controls. At both 800x450 and 1280x720 the round-three wreck impact showed COVER and named Kest. Normal entry fixture still rejects automation. 145 focused tests passed in each working and isolated copy, Ruff and pip check passed. Images under build/cartreview800 and build/cartreview1280 are local test output. Physical device, visible 1080p and installed release checks remain outstanding.

## 2026-12-27 - UX-01 pursuit report reconciliation

Seed 1 Greenfields 6v8 with duplicate names. Both pursuit choices in both modes matched fatal hit records, logged losses, roster IDs, HP, damage, kills and displayed side totals. Inspected tactics report at 800x450 for release and 1280x720 for pursuit. Five allies survived and one fell. Five enemies fell and three were lost, explicitly released or routed off map. 145 focused tests passed per working and isolated copy, Ruff and pip check passed. Remaining release evidence includes live hardware, clean installation and full-suite review.

## 2026-12-27 - UX-01 tracked source export

Archived f6e6ae19477aa806bba5f93aaba52607640a95bc into build/source-f6e6ae194. Verified imports inside the extracted tree. 266 distinct focused tests passed (66 + 125 + 75) with Ruff clean. Seed 19 contact frames matched the working copy byte for byte at both play sizes. Selection and version details in plans/UX-01.md. Existing Python environment only. Clean installation, physical devices, packaged WASM, visible 1080p and full-suite review remain open.

## 2026-12-27 - UX-01 fresh Windows source installation

Verified f6e6ae194 from its archive in a new venv under build/source-f6e6ae194/install using Python 3.12.14 directly (py unavailable). pygame-ce 2.5.9. Main campaign entry worked before dev extras. 279 distinct focused tests passed after dev extras, plus Ruff and pip check. Exact groups in plans/UX-01.md. Synthetic SDL only. Physical input, visible 1080p, audio hardware, packaged WASM and full-suite review remain outstanding.

## 2026-12-27 - CAM-02 regional sighting memory / SAVE-01 schema 21

Road and free travel record only visible patrols at simulation steps. Regional hollow markers use historical patrol ticks and expire after a provisional 24 hours. No combat action added. Fixed a banner overlap at Greyford. Checked v20 fixture migration, desktop and browser bridge recovery, invalid tick and ID rejection, woodland concealment, victory removal, expiry, zoom and 1x/4x free march parity. Inspected 800x450 and 1280x720 renders. 138 focused tests passed per working and isolated copy including desktop and staged browser loops. Ruff and pip check passed. The fresh install evidence above predates schema 21. Next check route discovery and overview behavior.

## 2026-12-27 - CAM-02 travelled ground / SAVE-01 schema 22

Regional haze now distinguishes travelled corridors while town labels and route planning remain usable. Sightings dim with age. A version 21 fixture retained sighting times and began with empty travel history. Checked 1x/4x road parity, browser bridge and desktop round trips, malformed cells, and concealment even with the entire grid travelled. Inspected both play sizes. 139 focused tests passed per copy including desktop and staged browser loops, Ruff and pip check passed. Next verify the latest schema from a clean archive. No changes to actual patrol vision or battle rules.

## 2026-12-27 - CAM-04 recruit skill comparison and schema 22 export check

The fresh archive of 9d8a5717d passed 281 distinct focused tests and Ruff under the prior clean environment (Python 3.12.14, pygame-ce 2.5.9). Verified imports in that tree. Separately, recruit comparison now shows equipped skill, range, AP, two-hand restrictions and exact payday. Checked Beric against recovering reserve Ines and the founding swordsman before hiring and opening equipment. Reviewed 800x450 and 1280x720. 139 focused tests passed per copy after the UI change, Ruff and pip check passed. Optional local concept art remains outside the checkpoint. Next audit remaining merchant quote acceptance and display.

## 2026-12-27 - CAM-06 departed merchant recovery

Forced a clock change during road trade and reproduced a Market unavailable exception on confirmation. An expired visit now exits safely to the paused map. Ration previews use the selected quote. Tested single goods, basket and ration screens with unchanged campaign bytes after rejection. Normal visits still pause travel. Inspected 800x450 and 1280x720. 140 focused tests passed per working and isolated copy, Ruff and pip check passed. Next audit remaining campaign content against current contract conditions.

## 2026-12-27 - CAM-07 bounty search road

Accept The Red Sash in Eastbank to mark its public patrol road with dashes on the regional map. The journal explains the search and fee. Verified the active marker survives restore, disappears on abandonment and produces identical frames when a hidden patrol moves elsewhere. Adjusted the visible patrol badge to preserve town labels. Inspected both play sizes. 141 focused tests passed per copy including the desktop and browser entry loops. Ruff and pip check passed. Remaining dependencies include custody outcomes and the rescue contract.

## 2026-12-27 - CAM-05 and CAM-07 battle report validation

Reproduced a contradictory victory with no surviving ally. Campaign settlement now verifies the deployed sides and callsigns against slot IDs, outcome and HP consistency, round bounds and winning side before any state changes. Invalid reports left the snapshot unchanged. A genuine turn-limit draw still settles once. 174 focused campaign and battle checks passed per working and isolated copy including desktop and staged web loops, Ruff and pip check passed. Next distinguish the named Red Sash objective from the general patrol reward.

## 2026-12-27 - CAM-07 named Red Sash report / SAVE-01 schema 23

Rust, the existing first Sash fighter, is the provisional named target. Victory retains the single 35-crown patrol fee. Accepted jobs record fallen, escaped or explicitly released without inferring captivity. The v22 paid fixture migrates with an unknown outcome. Verified repeated load and replay, invalid target event rejection and two journal render sizes. 147 focused tests passed in each copy including desktop and staged web entry, Ruff and pip check passed. Live prisoner and employer information still need an actual custody source. No permanent death rule introduced.

## 2026-12-27 - CAM-07 The Empty Ferry / SAVE-01 schema 24

Eastbank rescue, Saltwick extraction after clearing the Sashes or confirmed ransom, one return receipt and a restored one-way Greyford crossing. Provisional 12 ransom, 20 return, 14 fare and six hours/rations. Tested refusal, abandonment, cancellation, duplicate input, browser recovery, v23 migration, corrupt duplicate events, warrants, insufficient supplies and dawn payroll across repeated SQLite loads. Synthetic Atlas input used staged town positions. Inspected 800x450 journal and offer and 1280x720 crossing. 150 focused tests passed in checkout and review copy including desktop loop, Ruff and pip check passed. Previous 6c57d004c archive passed 289 focused tests. Next verify ferry auto-checkpoints via desktop Continue, then False Weights. Physical controls, live audio, visible 1080p, standalone release, WASM and blanket suite remain open.

## 2026-12-27 - SAVE-01 desktop ferry recovery

From a staged Eastbank return after ransom, synthetic SDL keys in main.run collected the fee and crossed to Greyford. Title Continue restored 128 crowns at Eastbank and then 114 crowns, hour 14 and 30 rations at Greyford. Compared each displayed campaign snapshot to the latest SQLite record without manual saves. Both 800x450 and 1280x720 passed. All nine release tests passed separately in checkout and review copy, Ruff and pip check clean. Road journey to Saltwick and hardware input were outside this fixture. Next CAM-07 investigation leads.

## 2026-12-27 - CAM-07 False Weights / SAVE-01 schema 25

Greyford slot 2 offers the two-ledger investigation after delivery or via a delayed rumour after closing unpaid. Provisional day two minimum and 24 hours from acceptance. Exposure records a town hall lead. A confirmed bribe gives 16 crowns and costs one local standing with a fence lead. Tested four paths, migration from v24, interrupted reading, missing evidence, cancellation, duplicate confirmation and repeat SQLite loads. Fixed a regression where a second delivery click intercepted the first journey market sequence. Original journey test unchanged. Synthetic UI reviewed at 800x450 and 1280x720. 156 focused checks passed per checkout and review copy, including desktop loops. Ruff and pip check clean. Next implement Two Banks, One Ford and Silk Under Salt. Neither lead yet starts its follow-up quest.

## 2026-12-28 - SAVE-01 private packaged browser recovery

Built archived d68d145 schema 25 via tools/build_web.py and Pygbag 0.9.3. Served only on 127.0.0.1 in isolated headless Chrome. Synthetic C and S/Y saved 120 crowns, hiring Ines left 90. After refresh and browser leave confirmation, C then A/Y resumed 90 paused. O/Y downloaded 2691 bytes. L/Y separately restored 120. On fresh browser launch I/Y plus the campaign file chooser imported that JSON at 90 paused with an explicit save prompt. Local evidence build/source-d68d145ca/tree/dist/{hired,auto,loaded,restored}.png. Stopped server. No deployment or physical input. Upcoming schema 26 requires separate coverage. Earlier archive pytest run interrupted without a result.

## 2026-12-28 - CAM-07 Two Banks, One Ford and Silk Under Salt / SAVE-01 schema 26

Campaign contracts, company, snapshot and Atlas/town UI now follow the saved Greyford case. Same v25 evidence fixture branches exclusively to town hall or fence. Reopened before contact, after acceptance and twice after settlement. Guild favour gives +1 guild reputation and six back from each bridge toll. A six-crown truce refunds the full toll for 24 hours. Full toll due up front. Silk uses one slot. Travelled via Bridge Wolves evasion to Eastbank customs. Confession adds no heat. Smuggling pays 22, costs one standing and adds one heat. Numbers provisional. Tests cover delayed rumour, capacity, insufficient funds, duplicate confirmations, invalid branches, expiry and ordinary travel and trade. Reviewed synthetic 800x450 and 1280x720 screens. 303 focused tests passed in each of checkout and review tree, Ruff and pip check clean. Next desktop title Continue on both contact routes. Packaged schema 26, hardware and blanket suite unverified.

## 2026-12-28 - CAM-07 / SAVE-01 contact recovery on both entry points

tests/test_release.py drives main.run from a shared migrated v25 fixture. Title Continue before contact and after acceptance matched SQLite in both decisions at 800x450 and 1280x720. All 13 release tests passed in each tree. Ruff and pip check clean. Built 8b4aac967 via tools/build_web.py and Pygbag 0.9.3, served only on loopback in isolated headless Chrome. Imported v25 through the file chooser twice. Both evidence frames were identical. Quicksave and load returned byte-identical accepted screens per branch at 144 and 160 crowns respectively. Local images build/source-8b4aac967/tree/dist/{accepted,reload}{ford,silk}.png. Server stopped. Synthetic input only. Next journal objectives and abandonment costs for both contacts.

## 2026-12-28 - CAM-07 contact journal and return / SAVE-01 schema 27

Town and journal show issuer, objective, no deadline and current settlement including truce time. Provisional confirmed abandonment at Greyford closes the job without pay or penalty, preserving the earlier case. Company, contract and snapshot tests start from v25 evidence and v26 hidden cargo. Checked cancellation, wrong town, one freed slot, repeated restore, no second acceptance and invalid downgrade. Reviewed journal, confirmation and closed job at synthetic 800x450. Both checkout and review passed 167 focused tests including 13 desktop release fixtures. Ruff and pip check clean. Packaged browser evidence remains on schema 26. Next exploration contract Ash Beneath the Pines.

## 2026-12-28 - CAM-07 Ash Beneath the Pines / SAVE-01 schema 28

Provisional Ashmill survey with gold search ring at existing pines. Campaign contracts/company/snapshot and Atlas/town journal track an off-road discovery and single route sale (18 crowns) or disclosure (+1 standing). From v27 Ashmill, synthetic map orders at 1x and 4x met the Ash Hounds, evaded and found the ruins. SQLite discovery autosave resumed mid-march to byte-identical arrival, then returned at 19:00 with 28 rations. Confirmed each outcome once, rejected missing evidence, reviewed map, journal and return at 800x450. 313 focused tests per tree passed, including 13 desktop release tests. Ruff and pip check clean. The survey used Atlas controls, no physical input. Next The Third Bell at Saltwick. No new artwork or deployment.

## 2026-12-28 - CAM-07 The Third Bell / SAVE-01 schema 29

Voluntary Saltwick defence uses the existing two watches, no automatic combat or change to peaceful rest. Campaign company/contracts/snapshot and town controls support holding with guards on both shifts or escorting residents to Ashmill for four extra rations. Provisional 26 crowns and one local standing. Tests start from v28 with Ines. Interrupted second watch reload, early exit, missing guard and low food, dawn payroll and repeat settlement passed. Evasion on the Salt Knives road reached Ashmill before, exactly at and after dawn. Expiry fixed to dawn plus one regardless of elapsed step. Inspected 800x450 guard preview, interruption, evacuation and arrival screens. 320 focused tests passed in each tree including 13 desktop fixtures. Ruff and pip check clean. Packaged browser last checked at schema 26. Next A Ring in the Mud.

## 2026-12-28 - CAM-07 A Ring in the Mud / SAVE-01 schema 30

Campaign company/contracts/snapshot and town UI now support a provisional Highwatch request, Eastbank quay recovery and a choice of 20 crowns or one Highwatch standing. Filing evidence leaves guilt and succession unresolved. Tests from v29 travelled both road legs, cancelled then confirmed each handover, rejected missing evidence and repeated settlement, and checked full and final pack slots with hidden silk. Tightened crowded menus and matched pointer to numeric shortcut 7. Inspected 800x450 warrant, customs and recovery together and the evidence confirmation. 323 focused checks passed per tree, Ruff and pip check clean. Next audit Greyford siege grain against existing finite food stores. Physical and blanket-suite gates remain.

## 2026-12-28 - CAM-07 / CAM-09 Grain Through the Lines, SAVE-01 schema 31

Campaign contracts, company, snapshot and town UI support Dunmere relief during the Greyford siege. Provisional one grain bundle uses six company rations. Giving adds one local bundle and standing. Occupiers can instead pay 12 from local cash for a separate reserved bundle, costing one standing. v30 migration, six hourly reloads through capture, stale terms, full stock, insufficient funds, cancellation, normal and early relief expiry, repeat settlement and corrupted bundle count tested. Cash and food conserved, no linen credit. Inspected synthetic 800x450 sale preview. Both trees passed 326 focused tests. Ruff and pip check clean. Next direct journal navigation for newer reports.

## 2026-12-28 - CAM-07 / UX-01 direct campaign reports

src/carrion/ui/town.py adds a nine-entry journal index with numbered shortcuts and pointer targets. Existing arrow and Enter paths remain. tests/test_town.py exercises both paths for all entries during active travel and checks unchanged encoded state and paused exit. Inspected 800x450 grain and siege reports. 185 focused checks passed in each tree, Ruff and pip check clean. Next packaged browser migration and end-to-end relief check on schema 31.

## 2026-12-28 - SAVE-01 / UX-01 schema 31 packaged recovery

Exported tracked 8df4f3b09 into build/source-8df4f3b09/tree. Python 3.12.14 and pygame-ce 2.5.9 imported that archive's main and carrion. Ruff and 327 focused tests passed. Built via tools/build_web.py and Pygbag 0.9.3. Private headless Chrome at 127.0.0.1 imported a real schema 25 browser export (90 crowns) and quicksaved. Imported schema 30 siege, accepted in Dunmere, crossed into occupied Greyford and sold grain. After page refresh A/Y restored the closed report with 132 crowns and 24 rations. J/9 matched byte for byte before and after refresh. L/Y restored the distinct 90-crown quicksave. Local dist/{migrated,grainpaid,ledger31,resumedledger,loaded31}.png. Server stopped. No deployment. Visible 1080p, physical input, live audio, standalone release and blanket suite remain open.
