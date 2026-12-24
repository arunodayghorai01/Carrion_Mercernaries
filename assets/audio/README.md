# UX-01 combat audio bank

The game ships 68 original procedural PCM WAVs in combat/ at 22,050 Hz mono. Generated with tools/bake_combat_audio.py (NumPy, fixed seeds), no external samples or third-party licenses. These are provisional effects, including synthetic vocal placeholders. The 15 external recordings below remain candidates only.

Each of the six weapons has four windup or release takes. Four variants each cover wood, iron, metal clash, plate, mail, breakage, body impact, intercepted arrow, step, pain and death. The presentation layer rotates takes per event, schedules contact from animation tracks and skips unavailable files. Replace a cue using the same filename and record source and rights here. Hardware mixing and voice quality need listening review.

## External recording shortlist

Reviewed Freesound metadata on 2026-12-23. No samples downloaded, auditioned or shipped. The skirmish uses the original bank above. Links lead to the source and preview. Durations refer to whole recordings. Verify each license on acquisition and keep creator, URL, license and edits with the resulting file.

| Proposed event | Source and creator | Seconds | Listed license |
|---|---|---:|---|
| Blade clash on parry | [Sword Clash, loudernoises](https://freesound.org/people/loudernoises/sounds/334169/) | 0.517 | CC0 |
| Iron shield block | [SHIELDHIT2, fonografico](https://freesound.org/people/fonografico/sounds/636102/) | 1.097 | CC0 |
| Alternate shield hits | [Sword hitting a shield, marchelonia](https://freesound.org/people/marchelonia/sounds/588277/) | 29.429 | CC0 |
| Wooden shield block | [Sword Hitting Wooden Shield, Goten151](https://freesound.org/people/Goten151/sounds/539725/) | 8.120 | CC BY 3.0 |
| Plate hit | [Plate Armor- Hit 4, sgossner](https://freesound.org/people/sgossner/sounds/209401/) | 0.771 | CC BY 4.0 |
| Alternate metal impacts | [Small plate hits, Olichite](https://freesound.org/people/Olichite/sounds/238897/) | 28.725 | CC0 |
| Wounded survivor | [Male Grunting In Pain, elynch0901](https://freesound.org/people/elynch0901/sounds/464486/) | 0.574 | CC0 |
| Lethal wound | [Male Death Scream, Thanra](https://freesound.org/people/Thanra/sounds/178313/) | 3.401 | CC0 |
| Swing or miss | [Swing Woosh, Jofae](https://freesound.org/people/Jofae/sounds/389590/) | 0.315 | CC0 |
| Body hit or mace thud | [Body hits, MuteLoops](https://freesound.org/people/MuteLoops/sounds/520943/) | 14.071 | CC0 |
| Wooden shield breaks | [Wood breaking, SoundCollectah](https://freesound.org/people/SoundCollectah/sounds/109359/) | 4.593 | CC0 |
| Bow release | [Bow release 3, Ali_6868](https://freesound.org/people/Ali_6868/sounds/384918/) | 1.000 | CC0 |
| Arrow lodging in wood | [Arrow wood impact, JoeDinesSound](https://freesound.org/people/JoeDinesSound/sounds/534956/) | 1.547 | CC0 |
| Armoured movement | [Knight footstep, Ali_6868](https://freesound.org/people/Ali_6868/sounds/384900/) | 1.000 | CC0 |
| Dirt movement | [Footsteps Dirt Road, HenKonen](https://freesound.org/people/HenKonen/sounds/682127/) | 3.529 | CC0 |

## Audition and implementation checks

- Credit both BY sources with title, creator, source, changes and applicable license link in game credits and distribution. [BY 3.0](https://creativecommons.org/licenses/by/3.0/) and [BY 4.0](https://creativecommons.org/licenses/by/4.0/). Prefer [CC0](https://creativecommons.org/publicdomain/zero/1.0/) when comparable.
- Isolate individual transients from longer takes. Compare blade, wood, metal and soft impacts at equal loudness. Keep multiple variations for repeated attacks.
- Trigger swing on windup and one material impact at contact. A miss gets no impact. Layer pain only on surviving HP loss. Death replaces pain. Never scream on retreat or escape.
- Test mute, hidden attacks, opportunity strikes, overlapping kills, accelerated playback, browser asset loading and missing-file fallback. Audition additional voices before selecting a final set.

## 2026-12-23 movement and voice mix

Walking plays only boot steps, including for chainmail. Mail remains available for actual armour hits. Steps have a softened attack and a delayed sole layer, with 240 ms between playback starts. The four pain and four death effects have lower pitch, shorter tails, reduced gain and low-pass filtering at 940 and 1130 Hz respectively. All twelve edited assets are derived from this project's original WAVs. Rebuild with tools/bake_combat_audio.py.

Additional external audition candidates, not distributed or auditioned here. Confirm licenses at acquisition.

- Joao_Janz, boots on dirt [1_2](https://freesound.org/people/Joao_Janz/sounds/504210/), [1_12](https://freesound.org/people/Joao_Janz/sounds/504217/), [1_27](https://freesound.org/people/Joao_Janz/sounds/504202/)
- micahlg, [male_hurt11](https://freesound.org/people/micahlg/sounds/413174/) and Kodack, [Male Grunts](https://freesound.org/people/Kodack/sounds/256603/)
- vmgraw, [GROANING](https://freesound.org/people/vmgraw/sounds/257706/)
