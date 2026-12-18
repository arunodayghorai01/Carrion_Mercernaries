# Blood and Mud

**[Future features and development notes](docs/FUTURE_FEATURES.md)** contains the feature queue, dependencies, acceptance checks and open design decisions. Use this roadmap for milestone order.

## Current phase - v0.0.2-dev First Skirmish
The duel retains the fixed map. First Skirmish adds a separate seeded skirmish for 1–8 soldiers per side with morale, delegation and playback. 6v8 deployment is playable. Stamina and release checks remain open.

## First playable battle
1. [x] **Headless duel** — Two adjacent soldiers can attack or wait. Reject invalid moves without changing state. Replay a fixed command log twice and compare events.
2. [ ] **Field** — Generate a connected 20×16 battlefield. Draw terrain, pan, zoom and select edge hexes accurately.
3. [ ] **Company** — Deploy six mercenaries and eight bandits. Introduce sword, axe, spear, bow and shield. Show AP, armour, stamina, morale and casualties.
4. [ ] **Autonomy** — Toggle friendly AI at a decision boundary. Run 100 seeded spectator battles with a turn cap. Save any stalls for review.
5. [ ] **Presentation** — Animate movement, attacks, impact and death. Verify pause and speed changes preserve outcomes. Add battle log, sound and results screen.
6. [ ] **Release check** — Start, finish and restart a battle offline. Compare direct and spectator controls. Measure frame times at 1080p.

## Campaign sequence
v0.2 squad tactics → v0.3 lasting injuries and gear → v0.4 recruitment and camp → v0.5 travel → v0.6 contracts and economy → v0.7 memories → v0.8 factions → v0.9 fortress → v1.0 campaign polish.

See [Wounds of War — status effects](docs/STATUS_EFFECTS.md) for deferred v0.3 injury, resistance and recovery ideas.

Reassess scope after the first playable battle.
