# Working on The Carrion Company

Read ROADMAP.md and docs/ARCHITECTURE.md first. Use docs/TEAM.md for role selection. The user directs creative choices. The lead owns integration and shared contracts.

## Coordination
When delegating, assign a bounded deliverable, writable paths and acceptance test. Use one writer per shared file. Check git status before edits and preserve concurrent changes. Keep the lead and up to three specialists active at once. Report cross-module changes early.

## Engineering
- Keep simulation independent of rendering, audio, wall time and global random state.
- Use typed Python, stable IDs, explicit seeds and validated data. Prefer existing dependencies.
- Keep source assets and metadata together. Record rights and mark placeholders.
- Document changes to rules, data formats and public interfaces. Include migration tests for save changes.
- Run the README checks. For visuals inspect native scale and a smaller window. For bugs add a reproducible case. State any checks skipped.
- Finish with changed paths, evidence and remaining risks. Mark milestones complete only after acceptance checks pass.

## Required project log
For feature planning, maintain docs/FUTURE_FEATURES.md. Reuse existing feature IDs, record decisions and acceptance checks, and distinguish proposals from verified behaviour.

Read log.md at the start of each task. Record every project change in root log.md before completing work, including fixes, balancing, scripts, assets, configuration, tests and documentation. Include date, affected paths, behaviour, checks and outstanding limitations. Keep earlier entries. The integrator must include delegated work. Use CHANGELOG.md only as a historical summary.
