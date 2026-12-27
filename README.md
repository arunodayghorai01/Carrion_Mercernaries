# The Carrion Company
*Men die. Companies endure.*

**Campaign camera** - Scroll over the map to zoom, drag with the right or middle mouse button to pan, Home to follow the company and 0 to see the region. Departing also resumes follow mode.

**Campaign preview [C]** opens Blackwater Vale. Click a town or use arrow keys. F switches between fastest and toll-free routes. Enter departs, Space pauses, 1/2/3 choose 1x/2x/4x. X clears a plan or requests a stop at the next town. B buys up to 18 rations for 10 crowns, or works 12 hours when short of gold. On the desktop map M opens the pause menu. Esc offers exit choices when progress is unsaved. S saves to an automatic slot and leaves, L leaves without saving, F6 opens the save picker and Esc resumes the map. Press Space to resume a paused route. On the regional map a hollow marker shows where a patrol was last seen during travel. The age label fades and expires after 24 hours. Travelled ground stays lighter than unfamiliar terrain on the overview. Towns and routes remain selectable. Accept The Red Sash in Eastbank to mark its search road with dashes on the overview. Travel costs one ration per hour. At the desktop title F6 browses saves without allowing writes. Desktop Continue [R] loads the most recent readable save paused. Confirm again if a journey is already open. Arrival, successful resupply and changes made in town or at the road trader rotate three automatic saves. Browsing leaves those saves untouched. F6 browses manual, quick and automatic saves. Only manual slots can be replaced here. N creates a named save (type up to 24 characters and press Enter). Browse with Left/Right, S replaces, Enter loads, Y confirms and Esc cancels. Desktop map quicksave uses F5 and quickload uses F9. Confirm with Y or cancel with Esc. Return from town to the map first. Loading resumes paused at the last simulation step. Press Space to continue travelling. Browser M opens the pause menu. There S saves to the automatic slot and leaves, T leaves without saving and L asks to load the quicksave. On the browser map press S to quicksave or L to load, then Y to confirm. After refresh open Campaign and press L for your quicksave or A for the latest automatic checkpoint, then Y. I imports a save and O exports one. Saves use IndexedDB in this browser profile and site only. Clearing site data removes them.

**Party movement** - Left-click dry ground to march immediately. Click again to redirect, Space to pause or resume and X to halt. Select a town from the wilderness to enter it. Cross-country routes take public bridges. After 40 map units of movement the company consumes one ration and advances an hour. Entering town rounds up the last partial hour. With no food the party automatically forages for six hours to gain four rations. From town, select another town to plan a road journey or click an outgoing road for an hourly halt.

**Scouting** - The gold circle shows company sight. Known towns remain on the map. Visible patrols display their own circles. A question mark means the gang has not spotted you. An exclamation mark warns that it has. Night reduces sight to 60 percent for everyone. Road encounters occur on crossing. Off-road patrols intercept within 45 percent of their sight radius on the same bank.

**Bandits** patrol six roads. Dunmere to Greyford and Highwatch to Eastbank are unguarded. Red markers show patrols. Fight [F] or evade [E] for three hours. Tab returns from battle or withdraws early. Victory removes the patrol and pays its bounty. Defeat, a draw or withdrawal costs up to 20 crowns. Space resumes the journey. Available soldiers deploy with their assigned equipment. Reserves stay behind.

**v0.1.0-dev** includes a [150-battle baseline and 1080p benchmark](docs/BATTLE_BASELINE.md). Facing, formations and tactical reactions are active in every skirmish.

