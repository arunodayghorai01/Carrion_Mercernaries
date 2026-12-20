# Character sprites

All playable fighters and the Tithebreaker are drawn by the project renderer. The original supplied reference at sprites/peasant.png is retained for provenance only. It is unused at runtime and excluded from the new sprite set.

The transparent sheets in sprites/original come from tools/export_sprites.py. Rebuild with .\.venv\Scripts\python.exe tools/export_sprites.py from the project root.

Each sheet has 16 columns and 8 rows. Each frame is 384 by 192 pixels, with the feet anchored at (114, 155). Rows are idle, walk, attack, weapon skill, guard, shield lost, wounded and defeated. These are sampled poses. Some rows repeat when no state changes apply. Mace depicts a swordsman with the mace equipped. The game draws live layers to support alternate equipment, directions and attack distances.
Fen Warden shares the boss animation rig and uses data/fen_warden.json. See the project README for editable fields.

## Battlefield scenery

[Model source, rights and asset anchors](environment/models/README.md) cover the original procedural battlefield models and baked sprites.
