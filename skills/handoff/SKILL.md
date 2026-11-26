---
name: handoff
description: Compact the current conversation into a handoff document for another agent to pick up.
argument-hint: "What will the next session be used for?"
---

> **This repo.** Ported as plain markdown: skills live in `skills/<name>/SKILL.md`; "read and follow
> skill X" means open that file. Issues are GitHub Issues and their operations are in
> `docs/agents/tracker.md`. There is no test harness until CI adds one, and hardware evidence is a
> bench-log entry in `docs/bench/`.

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save to the temporary directory of the user's OS (`$TMPDIR`, else `/tmp`; `%TEMP%` on Windows) - not the current workspace.

Include a "suggested skills" section in the document, naming which skills the next agent should read (`skills/<name>/SKILL.md`).

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.
