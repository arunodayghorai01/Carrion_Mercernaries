# UX-01 battle baseline | 19 December 2026

## What the 150 battles show

The larger squad won 84 of 100 uneven matches, 42 per deployment direction. Equal squads won 23 on the left and 27 on the right. These are outcomes for one repeating roster pattern. The extra two fighters also change class composition, so this cannot isolate the advantage of numbers or measure individual weapon strength.

| Left vs right | Wins L / R | Mean deaths | Mean routed exits | First death round, mean | Rounds, mean | Mean STA | Rest actions |
|---|---|---|---|---|---|---|---|
| 6v8 | 8 / 42 | 5.74 | 2.62 | 3.10 | 9.84 | 78.81% | 35 |
| 8v6 | 42 / 8 | 5.58 | 2.50 | 3.38 | 9.18 | 79.68% | 28 |
| 6v6 | 23 / 27 | 4.84 | 2.58 | 3.40 | 9.70 | 78.85% | 27 |

Deaths and exits are per battle across both squads. STA is each acting fighter's percentage of maximum at activation start. Among 14,152 activation starts, 9,647 were Fresh, 3,411 Winded, 1,077 Fatigued and 17 Exhausted. None began Collapsing. Rest counts are totals. End-of-turn fatigue can be higher.

| Matchup | Better cover available | Attack retained | Reached | Covered shots / all shots | Interceptions |
|---|---|---|---|---|---|
| 6v8 | 357 | 115 | 18 | 23 / 821 | 2 |
| 8v6 | 324 | 100 | 25 | 50 / 830 | 5 |
| 6v6 | 352 | 116 | 27 | 44 / 876 | 3 |

Of 2,935 activations threatened by a visible archer, 1,033 had an affordable move that improved partial cover. The actor reached such a tile 70 times (6.8%). See [BAT-02](../plans/BAT-02.md) for the definition, which excludes moves that only break sight. Greenfields and Blackwood Forest had zero qualifying opportunities. Merchant's Road had 374, Crow's End Village 243 and Golden Harvest 416. Check map placement separately from AI priorities. Try one change at a time on identical seeds before adjusting cover penalties or stamina.

## Reproduce the baseline

Use the project environment from the repository root. Run the first command before a change and the second afterward. Each JSON file contains per-match measurements and a replay digest. Comparison excludes elapsed decision times.

```powershell
.\.venv\Scripts\python.exe tools/simulation/check_awareness.py --balance reports/before.json
.\.venv\Scripts\python.exe tools/simulation/check_awareness.py --balance --compare reports/before.json reports/after.json
.\.venv\Scripts\python.exe tools/simulation/profile_frames.py
.\.venv\Scripts\python.exe tools/simulation/profile_frames.py --tactics
```

All five named presets used seeds 0 through 9 and three matchups per seed. Both sides repeat Swordsman, Archer, Spearman, Axeman with default gear. All matches used autonomous decisions, Tactics off. No stalls, rejected commands or round caps. A second 150-match run matched every non-timing field, including the digest of commands, final fighters, AP, events and RNG state. The baseline used v0.0.7 combat before introducing the optional rules.

## AI and rendering

Across 22,787 decisions the median was 3.02 ms, p95 4.75 ms and maximum 21.07 ms (Golden Harvest, seed 2, 8v6). These measurements cover Battle.decide only. Cover analysis may warm sight caches. They exclude command resolution and display.

Windows SDL driver, Intel Core Ultra 9 285H, Python 3.12 and pygame-ce 2.5.8. The benchmark draws the regular 1280x720 internal canvas, scales to a 1920x1080 window and presents it. Crow's End Village, seed 3, 6v8. Each phase discards 20 warmup frames and measures 180 uncapped frames. Playback advances in fixed 1/60 second steps. Times include updates, rendering, scaling and presentation.

| Frame time in ms, median / p95 | Preview | 1x spectator | 4x spectator |
|---|---|---|---|
| Before fog caching | 8.01 / 12.27 | 5.51 / 10.85 | 5.13 / 11.10 |
| Cached fog | 5.75 / 7.10 | 5.10 / 6.38 | 5.11 / 10.76 |
| Cached fog and experimental tactics | 6.03 / 7.68 | 6.36 / 9.42 | 6.36 / 12.59 |

Each sampled p95 was inside the 16.67 ms frame budget for 60 FPS. This short test cannot guarantee sustained frame rate. Spectator mode reveals the map, so its timing changes cannot be attributed to the fog cache. Live controls, audio, longer sessions and minimum hardware remain open.


## A1 and A2 comparison

20 December 2026. Repeated the standard 150 battles with Tactics off on both builds using the same five maps, seeds 0 through 9 and 6v8, 8v6 and 6v6 rosters. Run `python tools/simulation/check_awareness.py --balance reports/a12final.json` for the candidate. Use the same instrumented runner on the pre-change simulation for the control.

| Measure | Before | A1 + A2 |
|---|---:|---:|
| Improved partial cover reached / available | 70/1,033 (6.8%) | 160/1,051 (15.2%) |
| All known bow lines lost / possible | 381/2,837 (13.4%) | 920/3,194 (28.8%) |
| Attack available at start but no strike or skill used | 178/4,788 | 0/4,883 |
| Moves ending on a previously occupied hex that activation | 74 | 1 |
| Shots facing cover / all shots | 117/2,527 | 130/2,821 |
| Interceptions | 10 | 19 |
| Deaths / routed exits | 808 / 385 | 860 / 362 |
| Rounds / Rest actions | 1,436 / 90 | 1,431 / 68 |
| Larger side wins | 84/100 | 79/100 |
| Equal sides, left / right wins | 23 / 27 | 22 / 28 |

Count destinations reached during an activation, even if the fighter later moves on. Losing every known shot includes leaving range. The opportunity sets can overlap and change with battle state. Greenfields and Blackwood Forest had no qualifying partial cover. Fighters escaped all known shots in 226/731 and 149/555 opportunities there respectively. The sole return was a hidden Spearwall pushing archer 10 back to (9, 8) in Blackwood Forest, 6v8, seed 8, round 11. The archer tried again before the defender became visible.

All candidate battles finished with zero stalls or rejected commands. Ten additional Tactics matches with Hold, Protect and Advance completed on seeds 3 and 7 across the five maps. These are smoke checks only.

Cover on actual shots stayed near 4.6%. Deaths rose 6.4% and combined deaths and exits rose from 1,193 to 1,222. The combined trial cannot isolate the cause. Compare attack retention and defensive movement separately before accepting balance or changing stamina costs.
