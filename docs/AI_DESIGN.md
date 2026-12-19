# Offline tactical AI
Both sides use the same command validation as a human. Unassigned allies and enemies use Battle.decide(). The skirmish view owns one ai.orders.Orders instance per battle. Call assign with a living friendly ID and manual, auto, hold, protect or advance. Protect requires another living friendly ID. Hold captures the current cell. Assignment.decision counts accepted commands preceding the change. History is in memory and separate from Battle.commands.

Call choose before each automated action and reconcile after each accepted command. Routing overrides jobs. Reconciliation clears invalid protection jobs and reports the reason. Orders use the company's visible contacts even while spectating. Advance and Protect compare affordable routes with the BAT-02 forecast, skip known reactions and weigh bow exposure. Protect prefers positions close to the ally with clear firing lanes. This is positioning only and grants no new interception or damage rules.

## Longer-term scoring goals

1. Filter by visibility, reach, AP and equipment.
2. Score expected damage, ally protection and objective progress against exposure and fatigue. Weight risk by courage and aggression. Keep orders explicit.
3. Resolve ties by action and target ID. Include wait. Re-evaluate after every command.
4. Record the chosen action and score breakdown in debug mode.

Test a surrounded archer, an unreachable enemy, a wounded ally near a bridge and a hidden opponent. Changing hidden information alone must leave choices unchanged. In direct mode wait for player input. Delegate only at command boundaries.
