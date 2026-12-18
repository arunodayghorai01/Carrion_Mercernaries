# Blood and Mud · visual guide
Muted earth, worn metal and restrained red. Keep faces and weapon silhouettes legible against wet terrain.

| Use | Colour |
|---|---|
| Iron shadow | #24252A |
| Wet earth | #594536 |
| Dry cloth | #A18A67 |
| Parchment | #E3D1A8 |
| Blood | #8D302B |

Start with transparent 96×96 PNG frames, foot pivot (48, 80) and four facings. Use nearest-neighbour scaling. Keep hex movement independent of facing count. Draw a single swordsman first. Check idle, walk, strike, impact and death before producing variants.

Layer rear gear, body, clothing, armour, head, helmet and foreground weapon by facing. Record pivot, facing, frame duration and impact frame. Check shield clipping and foot sliding. Distinguish allies with both shape and colour. Target 1920×1080 and check at 1280×720.
Attack tracks live in src/carrion/animation/attacks.py. Animate torso, weapon, stance and offhand separately. The contact fraction controls the visual transition from pre-hit equipment and HP to the resolved result. Use the same timing for both sides.
The Tithebreaker wears a broken crown, bone mask and wine-red standard. The split crown shield uses the same emblem in stance, guard and attack. See assets/README.md for the export format.
