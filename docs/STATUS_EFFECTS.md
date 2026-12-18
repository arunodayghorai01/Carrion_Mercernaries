# Wounds of War — status effects

Part of [FX-01 in the project-wide future features document](FUTURE_FEATURES.md#fx-01--status-effects-and-treatment).

Deferred design notes for the proposed v0.3 injury milestone. The [combat rules](COMBAT_RULES.md) describe the playable build. Values below are tuning proposals unless marked live. No new effects are enabled by this document.

## First implementation pass

| Effect | State | Rule or proposed behaviour | Recovery |
|---|---|---|---|
| Bleeding | Live | Lose 1 HP at the start of the next 3 activations. Reapplication refreshes the timer. | Proposed bandage, 4 AP |
| Severe bleeding | Proposed | Lose 2 HP for 3 activations. Consider upgrading repeated bleeding instead of refreshing it. | Tourniquet, 6 AP, with a movement penalty |
| Dismemberment | Live, duel only | Off-hand loss disables shields and costs 2 AP each activation. Cannot stack. | No battlefield cure |
| Stunned | Proposed | Skip one activation. Cancel Spearwall. | Automatically expires after the skipped turn |
| Staggered | Live | Shield Bash reduces the next activation by 2 AP. | Automatic |
| Dazed | Proposed | Lose 2 AP and 25 accuracy points for 2 turns. | Recover, 4 AP |
| Knocked down | Proposed | Prone until standing. Melee attackers gain critical chance once critical hits exist. | Stand up, 4 AP |
| Crippled | Proposed | Double movement cost for 3 turns. Knockback may cause a fall. | Automatic |
| Pinned | Proposed | Prevent movement for 1 turn. | Break free, 4 AP |
| Exposed | Proposed | Attackers gain 15 accuracy points against this target. | Duration to decide |
| Exhausted | Proposed | Lose 2 AP and 15 accuracy points for 2 turns. Requires a fatigue trigger. | Catch breath, 4 AP |
| Guarded | Live | Absorb up to 3 damage from the next hit. Guard costs 2 AP and ends the turn. | Consumed on hit or expires next activation |
| Braced | Proposed | Prevent knockback for 1 turn. Decide whether reactive damage still applies. | Automatic |
| Spearwall | Live | Spend 6 AP to lock position. Each approach into the adjacent ring has independent chances to hit (90%) and push back one hex (70%). | Owner's next activation |
| Enraged | Live, bosses only | Half HP or less grants the Tithebreaker +2 base damage and the Fen Warden its configured bonus. | Derived from HP |
| Focused | Proposed | Add 20 accuracy points to the next attack. | Consume on attempt |

## Weapon triggers

Preserve live rules during migration. Add proposed rolls only after deciding whether each requires HP damage, a hit or an unblocked hit.

| Weapon | Basic attack | Special |
|---|---|---|
| Short sword | Live 10% bleed without intact metal protection | Shield Bash already staggers. Consider 20% stun. |
| Sword | Same live bleed rule | Feint could cause Exposed 25% of the time |
| Spear | Propose 15% cripple | Long Thrust could cause 25% bleed. Keep Spearwall. |
| Axe | Propose 20% bleed | Live Cleave causes 25% dismemberment against intact metal, 50% otherwise |
| Mace | Propose 20% daze | Crush could cause 35% stun |
| Bow | Propose 10% bleed | Long Shot could cause 20% pin |
| Future hammer | 25% stagger | Armour Breaker guarantees Sunder |
| Future dagger | 20% bleed | Puncture has 30% severe bleed |
| Future crossbow | 15% cripple | Heavy Bolt has 25% knockdown |

### Proposed resistance table

| Armour | Ordinary slash bleed | Stun | Cripple |
|---|---:|---:|---:|
| Unarmoured | 0% | 0% | 0% |
| Gambeson | 20% | 15% | 10% |
| Leather | 25% | 10% | 15% |
| Chainmail | 100% | 10% | 30% |
| Brigandine | 100% | 25% | 40% |
| Plate | 100% | 40% | 60% |

Multiply base chance by the fraction left after resistance. A 35% stun against 40% resistance becomes 21%. Broken armour provides no protection. The live 10% sword bleed rule currently treats gambeson and leather like unarmoured targets. Approve that balance change separately. Preserve the fixed 40% Shoot and 90% Long Shot values until a decision is made on accuracy effects.

## Later options

- **Injuries** — Disarmed, blinded, fractured arm or leg, missing eye, weapon arm or leg, broken ribs, damaged shoulder, missing fingers, scarring, deafness and brain injury. Body targeting and campaign saves must support lasting consequences first.
- **Environment** — Wet, mudbound, burning, chilled, frozen, poisoned, infected, diseased, concealed, suffocating and unstable footing. Avoid charging for the same terrain penalty twice.
- **Morale** — Shaken, frightened, terrified, panicked, berserk, vengeful, demoralised, hopeless, traumatised, bloodlust and battle madness. Decide how loss of control interacts with direct orders.
- **Benefits** — Inspired, fortified, adrenaline, second wind, shield wall, battle hardened, fearless, regeneration, overwatch and riposte ready.
- **Interactions** — Water extinguishes burning. Wet increases freezing risk. Heavy blows against dazed units increase stun risk. Shield breaking removes guard. Poison weakens healing. A frightened witness to an ally death checks for panic. Enraged kills may trigger bloodlust.
- **More recovery actions** — Retrieve weapon or extinguish flames for 4 AP. Antidote costs 4 AP. Rally, first aid and stabilise cost 6 AP each. Decide which actions require supplies.

## Implementation checklist

1. Capture regression tests for the six live effects. Keep the simulation independent of Pygame.
2. Define editable JSON entries for effect ID, duration, trigger, stacking, resistance, icon and recovery. Store source, target, remaining activations and magnitude at runtime.
3. Specify the order of damage ticks, death checks, AP penalties, skipped turns and expiry. Prevent repeated stun locks and unaffordable recovery actions from permanently trapping a unit.
4. Use the same rules for AI decisions, player previews and action legality. Log applications, resisted effects, damage, treatment and expiry in the battle log.
5. Add original status icons and counters below each HUD. Hover to show cause, duration, consequences and treatment. Show recovery actions only when relevant. Pair icons with text. Consider blood droplets, stun stars, prone poses, guard markers and rage colours.
6. Test seeded chance boundaries, blocked hits, armour breaking on impact, repeated applications, lethal ticks, turn skipping, cancellation, AI recovery and restart cleanup. Check the HUD at narrow and full window sizes.
7. Record every implementation change and verification result in the [project log](../log.md).
