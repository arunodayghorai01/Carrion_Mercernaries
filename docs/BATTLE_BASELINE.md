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

## A3 stamina and casualties

20 December 2026. [Per-match results](A3_MATCHES.csv) compare A1/A2 (ce3ff59) with A3 on identical starting conditions. Both blocks use the original five maps, three squad sizes, default repeating kits, autonomous play and Tactics off. The second block exposed a deadlock, so both blocks now serve as regression tests.

| Measure | A1/A2 seeds 0-9 | A3 seeds 0-9 | A1/A2 seeds 10-19 | A3 seeds 10-19 |
|---|---:|---:|---:|---:|
| Deaths | 860 | 840 | 832 | 813 |
| Routed exits | 362 | 367 | 376 | 387 |
| Bow kills | 237 | 174 | 207 | 183 |
| Larger side wins / 100 | 79 | 90 | 81 | 78 |
| Rounds | 1431 | 1439 | 1412 | 1420 |
| Rest actions | 68 | 65 | 82 | 66 |
| Activations | 13900 | 14102 | 13738 | 14047 |
| Exhausted starts | 21 | 14 | 14 | 22 |
| Exhausted ends | 192 | 187 | 204 | 190 |
| Collapsing ends | 11 | 10 | 12 | 8 |
| Improved partial cover | 160/1051 | 158/977 | 209/1185 | 175/1060 |
| Lost all known bow lines | 920/3194 | 761/2834 | 816/3034 | 790/2849 |

### Investigating the original 52 extra deaths

Replays matched all 150 earlier digests for each original build. Before A1/A2, archers scored 165 kills and everyone else 643. A1/A2 yielded 237 and 623 respectively. Archer deaths also rose from 311 to 366. More bow kills do not imply all extra deaths were caused by archers. Identical seeds diverge once commands change.

One change per 150-match trial on seeds 0-9, relative to A1/A2 unless indicated otherwise.

- Suppressing defensive moves produced 864 deaths. Removing only the ordinary firing-lane penalty produced 825. Keeping it as a tiebreaker produced 824 with zero forfeited ready attacks. Retain stricter lane checks for Protect and shelter.
- Relaxing attack retention on shelter moves produced 828 deaths, but 291 attack-ready activations passed without attacking. Rejected.
- With lane ties, melee reserves and scouting, 830 died. Raising activation recovery from 10 to 11 produced 851 deaths and 32 Rests. Retain 10. Separately, reducing Cleave from 22 to 21 STA produced 835 deaths but reduced exhausted starts from 21 to 16 and exhausted ends from 227 to 205. Keep this small cost trial under review.
- Merchant's Road, seed 13, 6v8 reached the round limit with and without cheaper Cleave. An archer and a spearman exchanged zero-power attacks against Guard. Opening Long Thrust range resolved this replay in round 13. Reran both blocks after the fix.

### What remains uncertain

A3 had fewer deaths in 130 matched battles, more in 115 and the same number in 55. Across 300 battles, deaths fell 1692 to 1653 while exits rose 738 to 754. Combined losses fell 2430 to 2407. The original 150 still exceed the pre-A1/A2 baseline by 32 deaths (4.0%). Larger squads won 168/200 versus 160/200. Verify other rosters, orders and fresh seeds before drawing broader conclusions. No stalls, rejected commands, caps or missed ready attacks occurred in the final 300.

Recovery hides much of the fatigue during turns. Starts in Exhausted rose from 35 to 36, with no Collapsing starts. Exhausted or Collapsing ends fell from 419 to 395. Axemen in brigandine accounted for 147 of those ends (previously 210), swordsmen 126 (100), spearmen 117 (103) and archers 5 (7). Check the additional pressure on swordsmen and spearmen. No consecutive Rest activations occurred. Of 131 Rests, 21 came without moving, attacking or bracing that activation.

### Reproduce

Run these commands on A3. To measure the control, use this same runner with the simulation from ce3ff59. Match rows by map, seed and squad sizes. Timing samples depend on hardware.

```powershell
./.venv/Scripts/python.exe tools/simulation/check_awareness.py --balance reports/a3-first.json
./.venv/Scripts/python.exe tools/simulation/check_awareness.py --balance --seed-start 10 reports/a3-second.json
```

