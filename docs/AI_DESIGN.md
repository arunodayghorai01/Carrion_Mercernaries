# Offline tactical AI
Both sides use the same command validation as a human. Unassigned allies and enemies use Battle.decide(). The skirmish view owns one ai.orders.Orders instance per battle. Call assign with a living friendly ID and manual, auto, hold, protect or advance. Protect requires another living friendly ID. Hold captures the current cell. Assignment.decision counts accepted commands preceding the change. History is in memory and separate from Battle.commands.

Call choose before each automated action and reconcile after each accepted command. Routing overrides jobs. Reconciliation clears invalid protection jobs and reports the reason. Orders use the company's visible contacts even while spectating. Advance and Protect compare affordable routes with the BAT-02 forecast, skip known reactions and weigh bow exposure. Protect prefers positions close to the ally with clear firing lanes. This is positioning only and grants no new interception or damage rules.

## Cover and defensive positioning (UX-01 A1 and A2)

On named boards, Auto and Advance compare nearby positions before moving, even above half health. For each route of up to two steps, use the preview budget and visible bow lines with the origin vacated. Remove routed threats. Prefer a stronger cover penalty or losing the shot entirely. Avoid introducing a new shooter or weakening protection against another, except when an archer needs to escape adjacent melee. Reject known reactions and clear friendly shooting lanes as destinations.

If a strike or skill is ready, require the same attack against the same target with sufficient AP and stamina, clear sight and at least the same forecast damage. Re-evaluate after moving. Without a follow-up attack, healthy fighters must close distance, while fighters at half HP or less and pressed archers can give up one hex of distance. Archers prefer a nearby melee ally between them and the enemy. Tactics adds a penalty for presenting a flank or rear to nearby melee.

Hold stays put. Protect prioritises its ward and filters out destinations blocking the ward's clear shots. Ordinary approaches discourage blocking allied fire. Battle.visited tracks movement origins until activation changes. Battle.last_origin discourages a return on a later shelter move. Forced movement and previously unseen threats can still interrupt a route. These preferences grant no extra armour, cover or actions.

## Stamina pacing (UX-01 A3)

After selecting a melee skill, Auto and delegated skirmish orders prefer a legal basic strike on the same target when the skill would reach 23% or 8% stamina and the strike would stay above that boundary. Preserve the skill when a normal unblocked hit could finish the target. Bow attacks retain their own accuracy and range trade-offs. This decision does not change manual commands.

On named maps, autonomous scouts without a visible enemy shorten a march that would leave them Exhausted. If no safe step fits that reserve, they can Wait to recover unused AP as stamina. Ordinary approaches use allied bow lanes only to break ties after positioning, travel cost and exposure. Protect and deliberate shelter still filter firing lanes. An autonomous spearman facing a zero-power adjacent strike can step back for a damaging Long Thrust if the preview confirms range, sight, budget and no known reaction. Re-evaluate after each command.

## Directional targeting in Tactics mode

Enemy and delegated attacks use the same legal target and skill checks. Battle.tactical_attack compares the hit and block outcomes of each visible option. The score rewards expected HP loss, armour wear and finishing blows. Surviving targets also contribute the directional morale swing and a bonus for disrupting a visible formation. Stamina cost reduces the score. A rear target can be preferable even without a shield.

When comparing a flanking route with a direct attack, the AI charges for travel and leaving an existing link. It avoids known departure and Spearwall reactions and keeps enough AP and stamina for the selected attack. Hold and Protect retain their positioning priorities. Standard battles retain their previous targeting rules.

## Longer-term scoring goals

1. Filter by visibility, reach, AP and equipment.
2. Score expected damage, ally protection and objective progress against exposure and fatigue. Weight risk by courage and aggression. Keep orders explicit.
3. Resolve ties by action and target ID. Include wait. Re-evaluate after every command.
4. Record the chosen action and score breakdown in debug mode.

Test a surrounded archer, an unreachable enemy, a wounded ally near a bridge and a hidden opponent. Changing hidden information alone must leave choices unchanged. In direct mode wait for player input. Delegate only at command boundaries.
