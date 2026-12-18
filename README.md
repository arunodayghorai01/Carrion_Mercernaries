# The Carrion Company
*Men die. Companies endure.*

**v0.0.1 · Iron and Blood** is an offline, single-player tactical duel for Windows. Equip two fighters, use terrain to gain the advantage and fight a computer-controlled opponent on a 20 × 16 hex field.

This source release includes the playable duel, tests and sprite exporter. Squad battles, campaign saves and the living world are planned. See the [release notes](CHANGELOG.md) and [feature checklist](docs/FUTURE_FEATURES.md).

## Install and play

Install Python 3.12 for Windows. Download or clone the repository and open PowerShell in its root folder. Keep the full folder together so the game can find the data files.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\Play.cmd
```

If the Python launcher is unavailable, replace `py -3.12` with the path to your Python interpreter. Installation needs package access. Once installed, double-click **Play.cmd** to play offline.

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
| 6 or W | Spearwall locks your current hex for 6 AP. Guard or end turn. Each approach has a 90% hit chance and an independent 70% chance to push back one hex. |
| L | Toggle the scrollable battle log |
| Wheel, arrow keys or right drag | Zoom or pan |
| F / C | Fit the map / centre on your fighter |
| Tab / R / Esc | Equipment / rematch / exit |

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