Each JSON row includes pacing by weapon, armour and shield. Action counts record active fighter fatigue before and after the command and summed net STA, excluding other fighters' reactions. End counts sample the actor after the final command. Start counts include activation recovery. Kit totals include credited kills, deaths and exits. Consecutive Rest means the same fighter rested on successive activations.

## A4 battle lifecycle

20 December 2026. The same 300 A3 scenarios finished with 1,653 deaths, 754 exits and 2,859 rounds. Report damage and kill credit reconciled against fighter health and simulation totals. No stalls or rejected commands. Overkill now logs the HP actually lost, so older textual replay digests may change.

tests/test_lifecycle.py checks a full duel, the round cap, Greenfields seed 3 in 6v8 standard and tactical modes, repeated names, handoffs, pause during attack playback, speed changes, spectator completion, a fresh deployment and replay with identical reports, hit records and logs. It also checks bleeding, pursuit dismissal and saved keys. tests/test_skirmish.py covers renewed pursuit. Inspected offscreen report and controls rendering at 1280x720 and 800x450. Physical input, sound and sustained hardware timings remain A5 work.

## A5 device and playback checks

25 December 2026. Windows SDL, Intel Core Ultra 9 285H, Python 3.12.14, pygame-ce 2.5.8. Standard 6v8, Crow's End Village seed 3. Each phase starts at the same seeded position. Run `python tools/simulation/profile_frames.py --hidden --frames 1200` in the project environment. The harness enables test controls only during view construction and fails if playback is inactive. Counts include 20 warmup frames omitted from timing.

| Phase | Commands | Median ms | p95 ms | Worst ms |
|---|---:|---:|---:|---:|
| Movement preview | 0 | 11.86 | 15.20 | 20.11 |
| Spectator 1x | 29 | 12.86 | 17.76 | 39.19 |
| Spectator 4x | 101 | 13.04 | 20.86 | 35.18 |

The hidden 1920x1080 surface includes scaling from 1280x720 and SDL flip. Desktop reported 1536x960. This is a diagnostic run with other activity on the machine. Both spectator phases exceeded the provisional 16.67 ms p95 target. Update-only p95 was 0.02 ms at 1x and 4.96 ms at 4x. Repeat with a visible display, isolate rendering and scaling costs, and verify control response before sign-off.

Mixer initialization returned 44100 Hz, signed 16-bit stereo. A deliberately unavailable SDL audio driver skipped due cues without crashing. A regression test simulates loss between mixer availability check and playback, then restored output. Physical listening, live hotplug and pointer checks at both sizes remain open.

## 26 December 2026 hidden frame diagnostics

Windows SDL, pygame-ce 2.5.8, Python 3.12.14, dummy audio. Run the A5 command above with 1,200 frames, then add `--tactics`. Same 6v8 seed and warmup. All durations below are milliseconds. Component percentiles are independent.

| Mode | Phase | Commands | Median | p95 | Worst | Update p95 | Draw p95 | Scale p95 | Flip p95 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Standard | Preview | 0 | 5.87 | 7.76 | 11.13 | - | 4.84 | 3.16 | 0.07 |
| Standard | 1x | 29 | 6.06 | 9.21 | 17.56 | 0.03 | 6.08 | 3.20 | 0.08 |
| Standard | 4x | 101 | 6.13 | 9.73 | 17.79 | 2.51 | 5.44 | 3.15 | 0.08 |
| Tactics | Preview | 0 | 6.38 | 8.47 | 14.02 | - | 5.53 | 3.43 | 0.08 |
| Tactics | 1x | 30 | 6.01 | 8.86 | 15.70 | 0.03 | 5.69 | 3.25 | 0.07 |
| Tactics | 4x | 100 | 5.98 | 10.08 | 16.93 | 3.65 | 5.35 | 3.28 | 0.07 |

A 120-frame profile counted 6,850 full enemy scans from attack eligibility. Checking one target at a time reduced a sweep of all opposing IDs from 152 to 23 microseconds for the six and from 126 to 35 for the eight (opening position, median of five batches of 300 sweeps). The lifecycle test compares both methods through the entire battle. Short runs had mixed frame times. Machine load and hidden presentation preclude attributing a frame-rate improvement to this change. Repeat visibly on target hardware before sign-off.
