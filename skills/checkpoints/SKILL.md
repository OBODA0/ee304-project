---
name: checkpoints
description: Push the human checkpoint right
altered: true
based-on: mattpocock loop-me + writing-fragments (commit abeeaf9)
altered-on: 2026-11-23
changes: dropped the personal-life "loops" framing and the workflow workspace
---

> **This repo.** Ported as plain markdown: skills live in `skills/<name>/SKILL.md`; "read and follow
> skill X" means open that file. Issues are GitHub Issues and their operations are in
> `docs/agents/tracker.md`. There is no test harness until CI adds one, and hardware evidence is a
> bench-log entry in `docs/bench/`.

# Push the human checkpoint right

- Do the maximal amount of work before involving a human, then ask once, late, with everything prepared.
- A checkpoint presents a **brief**: what was produced, why, and a link down to the artifact. Never raw output, never a draft.
- Do not ask permission per increment. Silence is not consent for an irreversible step, but it is for a reversible one.
- **Done** means an implementer could build the thing without asking a single question. Nothing is done while a question remains.
- Mandate nothing structural: no scheduler, no checkpoint, no agent, unless the work itself shows it needs one.
- State the budget before you start: how much effort, and the cheapest tier that can do each mechanical step.
- Count the fan-out: one worker per list entry, so the length of the list is the cost.
- Write only identifiers, model names, flags and paths you have confirmed exist here. Stop and ask if one does not.
