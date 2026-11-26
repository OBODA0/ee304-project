---
name: live-document-edit
description: Editing a file someone else may also edit
altered: true
based-on: mattpocock writing-beats + writing-shape (commit abeeaf9)
altered-on: 2026-11-23
changes: the prose craft dropped, the file protocol kept
---

> **This repo.** Ported as plain markdown: skills live in `skills/<name>/SKILL.md`; "read and follow
> skill X" means open that file. Issues are GitHub Issues and their operations are in
> `docs/agents/tracker.md`. There is no test harness until CI adds one, and hardware evidence is a
> bench-log entry in `docs/bench/`.

# Editing a file someone else may also edit

- Re-read the file from disk before every write.
- Human edits win. Never overwrite a line you did not last write without naming it.
- One increment at a time. Never write ahead of what has been reviewed.
- If an increment does not earn its place, cut it rather than keep it for symmetry.
- Argue format tradeoffs out loud, once, before producing several files in a format the user has not agreed to.
