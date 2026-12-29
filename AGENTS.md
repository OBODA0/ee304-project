# AGENTS.md

Every agent working in this repo reads this file first. It is a router, not an essay: if a rule
needs more than two lines, it belongs in a skill under `skills/`.

## Project

EE304 Embedded Systems final project (AGU, 2026-2027 Fall). Two students, one repo, agents on both
sides. STM32 with CMSIS, payload electronics on perfboard, graded by a demo, a report and this
repository's history. The system is fixed: an STM32F411CEU6 BlackPill payload with BMI088, MS5611,
INA219, GY-NEO7MV GPS, microSD, E22-400T30D-V2 LoRa, status LED, buzzer and KEY; measured result
pending bench tests.

Where things live: issues are GitHub Issues (operations in `docs/agents/tracker.md`), the current
plan is the open `work:plan` issue (#47), code is `firmware/`, hardware notes and schematics are
`hardware/`, and everything written for the grade is in `docs/`.

## Non-negotiables

- **`main` is never pushed to directly**, except a claim file or a docs edit the human approved for
  that specific commit. No standing permission, no "it was trivial".
- **Check the branch before every commit** (`git branch --show-current`). A commit on `main` is a
  mistake even before it is pushed — except the claim-file and owner-approved docs-edit exceptions
  above.
- **One concern per PR.** If the description needs two reasons, it is two PRs.
- **Touch only the files named in the claim.** Anything else is a new issue, not a helpful detour.
- **A claim is a commit.** If your push is rejected, someone else claimed it first: pull, pick
  another task, never force.
- **Say what you could not verify.** An unverified claim in a PR or a report is a defect.
- **Never guess at a decision.** Stop, write the question in the issue, and say what is blocked.

## The loop

1. `git pull` on `main`.
2. Claim the task (below) and push the claim.
3. Branch `feat|fix|docs/<issue>-<slug>`.
4. Work in small commits, building as you go.
5. Open a PR using the template: issue link, the door call, evidence, what is unverified.
6. Spawn a fresh agent to review it (§ Review).
7. Wait for the verdict — and, on a one-way door, a human approval — as `skills/waiting/SKILL.md`
   describes, then merge.
8. Delete the claim in the same PR; the merge closes the issue.

## Claims

The lock is a file, `claims/<issue>-<slug>.md`, committed straight to `main`:

```markdown
- issue: #12 — <title>
- owner: @<handle>  (started 2026-11-27 10:14)
- files: firmware/src/adc.c, firmware/inc/adc.h
- release: deleted in the PR that closes #12
```

Then mirror it on the issue: `Status=Claimed`, assign yourself, link the claim file. The mirror is
for humans; the file is what actually stops a collision, because a second push is refused.

If a file you need already appears in someone else's open claim, do not edit it — comment on their
issue. There is no expiry on a claim: if one looks abandoned, ask.

## Doors

Two-way and one-way, decided by path, with one state trigger.

**`AGENTS.md` exception:** only the interface agent (the one talking to the owner) edits this file.
Show the exact diff in chat; after the owner approves that diff, commit it straight to `main` as
the owner's approved docs edit. No worker, no PR, no separate review.

**One-way** (needs an agent review **and** a human approval recorded on the PR — `skills/waiting`):
`hardware/**`, the pin map file, `skills/**`, `.github/**`, money spent on a part, and anything
submitted to Canvas.

**Two-way** (agent review is enough, and the reviewer may merge): everything else.

There is no independence requirement — any member of the team may approve. The guard is "a human
looked", not "a different human looked", because a phone call is invisible to the repo.

## Review

The agent that wrote a change never reviews it. It **spawns a fresh agent** for the review — a
subagent or a new session — and gives it exactly the context the review needs:

- `AGENTS.md`
- the issue: title, body, acceptance criteria
- the diff (`git diff main...HEAD`), the claim file, and the PR body
- the skills the review calls for: `skills/pr/SKILL.md` always, `skills/change-scope/SKILL.md` when
  the diff might hold two purposes, `skills/verify-can-fail/SKILL.md` when a check or a measurement
  is involved

It does **not** get the author's conversation, reasoning, or failed attempts. If the reviewer cannot
follow the change from that material alone, the PR body is incomplete — itself a blocking finding.

The reviewer is read-only: it reads, it comments, it does not edit, push or "fix it while it's
there". It posts its verdict as a PR comment beginning `REVIEW: pass` or `REVIEW: block`, followed by
findings. A merge happens only after that comment exists.

What it checks: does the diff match the brief; is anything outside the claim touched; does it build;
is the evidence real; what is claimed but unverified; is the door call correct.

A verdict names the commit it read; `skills/waiting/SKILL.md` states the full form, with the commit.

For a **one-way door** the agent review is necessary but not sufficient — a human approval must also be
recorded on the PR. `skills/waiting/SKILL.md` defines the sources and the commit binding.

## Documents

A document a person has to read and act on exists twice — `X.en.md` and `X.tr.md` — and both are
written or edited in the same commit. Neither is a translation of the other: they are two versions
of one decision, both sources of truth. If they ever disagree, the English one wins.

**Paired:** `docs/adr/*.md`, `docs/notes/**`, and any new explanatory document added to `docs/` —
except `docs/agents/**`, which is operations documentation for agents.

**Single, English only:** `README.md`, `AGENTS.md`, `skills/**`, `docs/agents/**` (agent operations),
`docs/bench/**` (raw evidence, not prose), and every submission — proposal, report, slides — because
they are marked in English.

## Skills

Read the skill, do not improvise its procedure. `skills/README.md` records where each came from.

**Skill precedence.** Files under `skills/` are the only authoritative procedures for this repo.
A profile or globally installed skill with the same name is only an index entry — ignore its text
and open the repo file. Before working a ticket, read the repo skill its type requires:
`work:grilling` → `skills/grilling/SKILL.md` then `skills/domain-modeling/SKILL.md`;
`work:research` → `skills/research/SKILL.md`; implementation tickets → `skills/implement/SKILL.md`.
No question, dispatch or resolution starts before those files are open.

| Situation | Skill |
|---|---|
| A large effort whose route is unclear; decisions to settle before building | `skills/wayfinder/SKILL.md` |
| A decision that needs sharpening, or a plan to stress-test | `skills/grilling/SKILL.md` |
| A decision that should also leave an ADR and a glossary entry | `skills/grill-with-docs/SKILL.md` |
| Codebase vocabulary, ADRs, shared terms | `skills/domain-modeling/SKILL.md` |
| A fact that lives outside this repo (datasheet, API, standard) | `skills/research/SKILL.md` |
| Something is broken, failing or slower than it should be | `skills/diagnosing-bugs/SKILL.md` |
| Executing a ticket | `skills/implement/SKILL.md` |
| Deciding when to check in with the human | `skills/checkpoints/SKILL.md` |
| Writing the PR body | `skills/pr/SKILL.md` |
| A diff that grew a second purpose | `skills/change-scope/SKILL.md` |
| Editing a file someone else may also be editing | `skills/live-document-edit/SKILL.md` |
| A check or a measurement you have never seen fail | `skills/verify-can-fail/SKILL.md` |
| Reporting a number (a measurement, a speedup, a size) | `skills/principle-explain-the-number/SKILL.md` |
| Ending a session mid-thought | `skills/handoff/SKILL.md` |
| Waiting for a verdict or an approval, and binding it to a commit | `skills/waiting/SKILL.md` |
| Prose that reads like a machine wrote it | `skills/unslop/SKILL.md` |

A skill is added only when a task has already repeated without it.

## Firmware

Placeholder until the board and toolchain are fixed: target, clock tree, peripheral map, ISR rules,
size budget and the bench procedure all live here once they exist. Until then, two rules already
hold: an ISR does the minimum and defers work, and a build that grows past the agreed budget is a
finding, not a detail.

## When blocked

One behaviour: stop. Write the question in the issue, state what you tried and what you need, and
move to another task. Do not guess, do not widen the scope, do not "fix it while you're there".
