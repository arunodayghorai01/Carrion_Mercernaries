# The Carrion Company
*Men die. Companies endure.*

**v0.1.0-dev** includes a [150-battle baseline and 1080p benchmark](docs/BATTLE_BASELINE.md). To try the optional v0.2 tactics prototype, start a skirmish and click **Tactics** or press **F2** on the battlefield selection screen before deployment. The default remains off.

On named battlefields, automated fighters and allies under Advance can take cover while keeping a useful attack. Archers try to disengage behind allies and Protect keeps clear shooting lanes open. See the [AI comparison](docs/BATTLE_BASELINE.md#a1-and-a2-comparison).

**Environment preview.** Try Merchant's Road with seed 3 for textured trees, wagon tracks, a covered wagon, a wreck and a burned house. The [model source and rebuild instructions](assets/environment/models/README.md) are included.

**A3 stamina trial** adds fatigue-aware melee attacks and scouting. Cleave now costs 21 STA. See the [paired battle results](docs/BATTLE_BASELINE.md#a3-stamina-and-casualties) for the casualty investigation.

Press **Q**, then click a direction or press **1-6** clockwise from east to pivot for 1 AP. Right-click cancels. Facing arrows show each fighter's front. Hover an attack to see the approach angle, hit chance and shield protection. Watch for opportunity warnings when moving away from melee. Adjacent matching allies form blue Shield Wall or gold Spear Line links. Side attacks deal 1.15x power and rear attacks deal 1.5x before mitigation. Both cause extra morale changes on HP damage. A rear wound also disrupts formation links until the defender's next activation. See [experimental rules](docs/COMBAT_RULES.md#experimental-skirmish-tactics).

**v0.0.7 - Mercenary Commands and Delegated AI** adds [individual orders](#mercenary-orders) in skirmishes. See the [release notes](CHANGELOG.md) for verification and limitations.

**Tactical Awareness** includes movement previews. Press **1** or choose **Move**, then hover a reachable hex. The sidebar shows remaining AP, stamina, fatigue and affordable actions. Numbered arrows link visible archers to their individual cover penalties. Gold means partial cover and red means exposed. Red hex borders mark known Spearwalls. The first reaction stops the route, so the preview charges only through that step. New contacts may interrupt movement sooner. Right-click to cancel.

Start Play.cmd and choose Skirmish (K) or Duel (D). Skirmish setup starts with your left-hand loadout alongside an archer against a spearman and an axeman. The opponent picker in the duel armoury applies to duels only.

This is a Windows source release for Python 3.12. See [release notes](CHANGELOG.md), [combat rules](docs/COMBAT_RULES.md) and [development plans](plans/README.md). Campaign saves and a standalone executable are still planned.

## Install and play

Install Python 3.12 for Windows. Download or clone the repository and open PowerShell in its root folder. Keep the full folder together so the game can find the data files.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\Play.cmd
```

If the Python launcher is unavailable, replace `py -3.12` with the path to your Python interpreter. Installation needs package access. Once installed, double-click **Play.cmd** to play offline.

## Main menu

Use the mouse or arrow keys and Enter. Esc or right-click goes back and opens quit confirmation at the title. The Field Manual covers combat, squad commands and morale. Settings control the title embers and the skirmish sound and battle playback speed. Select **Save settings** to keep these preferences on this computer.

Skirmish opens the squad editor. Duel opens the armoury. During a duel or skirmish, Esc opens Game Paused. Choose Continue Game or press Esc again to resume. Click **Menu / Esc** for the same pause menu. The Esc button on menu pages goes back. Exit Game asks for confirmation before closing to desktop and discarding the battle. Tab returns from a duel to the armoury, where Esc returns to the title. Tab leaves a skirmish for its setup screen. Tab again returns to wherever you opened the editor.

## Stamina and turn order

A higher initiative acts earlier. Resolve, equipment and a seeded roll set the order at deployment. An enemy can open a duel. Inspect the initiative number (I) on portraits and the breakdown in the skirmish sidebar.

**Keyboard shortcuts.** Open Settings from the title or pause menu. Choose Key bindings, select a battle action, press an unused letter or Space and choose Save keys. X is an additional Move shortcut. The number keys 1-6 and menu controls stay fixed. Esc cancels capture. Restore defaults followed by Save keys resets the saved shortcuts. Both save buttons store the current shortcuts, playback speed, sound and embers in `%LOCALAPPDATA%/CarrionCompany/settings.json`. These settings do not save a battle.

**After battle.** The skirmish report groups stable fighter IDs by side and shows remaining HP, actual HP dealt, kills and final blows. Lost includes routed exits and enemies allowed to flee. Press L for the complete combat log. R repeats the same deployment, N advances the seed and B accepts a seed. A duel rematch uses a new seed. Orders, effects, history and playback progress reset. Speed, mute and key choices carry over.

The stamina bar changes colour as fatigue builds. Read S as stamina on action icons. Hover a route or attack to compare AP and STA costs. Accuracy begins to drop at 73% stamina. Press **T** or click the crescent to rest for up to 30 STA and end the turn. Space instead restores 2 STA per unused AP. Everyone recovers 10 STA at activation. See [combat rules](docs/COMBAT_RULES.md#stamina-and-resolve).

## Using cover

Select an archer in a skirmish on any of the five new maps. Press **2** for Shoot or **3** for Long Shot and hover a visible enemy. A half shield marks a fence on the last edge into the target hex. A full shield marks broken cart debris under the target. The number is the accuracy penalty in percentage points. A crossed arrow means the shot is blocked or beyond personal sight.

Move sideways to shoot around a fence or uphill to halve the penalty. A gold impact and a combat log message show when cover stops an arrow that would otherwise have hit. See [combat rules](docs/COMBAT_RULES.md#partial-cover).

**Try a repeatable cover interception.** In Skirmish, set up four default Archers on each side. Select Crow's End Village and seed 3. Press V to watch the AI before issuing orders. In round 4 a wreck stops a Long Shot. See the [playtest scenario](plans/MAP-02.md#reproducible-spectator-demo).

## Mercenary orders

In Skirmish, click a friendly portrait or fighter. If targeting a move, right-click first. Press **P** to pause while planning. Assigning a job delegates the inspected fighter immediately. The next decision uses the new order and any action already committed finishes normally.

| Order | What happens |
|---|---|
| Hold | Anchor the current hex. Attack, brace, guard or recover there. Returning after displacement costs normal movement. |
| Protect | Click a different ally on the field or in the queue. Play waits for the selection. Right-click or Esc cancels. The protector tries to screen that ally and leave bow shots open. If the ally dies or exits, the protector returns to autonomous AI. |
| Advance | Attack in reach or close on a visible target. Prefer moves that leave an attack available and avoid known Spearwall reactions. Scout when no enemy is visible. |
| Clear | Remove the job and leave the fighter on autonomous AI. |

**D** toggles individual delegation. Taking control clears the order. **V** delegates the whole company while retaining current jobs. Press V again to take everyone back and clear their jobs. A routed fighter flees regardless of orders. Restarting resets assignments. Inspect a fighter to see their job and latest decision. **L** opens the log.

Try a spearman, an archer and an axeman. Assign the spearman to Protect the archer, then move the axeman yourself. Change the spearman to Hold to stop following the archer.

## First skirmish

Both modes project the combat elevations onto a fixed-angle battlefield. Water sits at −1, grass, mud and woods at 0, and ridges at +1. In skirmishes, use the wheel to zoom around the pointer, drag with the middle button to pan, press C to centre the active unit and Home to fit the map. Hover a tile to see its elevation. The camera follows an off-screen actor at a turn change.

Press K in the armoury to configure 1–8 soldiers per side. Use + to add a soldier and − to remove the selected one. Click any row on either side and use the four fields below it to change class, weapon, armour and shield. Changing class resets the kit. Bows occupy both hands and enemy bosses keep fixed gear. Press Enter to choose a battlefield. Use the arrow keys or click a preset, N for a new seed, Enter to deploy and Tab to return. Random resolves to one of the five maps. Classic keeps the old terrain and full visibility. Tab from combat returns to the same setup. Tab again leaves the editor and discards the squads.

The gold NOW portrait stays pinned on the left. Click it to cancel targeting and focus the acting fighter. NEXT acts immediately afterward, and +2 acts two turns from now. A gold divider marks the next round. Fallen fighters leave the queue. Use the wheel over the portraits or the side arrows to browse longer queues. Clicking another portrait focuses that fighter for inspection without changing turns or spending AP. Choose an action, then click the destination or enemy on the field. Hover an enemy to preview the selected attack.

| Control | Effect |
|---|---|
| 1, 2/A, 3/S | Choose movement, attack or skill |
| 4/G, 5/Space, 6/W | Guard, end turn or brace with spear |
| Right click | Cancel targeting |
| Esc | Pause menu. In seed entry or a pursuit prompt, dismiss that prompt first. |
| D / V | Toggle AI for the inspected ally / whole company |
| P / F / M | Pause, cycle 1x/2x/4x, mute |
| L / mouse wheel | Open log / scroll |
| R / N / B | Restart same field, next seed, enter seed then Enter |
| Tab | Return to squad setup |

A white flag unfurls as morale falls. See [morale rules](docs/COMBAT_RULES.md#morale-and-squad-turns). Seeds recreate the battlefield. Combat replay also requires the same starting kit and commands.

## First duel

Choose your class first. Changing class restores its default gear. Click a row to cycle choices or right-click to reverse. Your weapon determines your skill. Bows need both hands. A short sword needs an intact shield for Shield Bash.

Press **Enter** to begin. Your fighter has a teal ring. Move by clicking a highlighted hex. Spend 4 AP to attack within reach. Hover over an action for its forecast or either fighter's panel for equipment details. Under 2 AP ends your turn automatically.

| Control | Action |
|---|---|
| 1 | Toggle move mode to select a hex behind a fighter |
| 2 or A | Basic weapon attack |
| 3 or S | Weapon skill |
| 4 or G | Guard and end turn |
| 5 or Space | End turn |
| 6 or W | Spearwall costs 6 AP and 18 STA. Keep 5 STA in reserve per reaction. Guard or end turn. Each approach has a 90% hit chance and an independent 70% chance to push back one hex. |
| L | Toggle the scrollable battle log |
| Wheel, arrow keys or right drag | Zoom or pan |
| F / C | Fit the map / centre on your fighter |
| Tab / R / Esc | Equipment / rematch / pause |

A climb doubles the destination AP cost. Downhill hits deal 1.5× damage. A bow has 40% accuracy for Shoot and 90% for Long Shot. See [combat rules](docs/COMBAT_RULES.md) for shield blocks, armour, wounds and skill timing.

## Custom enemy - Fen Warden
The armoury starts with the Fen Warden. Cycle the enemy class to choose the Tithebreaker or a regular unit. Edit data/fen_warden.json, save, and press F5 in the armoury to reload and select the Warden. A failed reload preserves the last valid design. A failed startup load uses built-in defaults. Active duels keep their original settings.

- hp accepts 1 to 99. rage_bonus accepts 0 to 9 and increases base damage at half HP or below.
- weapon accepts Sword, Short sword, Axe or Mace. Weapon choice also sets skill and animation.
- armour accepts Unarmoured, Gambeson, Leather, Chainmail, Brigandine or Plate.
- shield accepts Wood, Iron or None. Short sword requires a shield.
- cloak, shadow, trim, mask and glow use #RRGGBB colours. antlers accepts true or false.
- crest is a 7 by 7 pixel design. Each string is a row. Use # for a painted pixel and . for empty space.

Live poses use the saved settings after reload. To refresh the separate PNG exports, run .\.venv\Scripts\python.exe tools/export_sprites.py from the repository root.

## Development and verification

Install the development extras in the same environment. Run these commands from the project root.

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check .
```

- [Game design](docs/GAME_DESIGN.md), [architecture](docs/ARCHITECTURE.md) and [AI](docs/AI_DESIGN.md)
- [Art direction](docs/ART_DIRECTION.md) and [asset register](assets/README.md)
- [Roadmap](ROADMAP.md), [world design](docs/WORLD_SIMULATION.md) and [development log](log.md)
- [Contributor instructions](AGENTS.md) and [agent directory](docs/TEAM.md)

## Browser preview (experimental)

Double-click PlayBrowser.cmd with Python 3.12 installed. It installs Pygbag if missing.
Keep the terminal open, visit http://localhost:8000 and click the canvas. Stop with Ctrl+C.
Package installation and initial browser runtime downloads require internet access.
Play.cmd still runs the desktop game.

For a static hosting package, run from the project root in PowerShell

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[web]"
.\.venv\Scripts\python.exe tools\build_web.py
```

The builder stages Python sources, battle data, menu art, skill icons and baked models
in a temporary directory. Local concept art is omitted. Serve the extracted contents
of dist/carrion-web.zip over HTTP, keeping index.html at the site root.
Browser settings are saved explicitly per origin. Clearing site data removes them.
Leaving a battle through the pause menu discards it. No campaign saves are included.
Browser acceptance is pending (WEB-01).

## Experimental Rust backend on desktop

From the checkout in PowerShell, run

~~~powershell
& ~/.cargo/bin/cargo.exe build --release --offline --manifest-path rust/Cargo.toml
$env:CARRION_RUST = "1"
.\.venv\Scripts\python.exe main.py
Remove-Item Env:CARRION_RUST
~~~

Run the desktop smoke check with `.venv/Scripts/python.exe rust/desktop_check.py`. It uses temporary settings and dummy SDL drivers.

Rebuild after changing Rust or its Python adapter. The setting applies to the current shell. Python remains the default and runs the browser build. See docs/ARCHITECTURE.md for differential tests.

### Vercel

Deploy from the repository root. vercel.json selects the Other preset, installs Pygbag 0.9.3 and publishes the extracted browser game from dist/site. Check the title screen and /carrion.apk after deployment.
