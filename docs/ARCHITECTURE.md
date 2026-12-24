# Proposed architecture
Code lives in src/carrion. The package directories reserve ownership. The duel remains the two-body resolver. combat/skirmish.py owns the roster, map, named random streams, commands and activation order. The skirmish uses Duel with external turns for one targeted interaction at a time. ui/skirmish.py owns playback, input and combat sound scheduling via audio/combat.py. The following sections describe the longer-term design.

## Battle lifecycle and settings

Duel.results() and Battle.results() return immutable combat.results.Report snapshots after termination. Match-local integer IDs identify both roster slots and Hit participants. Record actual HP removed at each hit, including individual tactical reactions and delayed bleeding. A fatal event records the source even if the attacker has subsequently died. The balance runner reconciles reports against simulation damage, kills and starting HP. Exits retain HP and award no kills.

View.restart(seed) reconstructs fighters from starting kits and creates new simulation, orders and playback state. In duels new_duel builds fighters from the armoury with a fresh seed. After a skirmish the journal exposes the full simulation log. During combat the regular company view uses limited notes.

ui.controls.Settings is shared by battle and pause menus. Explicit saves replace the user JSON file via a temporary file in the same directory. Defaults apply when absent or invalid. The schema holds muted and embers booleans, speed 1/2/4 and keys mapping seven action names to unique allowed Pygame key codes. Fixed number and navigation keys remain available. No save-game schema changed.

## Skirmish movement previews

Pass a nonempty route from Battle.paths() to combat.awareness.preview(battle, path). MovePreview reports charged steps, spendable AP, stamina, fatigue, per-action blocking reasons (empty means affordable), attack reach, first reacting fighter ID and potential bow lines keyed by visible enemy ID. The projection copies the moving fighter, reuses Fighter.skill_budget and Fighter.wall_budget, and considers only currently known occupants. No combat rolls or commands are issued. Recompute when the active state changes. Actual movement resolves new contact, casualties and pushback.

## Optional skirmish tactics

Battle(tactics=True) enables combat/tactics.py. Replay inputs include this deployment flag and Command(actor, "pivot", cell=adjacent_coordinate). A direction can point beyond a board edge. Fighter.facing is None in standard games and 0 through 5 with tactics enabled. Fighter.reacted resets on activation. Battle.reactions stores the last action's reactor IDs, kinds and damage. Forecast.approach records the incoming arc and its modifiers. Duel retains the impact arc through pushback so wound morale uses the same angle as damage. Fighter.disrupted excludes a rear-wounded defender from formation links until Fighter.activate resets it. Formation links are derived from current state. Filter by visible IDs for presentation. The UI invalidates its fog surface on illumination and camera refresh.

## One decision cycle
1. Engine requests a visible snapshot and legal actions from combat.
2. UI or AI submits a command containing actor ID, action, target and turn number.
3. Combat checks legality, resolves once and emits ordered events such as Moved, Hit and Died.
4. Rendering and audio consume events. Skipping an animation changes no outcomes.
5. Campaign applies the final casualty and loot report once per battle ID.

## Boundaries
Combat owns battlefield state. Characters owns persistent records. Navigation reads terrain and occupancy. World supplies generated maps. Neither UI nor AI mutates simulation objects. Keep Pygame imports in presentation and platform adapters.

## Reproduction and persistence
Split terrain, combat and personality randomness into named streams derived from a seed using a stable digest. Record rules version, seed and commands for replays. Use JSON definitions with stable IDs. Plan SQLite transactions and schema versions for campaign saves. Keep local saves, logs and generated reports out of Git.

## MAP-02 cover interface

Board.clear checks obstruction. Board.cover(origin, target) returns the strongest partial cover on the canonical ray. The bow forecast carries Cover.source, penalty and downhill plus the actual number of hit rolls prevented after clamping. Forecast.intercepted(roll) classifies the existing combat roll. Battle.interception carries the obstacle for the last accepted action so playback can draw an impact without rolling again. A projected attack uses known occupants and the actual shot rechecks occupancy. No saved data format changed.

## SIM-01 combat interface

Battle.order is a list of stable roster IDs sorted at deployment using a separate initiative seed. Battle.actor is an ID, never a queue offset. Use Duel.deploy() once for interactive standalone duels. Low-level Duel instances preserve their explicit starting turn for scripted fights and Battle.pair() resolution. Rest uses the targetless action rest. Fighter.base_resolve is numeric. Fighter.resolve remains the morale label.

Fighter.effort(), Fighter.activate(), exertion() and forecast() share cost, recovery and attack calculations. Duel.paths(affordable=True) restricts movement previews to the current AP and stamina budgets. Replay within the same rules version. Earlier commands may be invalid under the new turn order. No persistent save format changed.

## Seeded battlefield interface