On named battlefields, automated fighters and allies under Advance can take cover while keeping a useful attack. Archers try to disengage behind allies and Protect keeps clear shooting lanes open. See the [AI comparison](docs/BATTLE_BASELINE.md#a1-and-a2-comparison).

**Environment preview.** Try Merchant's Road with seed 3 for textured trees, wagon tracks, a covered wagon, a wreck and a burned house. The [model source and rebuild instructions](assets/environment/models/README.md) are included.

**A3 stamina trial** adds fatigue-aware melee attacks and scouting. Cleave now costs 21 STA. See the [paired battle results](docs/BATTLE_BASELINE.md#a3-stamina-and-casualties) for the casualty investigation.

Press **Q**, then click a direction or press **1-6** clockwise from east to pivot for 1 AP. Right-click cancels. Facing arrows show each fighter's front. Hover an attack to see the approach angle, hit chance and shield protection. In every skirmish, moving from a hex next to an eligible enemy melee fighter provokes a strike before the step, even when circling. Fleeing also provokes a strike. Hit or miss, the mover stays on the threatened hex for the rest of this activation. Each fighter gets one opportunity strike between activations. Adjacent matching allies form blue Shield Wall or gold Spear Line links. Side attacks deal 1.15x power and rear attacks deal 1.5x before mitigation. Both cause extra morale changes on HP damage. A rear wound also disrupts formation links until the defender's next activation. See [experimental rules](docs/COMBAT_RULES.md#experimental-skirmish-tactics).

**v0.0.7 - Mercenary Commands and Delegated AI** introduced [individual orders](#auto-battle-testing), now available through the test launcher. See the [release notes](CHANGELOG.md) for verification and limitations.

**Battle controls.** The bottom tray shows five cards. Use the mouse wheel over the cards, the brass arrows or Page Up / Page Down to scroll. Spearwall appears for spears, Turn appears with Tactics enabled, and Inspect opens the details panel. End Turn stays fixed. Number keys and saved bindings still activate the same commands regardless of scroll position. The wheel over the map zooms, and over portraits it scrolls initiative. Click Details or another portrait to inspect a fighter. Close with Esc. R restarts the deployment.

[Battle HUD](docs/skirmish-hud.png) · [Scrolled tray at 800×450](docs/skirmish-tray.png)

**Tactical Awareness** includes movement previews. Press **1** or choose **Move**, then hover a reachable hex. Open Details while Move is selected and hover a route to see remaining AP, stamina, fatigue and affordable actions. Numbered arrows link visible archers to their individual cover penalties. Gold means partial cover and red means exposed. Red hex borders mark known Spearwalls. The first reaction stops the route, so the preview charges only through that step. New contacts may interrupt movement sooner. Right-click to cancel.

Start Play.cmd and choose Skirmish (K). Your swordsman and archer face a spearman and an axeman by default.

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

Skirmish opens the squad editor. Esc pauses battle. Tab returns to setup and Tab again returns to the title.

## Stamina and turn order

A higher initiative acts earlier. Resolve, equipment and a seeded roll set the order at deployment. An enemy can act first. Hover a portrait for initiative and open Details for the breakdown.

**Keyboard shortcuts.** Open Settings from the title or pause menu. Choose Key bindings, select a battle action, press an unused letter or Space and choose Save keys. X is an additional Move shortcut. The number keys 1-6 and menu controls stay fixed. Esc cancels capture. Restore defaults followed by Save keys resets the saved shortcuts. Both save buttons store the current shortcuts, playback speed, sound and embers in `%LOCALAPPDATA%/CarrionCompany/settings.json`. These settings do not save a battle.

**After battle.** The skirmish report groups stable fighter IDs by side and shows remaining HP, actual HP dealt, kills and final blows. Lost includes routed exits and enemies allowed to flee. Press L for the complete combat log. R repeats the same deployment, N advances the seed and B accepts a seed. Orders, effects, history and playback progress reset. Speed, mute and key choices carry over.

The stamina bar changes colour as fatigue builds. Read S as stamina on action icons. Hover a route or attack to compare AP and STA costs. Accuracy begins to drop at 73% stamina. Press **T** or click the crescent to rest for up to 30 STA and end the turn. Space instead restores 2 STA per unused AP. Everyone recovers 10 STA at activation. See [combat rules](docs/COMBAT_RULES.md#stamina-and-resolve).

## Using cover

Select an archer in a skirmish on any of the five new maps. Press **2** for Shoot or **3** for Long Shot and hover a visible enemy. A half shield marks a fence on the last edge into the target hex. A full shield marks broken cart debris under the target. The number is the accuracy penalty in percentage points. A crossed arrow means the shot is blocked or beyond personal sight.

Move sideways to shoot around a fence or uphill to halve the penalty. A gold impact and a combat log message show when cover stops an arrow that would otherwise have hit. See [combat rules](docs/COMBAT_RULES.md#partial-cover).

**Try a repeatable cover interception.** In Skirmish, set up four default Archers on each side. Select Crow's End Village and seed 3. Press V to watch the AI before issuing orders. In round 4 a wreck stops a Long Shot. See the [playtest scenario](plans/MAP-02.md#reproducible-spectator-demo).

## Auto-battle testing

Launch **TestAutoBattle.cmd** on Windows. Start a skirmish and press **V** after deployment to watch both teams fight. Press **V** again to resume manual play. **P** pauses and **F** cycles playback speed. The launcher sets CARRION_TEST_AUTOBATTLE=1 for its own session only. Normal play and browser builds hide the order buttons and disable D/V delegation.

### Mercenary orders (test launcher only)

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

Both modes project the combat elevations onto a fixed-angle battlefield. Water sits at −1, grass, mud and woods at 0, and ridges at +1. In skirmishes, use the wheel to zoom around the pointer, drag with the left or middle button to pan, press C to centre the active unit and Home to fit the map. Hover a tile to see its elevation. In either battle mode, left-click to act or drag six logical pixels to pan without issuing an order. The acting fighter bobs above a gold ring while idle. The camera follows an off-screen actor at a turn change.

Press K in the armoury to configure 1–8 soldiers per side. Use + to add a soldier and − to remove the selected one. Click any row on either side and use the four fields below it to change class, weapon, armour and shield. Changing class resets the kit. Bows occupy both hands and enemy bosses keep fixed gear. Press Enter to choose a battlefield. Use the arrow keys or click a preset, N for a new seed, Enter to deploy and Tab to return. Random resolves to one of the five maps. Classic keeps the old terrain and full visibility. Tab from combat returns to the same setup. Tab again leaves the editor and discards the squads.

The gold NOW portrait stays pinned on the left. Click it to cancel targeting and focus the acting fighter. NEXT acts immediately afterward, and +2 acts two turns from now. A gold divider marks the next round. Fallen fighters leave the queue. Use the wheel over the portraits or the side arrows to browse longer queues. Clicking another portrait focuses that fighter for inspection without changing turns or spending AP. Choose an action, then click the destination or enemy on the field. Hover an enemy to preview the selected attack.

| Control | Effect |
|---|---|
| 1, 2/A, 3/S | Choose movement, attack or skill |
| 4/G, 5/Space, 6/W | Guard, end turn or brace with spear |
| Right click | Cancel targeting |
| Esc | Pause menu. In seed entry or a pursuit prompt, dismiss that prompt first. |
| P / F / M | Pause, cycle 1x/2x/4x, mute |
| L / mouse wheel | Open log / scroll |
| R / N / B | Restart same field, next seed, enter seed then Enter |
| Tab | Return to squad setup |

A white flag unfurls as morale falls. See [morale rules](docs/COMBAT_RULES.md#morale-and-squad-turns). Seeds recreate the battlefield. Combat replay also requires the same starting kit and commands.

## Squad equipment

Choose your class first. Changing class restores its default gear. Click a row to cycle choices or right-click to reverse. Your weapon determines your skill. Swordsmen start with a Claymore. Claymores and bows require both hands and remove any shield. A short sword needs an intact shield for Shield Bash.

A climb doubles the destination AP cost. Downhill hits deal 1.5× damage. Archers shoot over allies without penalty. Shoot and Long Shot start at 40% and 90%, rising to 50% and 100% from higher ground. Any adjacent enemy reduces final aim by 70% once. Press M to mute the [combat sound bank](assets/audio/README.md). See [combat rules](docs/COMBAT_RULES.md) for shield blocks, armour, wounds and skill timing.

## Custom enemy - Fen Warden
Edit data/fen_warden.json before starting the game. Invalid startup data falls back to built-in defaults.

- hp accepts 1 to 99. rage_bonus accepts 0 to 9 and increases base damage at half HP or below.
- weapon accepts Claymore (legacy Sword), Short sword, Axe or Mace. Weapon choice also sets skill and animation.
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

### Vercel

Deploy from the repository root with vercel.json included. The Other preset builds
the browser version with Pygbag 0.9.3 and publishes only the extracted dist/site
directory. main.py is the game entry point. No Python web function is needed.
The build needs the Pygbag CDN for the default template and favicon. After deploy,
check that / loads the title screen and /carrion.apk serves the game archive.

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

## Blackwater Vale town prototype

Launch Play.cmd and press C, then T at a settlement. Click a service, press its number or use Up, Down and Enter. Esc returns one level and restores the previous selection. Hire Ines or Beric at Dunmere's Black Reed, buy two linen bundles, accept The Sealed Roll and leave. Press X then Right to select Greyford from Dunmere and Enter to depart. Press T at arrival, collect the fee within eight hours of acceptance and sell the linen. Rest until 06:00 costs two rations and triggers payroll. Wages accrue at dawn and are collected when off a road itinerary. Recruits join future ambushes. Quicksaves retain hires, injuries and reserves. Review individual favors under Company. Open the journal with J for the Greyford road report. See plans/CAMPAIGN-PROGRESS.md.

At a market, choose Baskets and rations, then Trade rations. A bundle contains six rations. Buying costs four crowns and selling earns two. Your food counter holds 36 rations. The preview shows the resulting balance or explains why the merchant cannot complete the trade. Each town restocks one bundle at dawn until it has six. The road trader keeps the same food supply between trades. The map provision action remains available.

**Charcoal for the Wall** opens at Greyford. Accept the escort, take the direct Highwatch road and collect the fee at Highwatch. Cross-country movement leaves the wagon behind. Victory protects the full 30 crowns. After evasion, withdrawal, defeat or a draw, recover the remaining cargo at Highwatch for 15. Open J to check the contract.

### Desktop campaign transfer

From the project root, export the latest compatible save to a new file or import a validated snapshot into a new manual slot. Existing destinations are refused. On the browser campaign map press O to export the current journey or I to import a JSON save. Confirm with Y, then use the browser dialog. Import resumes paused and leaves the quicksave untouched until you save with S.

```powershell
.\.venv\Scripts\python.exe tools\campaign_transfer.py export vale.json
.\.venv\Scripts\python.exe tools\campaign_transfer.py import vale.json "Return to Greyford"
```

## The Empty Ferry

Accept the rescue at Eastbank. Find the ferryman at Saltwick after defeating the Red Sashes or pay 12 crowns to free him. Return to Eastbank for 20 crowns and a restored ferry. The crossing to Greyford costs 14 crowns and six rations. Six hours pass without road patrols. Wages and deadlines still apply. Clear warrants at both ends first. These terms are provisional.

## False Weights

In Greyford, open False Weights after delivery to investigate a discrepancy in two ledgers. With an unpaid closed job, a rumour appears from day two and at least 24 hours after acceptance. Expose the guild for a town hall lead, or take 16 crowns and lose one Greyford standing for a fence lead. Timing and payment are provisional. Follow-up quests remain pending.

## Follow the False Weights lead

At Greyford use town slot 2, then the contact shown on the completed case. Exposing the guild opens Two Banks, One Ford. Favouring the guild grants one guild reputation and refunds six crowns on each Greyford-Eastbank bridge entry. Funding a truce costs six crowns and refunds the whole toll for 24 hours. Bring the full toll up front.

Taking hush money instead opens Silk Under Salt. Reserve one pack space and bring the cargo to Eastbank. Choose Customs in town. Confessing surrenders the silk with existing warrants unchanged. Smuggling pays 22 crowns, adds one local heat and costs one local standing. All terms are provisional.

Open J to check the active Greyford objective. Neither follow-up has a deadline. Before settlement, return to the issuer in Greyford to abandon without pay or penalty. Confirming this closes the job permanently and returns any hidden silk. The original False Weights decision stands.

## Ash Beneath the Pines

Accept the survey in Ashmill and travel off-road to the pines inside the gold ring northeast of town. Check the journal under Greyford road report. After locating the tower, return to Ashmill to sell the route for 18 crowns or share it with travellers for one local standing. The placement and rewards are provisional.

## The Third Bell

Saltwick offers a voluntary defence until the next 06:00. Assign Watch on both camp shifts before choosing to hold. Press T during the second watch to finish or leave. Alternatively spend four extra rations and escort residents to Ashmill. Report there by dawn, allowing seven road hours plus any delays. Success pays 26 crowns and one Saltwick standing. Leaving early or missing dawn forfeits the fee. Ordinary town rest remains peaceful. Terms are provisional.

## A Ring in the Mud

Accept the request at Highwatch, then search the Eastbank quay with one pack space free. Return the seal in Highwatch for 20 crowns or submit it to the town hall for one local standing. Evidence does not settle guilt or succession. The route and rewards are provisional.

## Grain Through the Lines

During the Greyford siege or occupation, accept the request in Dunmere. Deliver six rations as one grain bundle in Greyford before relief. Giving it to residents adds one town bundle and one standing. Selling to occupiers instead draws 12 crowns from local funds and costs one standing. These provisional terms do not change the linen objective.

While travelling press J, then 1-9 or click an entry to read a report. The Sealed Roll also tracks the linked Greyford case. Esc closes the journal with travel paused.
