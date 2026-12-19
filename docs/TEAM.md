# Project agents

Example request — “Use tactical_ai to evaluate three legal moves. Ask qa to verify the outcome independently.”

| Role | Codename | Scope |
|---|---|---|
| [architect](../.codex/agents/architect.toml) | Steward | Define shared interfaces, plan milestones and integrate changes |
| [planner](../.codex/agents/planner.toml) | Quartermaster | Maintain [development plans](../plans/README.md), review decisions and track acceptance evidence |
| [engine](../.codex/agents/engine.toml) | Smith | Build input, timing, state and save infrastructure |
| [renderer](../.codex/agents/renderer.toml) | Illusionist | Render isometric hexes and animate sprites from events |
| [combat](../.codex/agents/combat.toml) | Warmaster | Resolve combat commands, AP, hits and morale |
| [tactical_ai](../.codex/agents/tactical_ai.toml) | Strategist | Implement friendly and enemy tactics and pathfinding |
| [characters](../.codex/agents/characters.toml) | Chronicler | Model personality, memories and lasting injuries using stable IDs |
| [artist](../.codex/agents/artist.toml) | Artisan | Create original pixel art and modular sprite sheets |
| [interface](../.codex/agents/interface.toml) | Scribe | Build accessible HUD, menus and controls |
| [world](../.codex/agents/world.toml) | Cartographer | Generate seeded terrain and settlements |
| [campaign](../.codex/agents/campaign.toml) | Treasurer | Simulate contracts, factions, supplies and fortress growth |
| [audio](../.codex/agents/audio.toml) | Minstrel | Map events to sound and music |
| [qa](../.codex/agents/qa.toml) | Inquisitor | Independently reproduce defects and write regression tests |
| [performance](../.codex/agents/performance.toml) | Alchemist | Profile rendering and simulation separately |

Profiles inherit session settings. Ownership guides collaboration and does not enforce access.