Battle(seed, rosters=..., preset=...) defaults to Classic. The skirmish selector initially highlights Merchant's Road. Random resolves before generation. Replay identity in memory consists of preset, generator_version (1 for new fields, 0 for Classic), seed, starting_kits in team order and commands. No persistent save format changed.

combat/battlefield.py owns Board, a terrain mapping with separate heights, anchored footprints, roads, canonical fence edges and cached sight by origin and radius. Treat boards as immutable after generation. Occupancy comes from Battle.units. Battle.visible(side) returns cells and known(side) returns opposing field IDs. Rendering has separate randomness. UI spectator visibility is independent of simulation knowledge.

## Browser runtime

main.run() remains the synchronous desktop entry. main.play(), ui.skirmish.run()
and ui.title.pause_game() are coroutines. Await ui.runtime.frame once per loop.
Desktop uses the 60 Hz clock. Web yields to the browser and caps elapsed playback
at 100 ms after a stall. Explicit Settings saves share the existing JSON validation
and use localStorage key carrion.settings.v1 on web. No simulation state is stored.

## RUST-01 experimental core

rust/src/lib.rs is a standalone Rust 2021 library with no runtime dependencies. Board uses 20 by 16 odd-row offset coordinates. Callers supply valid board endpoints, explicit elevations, objects, roads and fences. Board::routes takes combined occupancy and danger exclusions, omits the starting cell from each path and retains Python's 9999 full-search sentinel. Save data is unchanged.

From the repository root with Cargo and the Python development environment installed, run

~~~powershell
$env:CARRION_PYTHON = (Resolve-Path .\.venv\Scripts\python.exe).Path
& ~/.cargo/bin/cargo.exe test --offline --manifest-path rust/Cargo.toml
~~~

The integration test runs rust/reference.py against the current Python rules. It compares rays, visible cells and routes in sorted coordinate order for four origins on a hand-built board.

The desktop adapter in src/carrion/combat/native.py starts one local rust/src/main.rs worker on demand. A lock serializes ASCII request and response lines. The first board query and each changed board send a snapshot in column-major order (16*x+y). Each query compares terrain, heights, objects, roads and fences with independent copies. Routing preserves first discovery order for AI tie breaks. Rebuild the worker after changing either side. The private protocol is coupled to this checkout.

- terrain.rs builds Classic and version 1 battlefields and deployment zones. Python supplies words from the original named random streams. Rust consumes high bits for bounded draws and constructs 53-bit Classic rolls. If a stream runs short the adapter resends its prefix plus new words.
- combat.rs computes initiative, attack modifiers, shield and armour mitigation, forecasting, target priority, tactical attack value and end-of-battle totals. Python still drives actions, consumes combat rolls, applies effects and runs AI movement and orders.
- desktop.rs generates mono signed 16-bit little-endian samples, validates and serializes settings, projects hex centers and picks terrain. Python expands audio channels, parses JSON, performs atomic saves and owns Pygame rendering, device I/O and input. The browser build runs the Python reference implementation.

rust/battles.py compares 100 Classic and 100 preset maps, deployment, board mutation and paired 6v8 matches with tactics both enabled and disabled. Comparisons include commands, units, log, AP, RNG state and reports. The Cargo test uses its own binary. After building the release executable, run .venv/Scripts/python.exe rust/desktop_check.py for isolated settings, PCM, projection, picking and dummy SDL navigation checks.

## UX-01 reaction playback

Battle.last_impact stores the most recent targeted command outcome. Battle.counter_contacts records the source ID, contact cell, wall flag, optional Impact and actual HP loss in resolution order. These transient observations inform presentation only. They do not change the command stream or RNG. The skirmish view filters visible contacts before building movement segments in src/carrion/animation/playback.py. The view samples the segments using elapsed playback time and applies intermediate losses to a copy of the mover. See [animation audit](BATTLE_ANIMATIONS.md).


The duel in main.py and skirmish view both call src/carrion/animation/poses.py with the prior and current fighter, screen-space feet, heading, clock and action phase. Only rendering selects a gait or interprets a miss as a parry or dodge. Attack recovery owns the bow reload. Terminal poses reuse the existing fallen sprite. Pygame surfaces and drawing operations stay outside the simulation.

## Skirmish HUD

View uses a 1280 by 720 logical canvas. FIELD handles world projection and pointer picking. The optional Details panel captures clicks within its bounds. The current fighter and End Turn stay fixed while the turn queue and five-card tray scroll independently. ui/action_bar.py exposes cards(spear, tactics), layout(spear, offset, tactics) returning visible (command, rectangle) pairs, and at(pos, spear, offset, tactics). Keep action identifiers stable when adding cards, register display rows, icons and input bindings, and leave command legality to the simulation. The tray is presentation state only.
