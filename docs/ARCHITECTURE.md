# Proposed architecture
Code lives in src/carrion. The package directories reserve ownership. The duel remains the two-body resolver. combat/skirmish.py owns the roster, map, named random streams, commands and activation order. The skirmish uses Duel with external turns for one targeted interaction at a time. ui/skirmish.py owns playback, input and synthesized audio. The following sections describe the longer-term design.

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
