# Offline tactical AI
Both sides use the same command validation as a human. Begin with individual turns and add squad orders once navigation works.

1. Filter by visibility, reach, AP and equipment.
2. Score expected damage, ally protection and objective progress against exposure and fatigue. Weight risk by courage and aggression. Keep orders explicit.
3. Resolve ties by action and target ID. Include wait. Re-evaluate after every command.
4. Record the chosen action and score breakdown in debug mode.

Test a surrounded archer, an unreachable enemy, a wounded ally near a bridge and a hidden opponent. Changing hidden information alone must leave choices unchanged. In direct mode wait for player input. Delegate only at command boundaries.
