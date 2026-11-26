---
name: change-scope
description: Keep each change to one purpose
altered: true
based-on: lauren-tan poteto-help + teach + principle-migrate-callers-then-delete-legacy-apis + principle-exhaust-the-design-space + mattpocock writing-shape
altered-on: 2026-11-23
changes: dropped vendor and PR wording
---

> **This repo.** Ported as plain markdown: skills live in `skills/<name>/SKILL.md`; "read and follow
> skill X" means open that file. Issues are GitHub Issues and their operations are in
> `docs/agents/tracker.md`. There is no test harness until CI adds one, and hardware evidence is a
> bench-log entry in `docs/bench/`.

# Keep each change to one purpose

- When work exposes a bad check, a bad skill or a bad rule, fix it in its own change. Never inside the feature that exposed it.
- If nothing external depends on the old API, delete it in one wave. No compatibility layer for callers you control.
- Reuse before you duplicate. Read the existing components; never inline a copy.
- Every item in a spec must be justified by the problem. Cut what does not earn its place, including options and increments.
- When a design choice is genuinely open, build two or three competing versions and compare, instead of arguing in the abstract.
- Scaffold first: whatever helps every later phase (checks, types, fixtures) goes before the feature.
