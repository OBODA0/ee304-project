# AGENTS.md

Every agent working in this repo reads this file first. It is a router, not an essay: if a rule
needs more than two lines, it belongs in a skill under `skills/`.

## Project

EE304 Embedded Systems final project (AGU, 2026-2027 Fall). Two students, one repo, agents on both
sides. STM32 with CMSIS, hardware prototype on a breadboard, graded by a demo, a report and this
repository's history. The project itself is not chosen yet; when it is, this section names the
board, the peripherals and the measured result.

Where things live: issues are GitHub Issues (operations in `docs/agents/tracker.md`), the plan is
issue #6, code is `firmware/`, hardware notes and schematics are `hardware/`, and everything written
for the grade is in `docs/`.

## Non-negotiables

- **`main` is never pushed to directly**, except a claim file or a docs edit the human approved for
  that specific commit. No standing permission, no "it was trivial".
- **Check the branch before every commit** (`git branch --show-current`). A commit on `main` is a
  mistake even before it is pushed.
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
7. Wait for both (§ Waiting), then merge: two-way after the review; one-way only after a human
   approval.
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

**One-way** (needs an agent review **and** a human approval recorded on the PR — § Waiting says
how): `hardware/**`, the pin map
file, `AGENTS.md`, `skills/**`, `.github/**`, money spent on a part, and anything submitted to
Canvas.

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

For a **one-way door** the agent review is necessary but not sufficient — a human approval must also
be recorded on the PR. § Waiting defines the sources and the commit binding.

## Waiting

Two things must exist before a merge: the review verdict, and — for a one-way door — a human
approval. They may arrive in either order and neither is sufficient alone.

Open the PR, start the watcher, end the turn:

```bash
scripts/watch-pr.sh OBODA0/ee304-project <pr> 180
```

It polls every 30 s and exits the moment a **new** comment starts with `REVIEW:` or `APPROVED`,
printing it. It exits 1 at the deadline or when the PR stops being open, and 2 when it cannot read the
PR at all. **After any exit 1, look at the PR yourself** — the watcher never decides a merge, it only
stops you waiting blind.

The watcher reads comments only. A GitHub *review approval* lives in a different field and does not
wake it, so transcribe such an approval into a comment, and re-run the watcher if the verdict you were
also waiting for arrived while it was not running.

**An approval has three sources**, and all three end up recorded on the PR:

- a comment starting with `APPROVED`;
- a GitHub review approval, transcribed into a comment by the agent;
- the human saying so in chat, transcribed verbatim with its source and time:
  `APPROVED 44e68c9 (via chat, 2026-11-27 21:04) — "merge it"`.

**Every approval names the commit it approved.** Before merging, check that `git rev-parse --short HEAD`
still matches. If the branch moved, the approval is void and has to be asked for again: a comment is
not bound to a commit the way a review approval is.

Never paraphrase an approval, and never merge on "seems fine" from earlier in a session. The quote is
the only evidence the teammate's agent will have that a human looked, and it is a convention, not a
check: an agent that fabricates one has broken the rule and left no trace but the lie.

## Documents

A document a person has to read and act on exists twice — `X.en.md` and `X.tr.md` — and both are
written or edited in the same commit. Neither is a translation of the other: they are two versions
of one decision, both sources of truth. If they ever disagree, the English one wins.

**Paired:** `docs/adr/*.md`, `docs/notes/**`, and any new explanatory document added to `docs/`.

**Single, English only:** `README.md`, `AGENTS.md`, `skills/**`, `docs/agents/tracker.md`,
`docs/bench/**` (raw evidence, not prose), and every submission — proposal, report, slides — because
they are marked in English.

## Skills

Read the skill, do not improvise its procedure. `skills/README.md` records where each came from.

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
