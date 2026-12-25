# The Carrion Company — Future features and development notes

## Phase A and B planning update - 20 December 2026

**MAP-01 / MAP-02 visual trial.** [Original textured models](../assets/environment/models/README.md) are baked into the five named battlefield previews and battles. Roads follow existing connections. Peak and hill details reuse current rock and elevation rules. Review readability and foreground overlap across zoom levels before final art approval.

**UX-01 A4 implemented.** Reports, replay checks, restart isolation and saved battle shortcuts are available. [Automated results](BATTLE_BASELINE.md#a4-battle-lifecycle) cover standard and tactical cases. A5 live device checks and release approval remain open.

**UX-01 A1/A2 in development.** Auto and Advance now compare cover and attack retention. Protect checks firing lanes. [150 matched battles](BATTLE_BASELINE.md#a1-and-a2-comparison) improved partial cover selection but recorded 52 more deaths. The [A3 investigation](BATTLE_BASELINE.md#a3-stamina-and-casualties) identified sensitivity to allied firing lanes and attack retention. A3 adds melee stamina reserves, shorter scouting marches, a 21 STA Cleave trial and a response to zero-power spear exchanges. Validate other kits and delegated battles before balance sign-off.

[UX-01](../plans/UX-01.md) prioritises cover and defensive positioning before stamina tuning and release checks. [TAC-01](../plans/TAC-01.md) proposes frontal shield protection, coordinated spear reactions, cohesion, hostile break penalties, AI coordination and tactical playback. Compare 150 final tactical battles with the standard and pre-bonus controls. Keep F2 opt-in pending review. No numerical formation bonus has shipped.

## Current status - 19 December 2026

**Local v0.1.0-dev.** UX-01 has [150 baseline matches and 1080p timings](BATTLE_BASELINE.md). TAC-01 is an optional skirmish prototype. Use F2 before deployment to try facing, directional shields, flanks, overlapping Spearwalls and formation disruption. Release checks and tactical tuning remain open.

The [roadmap](../ROADMAP.md) tracks the v0.1 release checks. The [development queue](#development-queue) records ongoing work. The December 18 counts below describe the old duel only.

The [v0.0.7 source release](../plans/AI-01.md) passed 144 tests. The [v0.0.6 Tactical Awareness](../plans/BAT-02.md) build passed 133 tests, Ruff and dependency checks. All 100 seeded battles matched v0.0.5. See the [release checklist](../ROADMAP.md#v01-release-checklist) for outstanding checks. See [combat rules](COMBAT_RULES.md) for the provisional vision table and [architecture](ARCHITECTURE.md) for replay inputs.

The pre-menu audit passed 69 tests and Ruff. A separate headless 6v8 run across seeds 0-99 finished all matches with 15 allied wins, 85 enemy wins and no draws, caps, illegal actions or stalls. Live spectator and hardware checks remain open.

### UX-01 - In-battle pause menu, 19 December 2026

Implemented the full-screen Esc menu in both battle modes. Continue preserves the current battle, Settings edits session preferences, and Exit Game confirms desktop exit. Tested keyboard and mouse navigation, retained AP and selection, cancellation and confirmation. Persistent saves remain future work.

### UX-01 - Main menu, 19 December 2026

The raven title screen offers Skirmish, Field Manual, Settings and a quit confirmation. Mouse and keyboard controls share the same actions. Test returning from skirmish to the title, confirm session defaults and review the menus at 1280 x 720 and 800 x 450. Persistent preferences and campaign loading remain open.

### SIM-01 - Optional pursuit, 19 December 2026

Skirmishes offer victory or pursuit once every remaining enemy is routed and the closest opposing pair is at least four hexes apart. Tested the three/four boundary, mixed morale, replay and modal dismissal.

### SIM-01 - Routed exits, 19 December 2026

Skirmish fighters at 0-9 morale flee to a map edge and become Lost there. Verified all four boundaries, recovery before escape, trapped waits, empty exit occupancy, no kill credit and final-unit defeat. Campaign loss and equipment persistence remain open.

### Custom squads · 19 December 2026

BAT-01, BAT-02, MAP-01, AI-01 and UX-01 now support 1–8 soldiers per team, with 2v2 as the default. K opens the editor. Both sides have per-unit equipment and class selection. Six regular allied starts are preserved and the two optional reserves use a separate deterministic sample. IDs alternate until one side runs out, then the remaining fighters activate. Turn order scrolls and the report includes all units. Verified 1v1, 1v8, 8v1, 3v5, 6v8 and 8v8 with scripted battles. Roster persistence across editor sessions and large-team balance remain open. This supersedes the fixed team limits below.

**Earlier development snapshot  - 19 December 2026  - v0.0.2-dev**

- BAT-01 and BAT-02 now run in the separate K skirmish. IDs 0 and 2 fight IDs 1 and 3 in repeating numeric order, skipping deaths. The first side eliminated loses. Round 101 ends the match in a draw. The armoury captain is customizable, other slots are fixed. Tests cover command replay, death before activation, independent AP, cancellation and targeted skills.
- MAP-01 generates connected 20 by 16 terrain and 6/8 available starts, using two per side. Seeds 0-99 passed connectivity and repeatability checks. The fixed duel remains available.
- AI-01 supports individual delegation and spectator play. In 100 seeded swordsman-led matches, 56 allied and 44 enemy wins, zero draws, round caps, invalid commands or stalls. AI uses target, formation and distance heuristics. Manual squad orders remain open.
- SIM-01 adds logged morale, flags and automatic flight attempts. See [rules](COMBAT_RULES.md#morale-and-squad-turns). Stamina, surrender and campaign retreat remain open.
- UX-01 has speed, pause, synthesized cues, corpses and a damage/kill report. Detailed wound playback, gear recovery, terrain audio and real-device QA remain open. No release certification.
- Next checks are interactive playtesting at both sizes, a second editable ally and full 6v8 deployment. The earlier checklist and counts below describe the 18 December duel only.

## Historical baseline  - 18 December 2026

Use this document to decide what to build and to keep design questions beside the features they affect. The [roadmap](../ROADMAP.md) gives the sequence. The [project log](../log.md) records actual changes. Version targets and priorities below are proposals, with no committed dates.

## What is built and what is left

**The playable loop is choose equipment → fight one opponent → review the log → rematch.** You can fight a regular enemy or either boss. The original Blood and Mud goal is six allies against eight enemies. No roster, injuries, equipment or world events carry into another battle yet.

**Scope of this review** — Local Windows build checked against the supplied 17-section game design on 18 December 2026. All 38 automated tests passed. This is a local development snapshot, not a release certification. The counts below cover the 30 prototype checklist items in section 16. They do not measure total project completion or effort.

| Prototype area | Built | Partial | Open | Total |
|---|---:|---:|---:|---:|
| Graphics | 4 | 3 | 0 | 7 |
| Combat | 5 | 1 | 3 | 9 |
| Artificial intelligence | 1 | 0 | 6 | 7 |
| Interface | 4 | 1 | 2 | 7 |
| **Total** | **14** | **5** | **11** | **30** |

**Built** means the requested behaviour is available in the current duel. **Partial** means a named part is missing. **Open** means the player cannot use the feature yet. A test simulation, a design note or an empty package alone does not count as playable.

### Blood and Mud checklist

| Graphics | State | Evidence and remaining work |
|---|---|---|
| 1920 × 1080 target | Partial | The resizable window starts at 1152 × 648 and scales a 1280 × 720 canvas. Verify clarity, input and frame times at 1080p. REL-01 |
| Isometric hex battlefield | Built | Fixed projected 20 × 16 grid with 320 hexes, including 24 impassable rocks. |
| Animated pixel-art soldiers | Built | Original layered fighters, directional movement and distinct boss designs. |
| Camera movement and zoom | Built | Pan, scroll zoom, full-field view and refocus. |
| Blood and particles | Partial | Impact sparks and floating damage are visible. Blood spray, stains and persistent debris remain. UX-01 |
| Attack and death animations | Partial | [UX-01 animation audit](BATTLE_ANIMATIONS.md) covers weapon tracks, reactions and skirmish collapse. Duel and skirmish collapse now settle into the fallen pose. Live device approval remains open. |
| Grimdark interface | Built | Dark armoury, equipment previews, tactical HUD and action icons. |

| Combat | State | Evidence and remaining work |
|---|---|---|
| Six friendly mercenaries | Open | One player fighter. Add team rosters, deployment and control of six. BAT-01, BAT-02 |
| Eight enemy soldiers | Open | One opposing fighter. Add enemy deployment and eight independent activations. BAT-01, AI-01 |
| Procedurally generated terrain | Open | The map layout is fixed. Seeded decoration does not change traversable terrain. MAP-01 |
| Turn-based action system | Built | Player and opponent alternate. AP, guard, skill cooldowns and end turn work. |
| Movement and pathfinding | Built | Weighted shortest routes account for surface, elevation, occupants and rocks. |
| Melee and ranged combat | Built | Weapon reach, projectile attacks, hit rolls, armour penetration and blocks. |
| Health, stamina, armour and morale | Partial | HP, armour and shield durability work. Add stamina, exhaustion, morale checks and recovery. SIM-01 |
| Permanent casualties within battle | Built | Zero HP ends the duel. Restart creates fresh fighters. Squad casualty handling and campaign death remain separate work. |
| Victory and defeat | Built | Win, loss, round-limit draw and restart. |

| Artificial intelligence | State | Evidence and remaining work |
|---|---|---|
| Autonomous enemy | Built | Local AI evaluates routes, equipment, expected damage, guard and skills against one target. |
| Toggleable friendly AI | Open | Add delegation and return control at a decision boundary. AI-01 |
| Personality attributes | Open | Classes and boss passives exist. Add traits that change choices under identical conditions. MEM-01, AI-01 |
| Target prioritisation | Open | There is only one opponent. Score several visible targets and explain the choice. AI-01 |
| Flanking | Optional prototype | Directional damage, morale, shield checks and rear disruption are available with F2. TAC-01 |
| Retreat and panic | Open | Add morale thresholds, escape routes, surrender and outcomes. SIM-01 |
| AI versus AI spectator mode | Open | Tests can drive both sides. Add player-facing spectator controls and playback. AI-01, UX-01 |

| Interface | State | Evidence and remaining work |
|---|---|---|
| Character information panel | Built | Hover the fighter HUD to inspect equipment, protection and skill information. |
| Turn order display | Partial | Round and active side are shown. Add an upcoming activation queue and remove defeated actors. BAT-01, BAT-02 |
| Action bar | Built | Costs, hotkeys, availability, cooldowns and a sixth slot for Spearwall. |
| Combat log | Built | L opens a scrollable record of actions, hits, damage and conditions. |
| Movement and attack indicators | Built | Reachable hexes, route cost, threatened hexes, hit probability and damage previews. |
| Battle speed controls | Open | Add deliberate pause, normal and accelerated playback. UX-01 |
| Post-battle casualty report | Open | The result screen gives the outcome. Add names, wounds, deaths, lost gear and recoverable loot. UX-01 |

### Features already built beyond the original checklist

| System | Working in the local build | Remaining scope |
|---|---|---|
| Fighters and bosses | Peasant, swordsman, spearman, axeman and archer. Tithebreaker and Fen Warden are enemy-only bosses. F5 reloads the Warden preset in the armoury. | Persistent identities, training, backgrounds, ambitions and personality changes. |
| Weapons and gear | Short sword, sword, spear, axe, bow and mace. Six armour choices including unarmoured, wooden and iron shields, wear, penetration and slash, pierce and blunt resistance. | Pike, dagger, greatsword, warhammer and crossbow. Add location-specific protection, weapon durability, repairs and ammunition. |
| Weapon skills | Shield Bash, Feint, Long Thrust, Spearwall, Cleave, Crush and Long Shot. Shoot costs 4 AP at 40% accuracy. Long Shot costs 6 AP at 90%. | Dedicated shield splitting, mace stun, parry, dodge, riposte, formation bonuses and multi-target attacks. |
| Conditions | Bleeding, off-hand loss, stagger, guard, Spearwall and boss rage. Off-hand loss removes the shield and costs 2 AP each activation. | Stun, unconsciousness, treatment, timed effect icons, detailed injuries and persistence. See [status notes](STATUS_EFFECTS.md). |
| Terrain | Grass, woods, mud, water, ridges and rocks. Uphill entry costs double and downhill damage is multiplied by 1.5. | Separate elevation from terrain. Add sight, fog of war, friendly fire, cover and weather. |
| Animation | Idle, walk, turns, weapon swings, bow draw and release, shield bash, hit feedback, guard, equipment changes and fallen poses. | See UX-01 for the new reactions and movement. A separate unconscious gameplay state remains a proposal. Independent faces, hair, gloves, boots and accessories remain art work. |
| Environment | Ground shadows, arrow flight, impact sparks and fallen duel sprites. | Dynamic lighting and shadows, rain, fog, snow, dust, smoke, torches, banners, burning structures and persistent battlefield remains. |

### Full game delivery status

These rows use the version goals in section 15 of the supplied design. Some later systems have working pieces in the duel. Version numbers describe scope, not shipped releases.

| Target | State | What remains to reach the design goal |
|---|---|---|
| v0.1 · Tactical prototype | Partial | Complete the 16 partial or open checklist items above. Preserve the quick duel for regression testing. |
| v0.2 · Advanced AI | Partial | Add delegated, commander and spectator controls. Implement hold, cautious advance, shield wall, charge, escort, flank, leadership targeting, rescue, capture, withdrawal and last stands. Differentiate militia, bandits, professionals, knights, archers, mercenaries, cultists, wolves, undead and commanders. |
| v0.3 · Equipment, injuries and progression | Partial | Add experience, physical and mental attributes, body locations, permanent injuries, trauma, rehabilitation, death records and retirement into noncombat roles. |
| v0.4 · Company management | Open | Recruit, train and pay soldiers. Manage food, water, gold, medicine, ammunition, materials, horses, prisoners and gear. Add cooking, scouting, hunting, treatment, repair, gambling, drinking, worship, funerals and discipline. Model theft, desertion, infighting and mutiny. |
| v0.5 · Procedural world | Open | Generate regions, settlements, monasteries, ruins, roads, rivers, mountains and swamps. Add travel time, day and night, weather, seasons, caravans, bandit camps and monster territories. |
| v0.6 · Economy and contracts | Open | Add prices, shortages, negotiation and group-specific reputation. Start with escorts and bounties, then village defence, monster hunts, military service, sieges, rescue, bandit camps, rebellions, assassination, debt collection and exploration. |
| v0.7 · Memories and relationships | Open | Generate backgrounds, social attributes and evolving traits. Store friendships, family ties, rivalries, grief and grudges. Test the brothers scenario through refusal, desertion and a later encounter. |
| v0.8 · Politics and warfare | Open | Simulate kingdoms, noble houses, religious orders, cults, rival companies, wars, ownership changes, recruitment, plagues, refugees, poverty-driven banditry and village recovery. |
| v0.9 · Fortress | Open | Construct barracks, armoury, smithy, infirmary, training grounds, stables, granary, tavern, prison, chapel, towers, walls, cemetery, command hall and market. Add officers, sieges, territorial control, allegiance, trade and independent rule. |
| v1.0 · Sandbox campaign | Open | Join the full loop from recruitment and contracts through loot, burial, upkeep and expansion. Preserve the company after commander death. Test growth from 3–6 survivors toward 100+ soldiers before adopting final scale targets. |

### Technical evidence and gaps

- **Running** — Python and Pygame-ce power the offline Windows duel. [Game loop](../main.py), [rules](../src/carrion/combat/duel.py), [gear](../src/carrion/combat/gear.py), [AI](../src/carrion/ai/duelist.py), [animation](../src/carrion/animation/attacks.py) and [action bar](../src/carrion/ui/action_bar.py) are implemented. Movement uses Dijkstra-style weighted search. The [Warden preset](../data/fen_warden.json) is editable JSON.
- **Still needed** — Stable company IDs, SQLite saves and migrations, world generation, wider content definitions, squad planning, sound playback and a tested standalone Windows distribution. The current launcher uses a Python environment.
- **Evaluate when needed** — A*, influence maps, behaviour trees, NumPy, noise libraries, ModernGL and dedicated art tools are design options. Choose them against measured needs.
- **Verification** — Run the [setup and test commands](../README.md). Check presentation separately. Automated tests cover rules and animation behaviour but cannot establish visual quality, 1080p performance or campaign readiness.

### Historical recommendations for the original duel

1. **BAT-01 and BAT-02** — Complete a fixed two-versus-two battle with explicit actor IDs, target selection and visible turn order. Verify that a surviving ally continues after the first death.
2. **MAP-01 and AI-01** — Add seeded deployment and AI control for either side. Expand to six versus eight after the small battle works.
3. **UX-01** — Add speed controls, death transitions and the casualty report. Compare replay results at each speed.

The original prototype also requests stamina, personality, flanking and panic. The queue below currently schedules these across later milestones. Keep them open against v0.1 until implemented or explicitly deferred by a scope decision.

When changing a status, update its evidence, the counts above and [log.md](../log.md). See [combat rules](COMBAT_RULES.md) for live calculations.

## Development queue

The first skirmish is playable. Partial rows have working features and open acceptance checks. Later rows describe proposals. See [team roles](TEAM.md).

| ID | Feature | Status | Target | Depends on |
|---|---|---|---|---|
| BAT-01 | Multiple fighters and turn order | Verified in tests | First skirmish | Existing duel |
| BAT-02 | Selection, targeting and action bar | Playable, input review pending | First skirmish | BAT-01 |
| MAP-01 | Seeded battlefield and deployment | Verified across 100 seeds | First skirmish | Existing terrain |
| AI-01 | Enemy squads, delegated allies and spectator mode | Individual orders playable, live handoff review pending | v0.0.7 | BAT-01, BAT-02 |
| UX-01 | Battle playback and casualty report | Playable, [release validation](../plans/UX-01.md) in progress | v0.1.0 | BAT-01, BAT-02, AI-01 |
| TAC-01 | Facing, formations and reactions | [Tactics prototype](../plans/TAC-01.md) playable behind F2 | v0.2.0 | BAT-01, AI-01, UX-01 |
| MAP-02 | Independent elevation, sight and cover | [Partial cover](../plans/MAP-02.md) playable. Availability and balance under review | v0.0.5 | MAP-01, BAT-02 |
| SIM-01 | Stamina, morale and retreat | Stamina, Resolve, morale, routing and pursuit playable. Balance review pending | v0.0.4-dev / v0.1 review | BAT-01, AI-01 |
| FX-01 | Status effects and treatment | Later | v0.3 | Existing duel, BAT-02 for squad UI |
| GEAR-01 | Body locations, injuries and equipment | Later | v0.3 | FX-01, UX-01 |
| SAVE-01 | [Persistent company and saves](../plans/SAVE-01.md) | Planned | v0.3 | BAT-01, UX-01 |
| CAMP-01 | Recruitment, upkeep and camp | Later | v0.4 | GEAR-01, SAVE-01 |
| WORLD-01 | Travel and a changing region | Later | v0.5 | MAP-01, CAMP-01 |
| JOB-01 | Contracts, markets and reputation | Later | v0.6 | WORLD-01 |
| MEM-01 | Memories, loyalty and succession | Later | v0.7 | SAVE-01, CAMP-01, JOB-01 |
| POL-01 | Factions, wars and rival companies | Later | v0.8 | WORLD-01, JOB-01, MEM-01 |
| FORT-01 | Stronghold and sieges | Later | v0.9 | POL-01, CAMP-01 |
| REL-01 | Offline distribution, accessibility and performance | Later | v1.0 | Playable campaign |

## First skirmish

### BAT-01 · Multiple fighters and turn order

**Player goal** — Fight alongside another mercenary, choose which threat to engage and continue after a casualty.

**Implemented** - Configurable teams of 1-8 activate in interleaved roster order. Remaining fighters on the longer side follow. The queue pins the actor and skips fallen or lost units. Commands carry actor and target IDs. See [skirmish tests](../tests/test_skirmish.py).

**Acceptance checks**

- [x] Two allies cannot share a hex, attack a dead opponent or spend each other's AP.
- [x] A fighter killed before activation is skipped. The death of the first player unit does not end the battle while an ally can fight.
- [x] Replaying the same seed and commands produces the same event order and final state.
- [x] Existing one-versus-one weapon, terrain and boss tests still pass.

**Decision** - Alternate sides in roster order. No remaining fighters on either side or exceeding 100 rounds yields a draw.

### BAT-02 · Selection, targeting and action bar

**Playable in v0.0.6.** [Destination previews and evidence](../plans/BAT-02.md) cover affordability, fatigue, numbered incoming bow lines and known Spearwall stops. Across 100 seeded matches, AI reached better partial cover in 43 of 681 qualifying activations. Review movement priorities in AI-01 and playtest the display before release.

**Player goal** — Know who is acting, what they can do and exactly who will be hit.

**First pass** — Select the current fighter, highlight legal targets, preview AP, hit chance, shield block and HP damage, then issue a command. Preserve direct clicks in duels. In squad battles, selecting a targeted skill should request a target before spending AP. Keep defensive actions immediate.

**Acceptance checks**

- [x] Cancel targeting without consuming AP or a cooldown. Switching focus clears stale previews.
- [ ] Hovering two enemies with different armour shows the correct forecast for each.
- [ ] Disabled actions explain the cause. Mouse and keyboard select the same actions.
- [ ] At 1280 × 720, a six-slot spear bar, status icons and turn order remain readable.

### MAP-01 · Seeded battlefield and deployment

**First pass** — Retain the fixed test map. Add a second option that generates a 20 × 16 field using a visible seed. Reserve opposite deployment areas, then place rocks, woods, water, mud and ridges. Validate reachability and use a known-good fallback if generation repeatedly fails.

**Acceptance checks** — Across 100 seeds, provide six and eight distinct legal starts, at least one connected route between teams and no isolated deployment hex. Record failed seeds. A given seed must reproduce terrain and starts independently of attack rolls.

### AI-01 · Enemy squads and delegated allies

**Playable in v0.0.7.** [Delegated orders](../plans/AI-01.md) support Hold, Protect and Advance. Orders persist across activations. Clear restores autonomous AI and manual takeover removes the order. Automated playback checks passed. Live handoff review remains open.

**First pass** — Score legal targets using expected damage, danger, orders and movement cost. Allow direct control, delegation of one ally and full spectator mode. Start with hold position, protect an ally and advance. Keep threat calculations limited to visible information.

**Acceptance checks** — Switch control only at a decision boundary. Verify an archer seeks distance, a spearman can protect an approach and a blocked fighter ends its turn. Run 100 seeded battles. Report wins, draws, round caps, illegal actions and stalls separately. Preserve failing seeds for regression tests.

**Decision** — Determine whether a mercenary may disobey a direct command before adding personality-driven exceptions. See [AI design](AI_DESIGN.md).

### UX-01 · Playback, audio and casualty report

**Proposed v0.1.0 follow-up.** The [battle release plan](../plans/UX-01.md) covers offline play, balance comparisons, performance profiling, live device checks and release evidence.

**First pass** — Add pause, normal and fast playback. Queue movement, weapon contact, shield breaks, wound feedback and death in resolution order. Add optional impact and terrain sounds, mute controls and silent fallback. Summarise survivors, injuries, fallen fighters, lost gear and recoverable loot.

**Acceptance checks** — Changing speed cannot alter combat results or replay a damage event. The final casualty list agrees with the battle log. A restart clears all pending effects. Verify both with and without an audio device.

## Tactical development

### TAC-01 · Facing, formations and reactions

**Local v0.2.0 prototype.** The [tactics plan](../plans/TAC-01.md) tracks the optional mechanics, tests and open balance decisions. Side and rear hits now use 1.15x and 1.50x power. HP wounds change morale and rear wounds suspend links until the defender activates. The AI weighs these effects when choosing a visible target. See [combat rules](COMBAT_RULES.md#experimental-skirmish-tactics).

**TAC-01 decision, 2026-12-23** - Opportunity strikes apply in all skirmishes, including moves between adjacent hexes. Verified all six directions, both sides, spent reactions, interrupted paths and previews. Verified that a player strike stops a routed enemy even on a miss in both modes. The hold lasts through the current activation and allows other legal actions. All playable skirmishes and rematches now use tactics automatically. Battlefield selection has no toggle.

**Design** — Track mechanical facing separately from the sprite's visual orientation. Prototype rear attacks, directional shield coverage, flanking, zones of control and attacks of opportunity. Add shield walls and coordinated spear lines once a single reaction is predictable.

**Decision** — Define rotation cost, whether allies obstruct movement and how overlapping Spearwalls resolve. Decide whether forced movement can trigger a second reaction.

**Acceptance** — Preview threatened hexes before movement. Resolve each reaction once and stop the path on death, displacement or immobilisation. Test all six directions and prevent pushback loops.

### MAP-02 · Independent elevation, sight and cover

**Playable, 19 December 2026.** The [cover plan](../plans/MAP-02.md) is in playtesting. [Current rules](COMBAT_RULES.md#partial-cover) supersede the fence and debris defaults below. See [regression tests](../tests/test_cover.py).

#### The Living Battlefield

**Playable v0.0.3-dev, 19 December 2026.** MAP-01, MAP-02, BAT-02, AI-01 and UX-01 are in playtesting. The following plan remains the acceptance reference. Requested scope includes multiple maps, roads, fences, blocking trees, movement-only shrubs, carts, broken carts, houses and field of vision. Names, values and art direction below are reviewable defaults. Use the existing 20 x 16 skirmish board and 1-8 fighters per side. Preserve the fixed duel and existing seed behaviour through a Classic preset.

**Confirmed design decisions, 19 December 2026.** Houses are already ruined when the map loads and cannot be entered. Fences cannot be vaulted. Carts, fences and houses cannot be destroyed during combat. Broken carts and fence gaps are placed during generation. Vision depends on both fighter class and equipped armour. Friendly fire is reserved for future design.

**First playable test.** On Merchant's Road, an archer loses sight of a raider behind a solid cart. A scout crosses a shrub and sees the raider from the side. The company now sees the raider, but the archer must reposition for a clear shot. The scout can use a fence gap, cross wreckage or take a longer road. Verify all three route costs and replay the encounter before building the other maps.

**Step 1 - MAP-02 and MAP-01, board rules.** Store a ground surface, independent height (-1, 0, +1), an optional object ID and a separate unit occupant per cell. Store a fence once on the shared edge. Multi-hex objects have one anchor, orientation and validated footprint. Keep data, geometry and simulation independent of artwork. AI, movement previews, forced displacement, Spearwall and escape routes must use the same crossing rules.

| Feature | Proposed movement | Proposed sight and attacks |
|---|---|---|
| Connected road | 1 AP between linked road cells | Clear, no bonus |
| Small shrub | Grass plus 1 AP | No effect on accuracy, damage, defence, concealment or vision |
| Low fence | Cannot cross intact edges. Gaps stay open | See and shoot over it. No melee or thrust through it |
| Mature tree | One solid hex | Blocks sight and attacks |
| Intact covered cart | Two solid hexes | Blocks sight and attacks |
| Broken cart | One or two debris hexes, +2 AP on entry | Clear, no cover |
| Ruined house | Solid 3-6 hex footprint, no entry | Remaining walls block sight and attacks |

Apply the existing climb multiplier after terrain cost. Make a 1 AP road move possible when it is the last affordable action. Keep the legacy Woods defence separate from shrubs. Check both directions across every edge, overlapping footprints, map boundaries, and uphill and downhill previews.

**Step 2 - MAP-02, visibility.** Use 360-degree vision with a proposed radius of class base range plus an equipped armour modifier. Exact values, limits and the effect of broken armour remain undecided. Show the effective range in setup. Test different classes in the same armour and the same class in different armour. Use the same radius for previews, AI and detection. The team sees the union of these views. Show terrain everywhere, hide unseen enemies and omit last-known markers initially. Trace deterministic rays between eye heights using intermediate terrain and object heights. Treat edge ties symmetrically. A tall obstacle blocks a ray at or below its top. Units do not block vision but block intervening shots and long thrusts. No friendly fire. Use the attacker's own clear line and weapon range even when a scout reveals the target. Preserve existing accuracy rules. Rejected attacks cost zero AP and cooldown.

**Step 3 - BAT-02 and AI-01, hidden information.** Recompute vision after each step, death or exit. Stop on newly revealed hostile contact and charge only completed steps. Plan against known obstacles, then validate occupancy step by step. The player and AI must not infer unseen units from paths, portraits, counters, sounds, camera focus, combat logs or target previews. Hide unknown turns. Offer pursuit only when all remaining opponents are visible and the existing routed and distance conditions hold. AI uses visible contacts, remembered sightings and exploration. Full spectator vision never feeds AI decisions.

**Step 4 - MAP-01 and UX-01, selection and generation.** Use Skirmish > Squads > Battlefield > Deploy. Offer Classic, Random and the five presets below. Show a terrain-only preview, seed, regenerate and back controls. Keep squad edits when returning. Record resolved preset, generator version, seed, rosters and commands. Use separate randomness for map, deployment, combat and decoration. Preview and play must match exactly.

| Preset | Generation and tactical purpose |
|---|---|
| Merchant's Road | A through-road, carts, wreckage and a bypass around the convoy |
| Greenfields | Open ground with occasional trees, shrubs and long firing lanes |
| Blackwood Forest | Dense tree clusters with trails, clearings and connected exits |
| Crow's End Village | Ruined houses grouped around streets, alleys and accessible junctions |
| Golden Harvest | Fenced fields, open gates, ruined farmhouses and alternative approaches |

Lay out elevation and roads before buildings, fences, vegetation and props. Keep deployment zones clear. Validate every layout, retry deterministically and use a tested fallback for each preset. Render actual trunks, cart silhouettes, wheels, roofs and connected fences. Fade foreground art when it obscures a selectable fighter. Show movement cost, obstruction and sight boundaries on hover.

**Step 5 - acceptance.** For each preset validate 100 seeds with 16 distinct legal starts, reachable enemies, connected roads where applicable and reachable boundary exits. Run 100 automated battles per preset split evenly between 2v2 and 6v8. Report wins, draws, caps, stalls, illegal commands and failing seeds. Check reverse sight rays, hidden movement, blocked attacks, casualty visibility, reseeding, pursuit and identical replay at all speeds. Inspect 1280 x 720 and 800 x 450, then measure 1080p frame times. Keep existing tests green.

**Checked 19 December.** Seeds 0-99 per preset passed connectivity, road and 16-start tests. Forced fallback tests passed. The AI run used 50 battles of 2v2 and 50 of 6v8 per map. No draws, caps, illegal actions, stalls or failing seeds were recorded. Reproduce with python tools/simulation/check_maps.py.

| Map | Allied wins | Enemy wins |
|---|---:|---:|
| Merchant's Road | 29 | 71 |
| Greenfields | 31 | 69 |
| Blackwood Forest | 34 | 66 |
| Crow's End Village | 35 | 65 |
| Golden Harvest | 37 | 63 |

Replay and speed checks use representative seed 42. Visual review covered 1280 x 720 and 800 x 450. The headless 1080p draw and scale sample measured 6.13 ms mean and 7.24 ms p95 across 70 frames. Live performance, more varied orientations, final art, balancing and broader hidden-information review remain open. Fighters currently draw above static scenery. The fallback thins vegetation and removes fences to prioritize connectivity.

**Deferred proposals.** Friendly fire, larger maps, destructible cover, unexplored terrain, weather and night. Later map candidates are Broken Pass, Redwater Crossing, Rotting Marsh, Ashen Ruins, King's Encampment, Frostbound Hills and Killing Fields.

#### Earlier battlefield proposal - 19 December 2026

Historical only. The confirmed decisions above supersede these defaults and open questions.

Planning only. Requested behaviour includes roads, fences, impassable trees, movement-only shrubs and field of vision. The following costs, visibility rules and rollout are proposals awaiting review. Existing Woods, duel maps and combat calculations remain unchanged.

1. **MAP-02 terrain model.** Separate surface, height, objects and shared hex edges. Preserve legacy costs, elevation and Woods modifiers. Test old seeds and commands against the original map rules.
2. **MAP-01 movement and generation.** Start on a hand-built map. Try 1 AP road steps between connected road cells and 3 AP to enter shrubs on level grass. Apply the existing climb rule. Shrubs never change attacks, defence, sight or concealment. Trees occupy solid hexes. Low fences block a shared edge both ways, with passable gaps. Validate connected roads, reachable deployment zones and escape routes across 100 seeds. Check one-AP movement, turn ending and AI before accepting road costs.
3. **MAP-02 sight.** Try 360-degree vision within seven hexes, shared by living allies on the field. Trees and tall rocks block sight beyond them. Trace elevations between eye points. Low fences, roads and shrubs are transparent. Use deterministic, symmetric line tracing and test corner ties, reverse rays and ridge shadows. Require the attacker to have a clear line for arrows and reach attacks. Propose no friendly fire and no shooting through units. No AP or cooldown on rejected attacks.
4. **BAT-02 and AI-01 information rules.** Show known terrain and hide unseen enemies. Update each step, stop safely on contact and charge only travelled steps. Prevent leaks through previews, pathfinding, portraits, counts, logs, AI, camera and pursuit prompts. AI searches from last sightings and explores when it has no contact. Keep spectator visibility separate from AI knowledge.
5. **UX-01 and verification.** Draw connected tracks, fence gaps, tree trunks and low shrubs. Show sight boundaries, blocked rays and movement costs. Check terrain selection and readability at both window sizes. Run seeded 2v2 and 6v8 simulations, replay comparisons, routing and pursuit tests. Record stalls, caps and invalid commands separately.

Open decisions include vision range, fence crossing and shooting, intervening soldiers, fog and last-known markers, plus whether to extend the new maps to duels.

**Design** — Store height independently of surface so a wooded hill or muddy slope is possible. Begin with three levels and preserve existing uphill AP and downhill damage on the legacy field. Trace sight through intermediate hexes for ranged attacks. Consider partial cover, fog of war and weather later.

**Decision** — Decide whether intervening allies block shots, whether friendly fire is possible and whether obscured targets remain visible as last-known positions. Keep fixed bow accuracy unchanged until an explicit balance decision.

**Acceptance** — Test all terrain pairings at equal and different heights. A blocked shot cannot consume AP. Preview, AI and resolution must agree on visibility.

### SIM-01 · Stamina, morale and retreat

**Playable today.** Morale modifiers, white flags, routing, edge exits and optional pursuit are in the skirmish. Surrender and persistent retreat consequences remain open.

**Morale follow-up.** Review nearby deaths, encirclement and loss of leadership as triggers. Explain morale changes in the log. Explore shaken, panic, surrender and orderly retreat in stages. Define how a trapped fighter ends its turn and whether retreat preserves equipment.

**Playable v0.0.4-dev - [Fatigue, Endurance & Resolve](../plans/SIM-01.md).** Stamina carries exertion across activations. Resolve sets opening turn order under BAT-01 together with equipment and a seeded roll. Both modes support Rest (T). See [rules](COMBAT_RULES.md#stamina-and-resolve) and [verification](../tests/test_endurance.py).

**Acceptance checks for the prototype**

- [x] Preview stamina and AP together. Cancelling an action changes neither resource.
- [x] Compare light and heavy kits over the same route and attack sequence. Charge only steps taken when Spearwall interrupts movement.
- [x] Show exhaustion effects and recovery in the HUD and log. An exhausted fighter always has a legal way to recover.
- [x] Apply the same costs to player and AI actions. Replay identical commands at each playback speed and compare stamina, events and outcomes.
- [ ] Retest morale, blocked escape routes and pursuit with exhausted fighters.

## Wounds, equipment and persistence

### FX-01 · Status effects and treatment

**Design reference** — [Wounds of War](STATUS_EFFECTS.md) holds the full catalogue, proposed percentages, combinations, recovery actions and implementation checklist.

**First pass** — Preserve the six live mechanics in regression tests. Add a common representation for source, target, duration, trigger, resistance, stacking and removal. Pilot **stun** and **bandage** before adding the remaining conditions. Give mace Crush a testable stun roll. Show the skipped activation, remove the effect and restore control. Bandage should be available only to a bleeding fighter.

**Decisions** — Approve stun odds and immunity after recovery, whether repeated bleeding refreshes or worsens, whether treatment consumes supplies and the order of bleed ticks, death, skipped turns and recovery.

**Acceptance** — A stunned fighter skips exactly one activation. Timed effects expire even when a turn is skipped. A lethal bleed ends the activation before AI or player input. The HUD shows source, duration and a legal countermeasure. Restart removes all effects.

### GEAR-01 · Hit locations, wounds and equipment

**Concept review, 19 December 2026** — [Armour families and individual fittings](ARMOUR_CONCEPTS.md) are proposed visual targets. Check each family on both body designs and verify animation clipping before accepting it. [Character concepts](CHARACTER_CONCEPTS.md) include proposed individual attributes and abilities. Their effects need simulation and balance review under FX-01. No runtime changes are approved by these sheets.

**First pass** — Add head, torso, arms and legs with visible equipped protection. Keep current off-hand loss until location-specific rules are tested. Separate temporary wounds, treatable injuries and permanent disability. Add a field treatment screen after combat.

**Later options** — Helmets, gloves, boots, hand-specific weapons, aimed attacks, repairs, weapon breakage, hammers, daggers and crossbows. Add corresponding modular sprites, effects and AI evaluations together.

**Acceptance** — Equipment requirements remain valid after injury. A missing hand cannot hold a shield. Broken gear provides no protection. Inspecting a wound explains its cause and gameplay impact. Verify sprite alignment and mirrored poses using the [art guide](ART_DIRECTION.md).

### SAVE-01 · Persistent company and saves

**23 December 2026 - Proposed sequence.** [SAVE-01 plan](../plans/SAVE-01.md) starts with restoring Blackwater Vale journeys, then adds company and world state. Campaign saves remain unimplemented.

**First pass** — Save named fighters, gear instances, wounds, company inventory, campaign time, seeds and rules version. Use versioned SQLite transactions. Start with saves between battles. Decide on mid-battle saves separately.

**Acceptance** — A load restores identical IDs and ownership. Applying a casualty or reward report twice does not duplicate outcomes. A failed save leaves the prior save readable. Include an upgrade fixture before changing the schema.

## Campaign development

**WORLD-01 overland and vision, 23 December 2026.** Dry-ground clicks support movement, redirection, halts and settlement entry. Each patrol has a separate radius. Verify zoomed picking, night scouting, unseen patrols, bridge paths and interception after leaving a road. Radius only. Trees and hills do not obstruct sight. Earlier road-only limitations are superseded.

**WORLD-01 party control, 23 December 2026.** Six gangs now patrol both directions. Click an adjacent road to set a halt by travel hour, or redirect to a town while travelling. Verify turnarounds preserve position at the last tick, food and paid tolls. Cross-country travel remains open.

**WORLD-01 patrols, 23 December 2026.** Two fixed-road gangs intercept in either direction. Verify crossing at high speed, tactical battle return, single payout, defeat and three-hour evasion. Patrol removal lasts for the session. Company persistence remains SAVE-01 work.

**WORLD-01 camera pass, 23 December 2026.** Original angled 2D terrain, party and wagon, time-based lighting and zoomable follow camera. Verify settlement picks after pan and zoom and reset to overview. Travel remains road-based. Free roaming remains future work.

**WORLD-01 partial, 2026-12-23.** Blackwater Vale is a fixed six-town travel preview with original procedural placeholder art. Check Dunmere to Eastbank via Greyford (12 hours, 12 crowns) and toll-free via Highwatch (18 hours, no toll). Verify pause, stop, supply costs and session return. Generated regions, weather and durable saves remain open.

**Interface reference, 19 December 2026** — [Campaign travel storyboard](CAMPAIGN_UI_CONCEPT.md) proposes route selection, travel controls and encounter choices. Review cancellation, pause, encounter outcomes and small-window readability before implementation.

| ID | Smallest playable feature | Acceptance scenario |
|---|---|---|
| CAMP-01 | Recruit from a tavern, negotiate wages, buy food, camp and treat a wound. Assign retired veterans to camp jobs. | Advance seven days. Reconcile gold, food and wages, including a shortage. Verify recovery and unpaid morale penalties after loading. |
| WORLD-01 | Generate one region with three settlements, roads, travel time, weather and encounters. | Take two routes to the same town. Time and supply costs differ predictably. A battle returns the company to the correct position. |
| JOB-01 | Escort a caravan, collect a bounty and negotiate pay. Track local prices and reputation. | Interrupt a road, create a shortage and escort supplies. Prices recover after delivery. Re-entering town cannot pay twice. |
| MEM-01 | Record relationships and dated memories. Let the company choose a successor. | Recruit two brothers. One dies. The survivor recognises the responsible faction when it offers work. Explain the grievance before accepting. The founder's death still permits continuation. |
| POL-01 | Two factions compete over a settlement while a rival company pursues contracts. | Ownership changes without player intervention. Check trade, recruitment and reputation consequences. Preserve named characters when distant armies become tactical units. |
| FORT-01 | Repair a ruined keep, store supplies, appoint an officer and defend the gate. | Move gear between company and keep without duplication. A lost siege has a defined outcome for garrison, stores and survivors. |
| REL-01 | Package a Windows build, expose graphics, input and sound settings and collect performance measurements. | Launch offline on a clean machine. Complete a battle, save, reload and restart. Measure frame time and AI decision time on documented hardware. |

See [world simulation](WORLD_SIMULATION.md) and [game design](GAME_DESIGN.md) for campaign intent.

## Ideas to explore

| Idea | Question to answer before scheduling |
|---|---|
| Mounted combat and cavalry | Can the battlefield support charges, turning and spear counters without crowding infantry? |
| Fire, snow, ice, trenches and destructible cover | Which surfaces create meaningful choices without double-counting terrain and status penalties? |
| Monsters, cults and rare supernatural encounters | What information lets the player prepare for an unfamiliar enemy? |
| Capture, ransom, burial and battlefield recovery | How much time and risk should recovery cost after victory or retreat? |
| Company-scale commands and multiple armies | At what roster size do players need formations and officers instead of individual orders? |
| In-game sprite and boss editor | Can the existing Fen Warden preset be edited, previewed, validated and restored without touching JSON? |

## Feature note template

Copy this section for each new idea. Keep its ID stable when priorities change.

~~~markdown
### ID · Working title
State — Proposed / Designing / In development / Verified / Deferred
Priority and target —
Owner and dependencies —
Player decision or problem —
Current behaviour —
Smallest playable change —
Rules, costs, timing and edge cases —
HUD, controls, sprites and audio —
AI behaviour and information limits —
Save data and compatibility —
Out of scope —
Open decisions and alternatives —
Acceptance checks —
Test scenarios, seeds and evidence —
Last updated and project log entry —
~~~

Before implementation, record the scope and unresolved decisions. During development, update the entry and [log every change](../log.md). When verified, move the live rules into the relevant design or controls document and link the evidence. Leave unfinished options here.

## WEB-01 - Browser preview, 20 December 2026

Implemented for local testing. Share the desktop simulation and use Pygbag for the web build.
Preserve explicit settings saves per site and use Main Menu for confirmed battle exits.
Stage only runtime assets. Desktop tests cover staged navigation and simulated storage.
Acceptance remains open until the generated site loads in Chrome, Edge and Firefox,
a complete battle returns to the title, settings survive reload, and mouse mapping,
keyboard focus, zoom, audio and frame pacing pass at 1280x720 and 800x450.

## RUST-01 — battlefield migration in progress (2026-12-22)

Keep Python as the default until differential, native play and live browser acceptance pass. The optional desktop worker supports map generation and deployment, routes and sight, initiative, combat calculations, target ranking, reports, audio synthesis, settings encoding, terrain projection and picking.

Verified on Windows with 200 matching maps and 12 paired 6v8 battles including reports. The desktop smoke test uses dummy SDL drivers. It verifies both battle menus, settings compatibility in both directions, 12 PCM buffers, 320 projections and 1,600 mouse picks.

Open work includes the Python-owned simulation loop, action effects, AI movement and orders, random stream ownership, rendering, device and storage adapters, and a Rust web build. Run interactive native and live browser checks before changing the default. No save schema changes.


### UX-01 battle motion follow-up, 22 December 2026

Both battle views use the [shared poses and reference sheet](BATTLE_ANIMATIONS.md). New visual cues include sprint, limp, panic, block, parry, dodge, stagger, bow recovery, bleeding, equipment breakage, yield, exhausted rest and collapse. The combat rules, action costs, RNG and battle results are unchanged. Hardware and browser review remain open.

### UX-01 tabletop battle figures, 23 December 2026

The desktop renderer now uses eight waist-up designs, separate animated equipment and team bases. See [overview](tabletop-battle.png), [zoom](tabletop-close.png) and [16 clips](battle-motion.gif). Automated coverage checks all eight cells and six seeded skirmishes. Unique faces per recruit, armour variants, custom Warden artwork and live browser review remain open.

### UX-01 recruit identities and scenery, 23 December 2026

[Sixteen recruits and six armour states](recruit-armour.png) now have desktop render and regression coverage. Weapon swaps retain named faces. The shared terrain sheet is packaged for WEB-01. Browser gameplay remains unverified because the external Pygbag runtime was blocked. Custom Warden variants and custom recruit portraits remain proposals.

### UX-01 active turn and camera controls, 23 December 2026

The acting figure rises and falls over a stationary base with a gold ring and chevron while idle. See [turn preview](active-turn.gif). Both battles defer left battlefield clicks until release. Dragging at least six logical pixels pans without orders. Existing pan controls remain available. Desktop regression checks cover threshold, stale turns, camera reset and idle movement.

### UX-01 painted weapon pass, 23 December 2026

[Weapon review](weapon-review.png) shows both idle facings and contact for the six weapon classes. The same atlas drives defensive poses, spearwall and attacks. Regression checks require each weapon to cover its hand pivot and the spear to slide without changing its length. Fine details remain easier to see at close zoom.

- UX-01 (2026-12-23) — Swordsmen use one two-handed Claymore. Verified shield exclusion, Feint and combat playback. Balance review remains open.

- UX-01 (2026-12-23) — Added four offline takes per weapon and impact cue. External recordings and final listening review remain open. MAP-02 bow checks cover firing over allies, downhill aim, adjacent enemies and cover thresholds.
- UX-01 (2026-12-23) — Standalone Duel removed. Skirmish retains its internal combat resolver. [Audio candidates](../assets/audio/README.md) are research only. Audition, attribution and playback checks remain open.

- UX-01 (2026-12-23) — Movement is footstep-only. Verified chainmail movement and accelerated playback spacing. Muffled vocal edits are provisional pending listening review and acquisition of replacement recordings.

- UX-01 (2026-12-23) — Gloved grips replace circular hand markers. Checked mirrored sword grips, single and paired hand counts and rendered previews at native and smaller scales. See docs/BATTLE_ANIMATIONS.md.

- UX-01 (2026-12-23) — First playable [full-width HUD](skirmish-hud.png) with [scrolling ability cards](skirmish-tray.png), contextual route warnings, optional Details and pinned End Turn. Check pointer, wheel and Page Up/Down routing independently of map zoom and initiative. Future unlock progression and new abilities are separate proposals. Live browser and accessibility review remain open.

## Campaign planning · 25 December 2026

Proposed scope only. [Campaign sequence and checks](../plans/CAMPAIGN.md) connects SAVE-01, GEAR-01, CAMP-01, WORLD-01, JOB-01, MEM-01 and POL-01. The CAM numbers are planning references within those features. Existing milestone status is unchanged.

The first proposed acceptance trip is Dunmere to Greyford with recruitment, equipment, a sealed delivery, trade, camp and reload. See [content and branching quests](../plans/CAMPAIGN-CONTENT.md) and [art production and approvals](../plans/CAMPAIGN-ART.md). Review the map and settlement compositions before commissioning variants. No new gameplay or assets have been approved.

## 25 December 2026 - CAM-03 to CAM-08 prototype

CAMP-01, WORLD-01 and JOB-01 now have a local [two-town prototype](../plans/CAMPAIGN-PROGRESS.md). Recruitment, market transfers, one delivery, roster inspection, ambush reinforcements and rest have automated coverage. SAVE-01, durable battle consequences, browser validation and production art remain open. No milestone promoted.
