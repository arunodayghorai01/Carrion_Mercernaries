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

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

Rules:
- When graphify-out/graph.json exists, use the graph before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. For a precise structural lookup, run a terse `file:line` command — `graphify def NAME`, `graphify callers NAME` / `graphify callees NAME` (add `--depth 3` for callers of callers), `graphify chain FROM TO`, `graphify importers FILE`, `graphify tests NAME`, or `graphify outline FILE`; `callers` already cross-checks with rg, so do not grep again to confirm. Use `graphify query "<question>"` for a broad question about how a feature spans files. Read raw files only for the lines these commands point to. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- Use `./.venv/Scripts/graphify.exe` for Graphify commands on Windows. To restore the tool, run `./.venv/Scripts/python.exe -m pip install graphifyy==0.9.131` and then `./.venv/Scripts/graphify.exe update .`. Generated output stays local. If the graph is missing or incomplete, inspect source directly.
