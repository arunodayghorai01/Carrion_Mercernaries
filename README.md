# Carrion_Mercernaries
Solo Game Dev

# The Carrion Company
*Men die. Companies endure.*

Playable duel · Python 3.12 · Pygame-ce · Windows

Start with the [game design](docs/GAME_DESIGN.md), [roadmap](ROADMAP.md) and [agent directory](docs/TEAM.md). Double-click Play.cmd on Windows to start the duel.

## Duel controls
Pick one unit per side and press Enter. Tab returns to selection and R replays the same matchup. The teal ring marks your fighter. Click a highlighted hex to move (2-6 AP per step). Click the enemy within range or press A to strike (4 AP). G guards and ends the turn, Space ends it without guarding. At zero AP the enemy acts automatically. R restarts and Esc exits.

Scroll to zoom, drag with the right mouse button or use arrow keys to pan. F fits the field. C returns to your unit. The fixed 20 by 16 board has 24 rocks and 296 traversable spaces.

## Windows setup
From the repository root in PowerShell, run the first two lines for a fresh checkout. An existing working .venv can skip them.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check .
```

If py is unavailable, use the full path to Python 3.12. Never copy .venv between machines.

## Development references
- [Workflow](AGENTS.md) and [architecture](docs/ARCHITECTURE.md)
- [Combat](docs/COMBAT_RULES.md) and [AI](docs/AI_DESIGN.md)
- [Visual direction](docs/ART_DIRECTION.md) and [asset register](assets/README.md)
- [World simulation](docs/WORLD_SIMULATION.md) and [changes](CHANGELOG.md)

Press S or click the named skill button. Hover to see costs, reach and effects. Skills recharge two rounds after use, even on a miss.
