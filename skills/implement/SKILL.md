---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
---

> **This repo.** Ported as plain markdown: skills live in `skills/<name>/SKILL.md`; "read and follow
> skill X" means open that file. Issues are GitHub Issues and their operations are in
> `docs/agents/tracker.md`. There is no test harness until CI adds one, and hardware evidence is a
> bench-log entry in `docs/bench/`.

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it from the issue tracker (see `docs/agents/tracker.md`) and state its title before starting. If the reference is ambiguous, ask.

Test at pre-agreed seams where a test harness exists. If none exists, say plainly which behaviour is unverified rather than implying it works.

Build regularly, run the affected checks as you go, and the full build once at the end.

Once done, review the work against the ticket and open a PR following `skills/pr/SKILL.md`.

Commit your work to the current branch.
