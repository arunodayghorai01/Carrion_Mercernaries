# UX-01 battle animation audit

22 December 2026 · Local Windows checkout · Headless Pygame

## Motion reference

![Sixteen battle poses rendered by the game](battle-motion.gif)

The sheet cycles through the same procedural poses used by the desktop game. Each tile shows a separate sample. The timing is slowed for inspection. Regenerate with tools/simulation/preview_animations.py in an environment with Pygame and Pillow. Pillow is only needed by the exporter.

## Opportunity attacks

A voluntary departure pauses on the threatened hex. Each eligible melee attacker swings in initiative order. Damage, shield wear, armour wear and recoil take effect visually at that attack’s contact frame. A survivor then takes the step. A lethal first swing cancels later attacks and movement. A previously visible attacker can finish its animation even if the casualty was the only observer. The bow exclusion is intentional.

![Three rows of opportunity attack samples](opportunity-frames.png)

Read each row left to right. The first shows a hit, a miss and departure. The second shows a shield block, damage and departure. The third shows one fatal swing and collapse. These are cropped frames from the game at 1280 × 720.

## Inventory

| Action or effect | Current presentation | Verification and limits |
|---|---|---|
| Short sword and Shield Bash | Slash and shield-first drive with a ring | Controlled basic and skill clips. The six AI battles used basic attacks only. |
| Claymore and Feint | Two-handed cut and high fake into a low thrust | Uses the original sword tracks and enlarged painted blade. Earlier clips show the former sword. |
| Spear and Long Thrust | Sliding shaft with longer reach on skill | Both exercised by AI and controlled clips |
| Axe and Cleave | Swing and overhead strike with impact rays | Both exercised by AI and controlled clips |
| Mace and Crush | Swing and heavy impact rings | Controlled clips only |
| Bow and Long Shot | Draw, release, flight, aim marker on skill and offset miss | Both exercised by AI. One cover interception. Fence and wreck variants need separate visual approval. |
| Boss and Fen Warden | Custom body, gear and rage appearance with attack tracks | Isolated attack tests only. Full encounter and rage transition still need inspection. |
| Opportunity | Melee weapon track, recoil, contact sound cue, damage, block and miss | Controlled cases for all five melee weapons and bow exclusion. Sword departures exercised in six directions at three speeds. |
| Spearwall | Brace, entry thrust, hit or miss, return step on pushback | Two controlled tactical cases with one and two defenders. Duel timing and six directions tested separately. Classic counter integration needs a dedicated visual case. |
| Walking and turning | Walking, sprint on paths of three or more steps, facing pivot | Route length selects a visual gait without changing AP or stamina. |
| Injury and panic | Limp at or below 25% HP or while bleeding. Routed movement takes priority. | Bleed droplets, equipment fragments and a panic cue supplement the body motion. |
| Idle, guard and recovery | Breathing, raised shield or weapon, rest, wait and exhausted slump | A fighter resting with fatigue AP at six or less slumps. The rules have no unconscious state. |
| Defensive reactions | Shield block, guarded melee parry, dodge, brace and stagger | A parry represents a guarded melee miss with a melee weapon. Other misses show a dodge. An intercepted arrow still strikes cover. |
| Morale and exits | Visible routed units panic and flee. Enemies spared at the end raise their hands and fade. | Yielding represents the existing allowed-to-flee result. |
| Defeat | Knee buckle, fall, settling dust and the original fallen frame in both modes | Both facing directions and both bosses checked against the final pose. |
| Bow recovery | Drawing hand reaches back and nocks another arrow after release | Cosmetic recovery inside the attack clip. No ammunition change. |

## Additional checks

The full Python suite passed 190 tests. The Rust-enabled animation, tactics and lifecycle subset passed 30 tests. A controlled lethal duel rendered 12 collapse frames at each of 1280x720 and 800x450 using a simulated display. Tests exercise shield and armour loss, pose progression, left and right landing frames, rest and a confirmed pursuit exit. The headless run does not measure physical display smoothness or browser frame pacing.

## Evidence

Six seeded 6v8 tactical simulations across five named maps and Classic produced 893 commands per backend. The sampler drew four frames for each of 32 action and outcome categories. Counts exclude duplicate outcome tags.

| Commands | Count |
|---|---:|
| Move | 461 |
| Guard / wait / pivot / brace | 96 / 83 / 24 / 3 |
| Sword strike / skill | 38 / 30 |
| Spear strike / skill | 43 / 18 |
| Bow strike / skill | 18 / 23 |
| Axe strike / skill | 23 / 17 |
| Short sword strike | 16 |

The AI runs did not trigger opportunity attacks. Controlled encounters cover them separately. The headless checks establish event order and frame changes. Physical display smoothness, hardware audio, live browser playback and physical small-window review remain open.

From the checkout with the development environment installed, run the following in PowerShell.

~~~powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_animations.py tests/test_tactics.py
$env:PYTHONPATH = "src;."
.\.venv\Scripts\python.exe tools/simulation/check_animations.py
~~~

## Sword grip review, 23 December 2026

![Claymore and short sword at double, native and reduced scale](sword-grips.png)

Original procedural leather gloves and cuffs live in src/carrion/rendering/hands.py. No additional external artwork. Fingers turn with the weapon. The Claymore support hand follows the same axis 12 sprite pixels behind the lead glove (15 for bosses). These are presentation offsets only. The preview shows idle poses in both directions and two attack phases.
