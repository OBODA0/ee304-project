---
name: research
description: Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when a decision is waiting on facts that live outside this repo.
---

Work with a fresh context window if your tool can start one (a subagent or a new session);
otherwise work sequentially and keep notes as you go, so the finding survives a context reset.

The job:

1. Investigate the question against **primary sources** (official docs, datasheets, source code,
   specs, first-party APIs), not a secondary write-up of them. Follow every claim back to the
   source that owns it.
2. Write the findings to a single Markdown file, citing each claim's source.
3. Save it to `docs/research/YYYY-MM-DD-<slug>.md`, and link it from the ticket that asked for it.
