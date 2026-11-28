# How this workflow actually works

A manual for a team adopting this repo's process. Written against `main` at `ef9721b`; every factual
claim below was checked against the repository at that commit unless it is marked otherwise.

**Read this first: the repo is younger than the rules suggest.** Several conventions described here are
defined in `AGENTS.md` and do not yet exist as files — `claims/`, `docs/adr/`, `docs/notes/`,
`docs/bench/`, `GLOSSARY.md`. §8 separates "the rule" from "what exists today". Do not go looking for a
directory because a rule mentions it.

---

## 1. The shape

| Path | What it is for | Read |
|---|---|---|
| `AGENTS.md` | Rules and router: non-negotiables, the loop, claims, doors, review, documents, skill table | every session, first |
| `docs/agents/tracker.md` | GitHub operations: labels, sub-issues, dependencies, the frontier query, board ids | when touching issues or the board |
| `skills/` (16 files) | Procedures as plain markdown, reached from the router | when the router names one |
| `scripts/watch-pr.sh` | Polls one PR and exits when a verdict or approval arrives; the exit wakes the agent | after opening a PR |
| `.github/` | PR template (door, evidence, claim, checks) and the issue form | every PR, every task |
| `docs/agents/how-it-works.md` | this file | once, when adopting |
| `firmware/`, `hardware/` | sources and pin map/wiring | when changing code or wiring |
| `claims/`, `docs/adr/`, `docs/notes/`, `docs/bench/` | **defined, not yet created** — see §8 | once the first PR that needs them lands |

Only `AGENTS.md` is read every session. Everything else is reached *from* it, which is why it must stay
short enough to read whole.


---

## 2. AGENTS.md as a router

The rule inside the file: **if a rule needs more than two lines it belongs in a skill.** Its first
attempt at the waiting rule broke that — 33 lines inline. A reviewer noted it as one of six smaller
findings in #29 (that review called the length "Author's call, not a merge blocker"), the PR was
withdrawn for larger reasons, and the rewrite put the rule in `skills/waiting/SKILL.md` with a one-line
pointer. The rule did not block anything on its own; it was the reason the rewrite took the shape it did.

Three destinations:

- **A line in `AGENTS.md`** — what an agent must obey without being told to read something first. The
  test: if skipping it causes damage, it is a line here.
- **A skill** — a procedure with steps, fired by a named situation. "When X happens, do these steps."
- **A doc** — reference, decisions, evidence. Facts to look up, not instructions to follow.

Both ways to draw it wrong are visible in this repo's first two days:

- **Too much in `AGENTS.md`** dilutes it. The longer the file, the more an agent skims and the more the
  rules that stop damage look like the ones that do not.
- **Too little** means nothing routes to the rule. `scripts/watch-pr.sh` merged in #26 and no rule told
  an agent to run it; it sat as dead code until #30 added `skills/waiting` and the pointer. A skill
  nobody routes to is a file, not a rule.


---

## 3. The day-to-day loop

### 3.1 Choose what to work on — the frontier

```bash
R="OBODA0/ee304-project"
for n in $(gh issue list --repo "$R" --state open --json number --jq '.[].number'); do
  labels=$(gh issue view "$n" --repo "$R" --json labels --jq '[.labels[].name] | join(",")')
  case "$labels" in *work:plan*) continue ;; esac          # the plan is not claimable
  open_blockers=$(gh api "repos/$R/issues/$n/dependencies/blocked_by" \
      --jq '[.[] | select(.state=="open")] | length')
  assignees=$(gh issue view "$n" --repo "$R" --json assignees --jq '.assignees | length')
  if [ "$open_blockers" = "0" ] && [ "$assignees" = "0" ]; then
    echo "$n — $(gh issue view "$n" --repo "$R" --json title --jq .title)"
  fi
done
```

Run against this repo today it returns **nothing**: the plan's ten tickets are all closed. That is the
honest reading of a finished plan, not a bug — but it is why the loop must also exclude `work:plan`,
which is open, unassigned and permanently unclaimable.

### 3.2 Claim it

```bash
git checkout main && git pull --ff-only
cat > claims/12-adc-oversampling.md <<'EOF'
- issue: #12 — ADC oversampling for the thermistor
- owner: @oboda  (started 2026-11-27 21:14)
- files: firmware/src/adc.c, firmware/inc/adc.h
- release: deleted in the PR that closes #12
EOF
git add claims/12-adc-oversampling.md && git commit -m "claim: #12 ADC oversampling" && git push
```

(That directory does not exist yet; the first claim creates it. See §8.)

The push is the lock: a rejected push means someone claimed first — pull, read `claims/`, choose
another task, never force. Then mirror for humans: assign yourself on the issue, link the claim file in
a comment, and set the board's `Status` to `Claimed` (ids in `docs/agents/tracker.md`).

### 3.3 Branch, commit

```bash
git checkout -b feat/12-adc-oversampling
git add firmware/src/adc.c firmware/inc/adc.h      # named paths, never -A
git commit -m "adc: average 16 samples in the conversion ISR"
```

Shape: scope, colon, imperative subject, why in the body. `git add -A` once swept the human's unrelated
edit into the wrong commit — stage names.

Work with no ticket — process, tooling — has **no legal branch name in `AGENTS.md` today**. Step 3
allows only `feat|fix|docs/<issue>-<slug>`; the `docs|chore/<slug>` route was proposed and closed in #28
and deferred by #30. Process PRs here use it anyway, which is a live contradiction, not a permission.

### 3.4 The PR

```bash
git push -u origin feat/12-adc-oversampling
gh pr create --repo "$R" --title "ADC oversampling for the thermistor" --body-file /tmp/pr12.md
```

The body follows `.github/pull_request_template.md`: Summary (the smallest view), Evidence (before and
after, or a bench-log line), Merge Danger (`Door:`, `Blast Radius:`), Checks (issue, claim file, files,
review verdict, build, paired documents, what could not be verified).

**Known gap:** the template's `Issue: #` links an issue without closing it, and `AGENTS.md` step 8 says
"the merge closes the issue". Both statements cannot be true. Today the issue is closed by hand; the fix
is `Closes #<n>` in the body, queued as a PR.

### 3.5 Review, wait, merge

Spawn the reviewer (§4), then:

```bash
scripts/watch-pr.sh OBODA0/ee304-project <n> 180
```

and end the turn. See §5 for the exit codes, the two gates, and the merge.


---

## 4. The reviewer

### Spawn

One mechanism in this session: `rlm.spawn(brief, name="reviewer-<n>")` — a subagent, fresh context window,
same model as the parent. Where subagents do not exist: a new session (`prime-agent send <session-id>`) or
a fresh run in the same checkout. **The property is fresh context, not the mechanism.**

It runs in the same checkout, `gh` authenticated, and is told it is read-only: it may read anything, run
`git diff`, `git log`, `gh pr view`, `gh pr diff`, and post **one** comment; it may not edit, commit, push,
merge or fix. `/tmp` scratch is allowed and must be cleaned.

### The brief (the shape used; not a verbatim transcript)

```
You are the reviewer for PR #<n> in <owner/repo> (private). Repo on `<checkout instructions>`.

Read `AGENTS.md` first; `## Review` defines your role. READ-ONLY: no edits, commits, pushes, merges.

Read: the issue (title, body, acceptance criteria); the PR body; `gh pr diff <n>`; the claim file;
`skills/pr/SKILL.md` always, `skills/change-scope/SKILL.md` when the diff may hold two purposes,
`skills/verify-can-fail/SKILL.md` when a check or a measurement is involved.

Judge: does the diff do what the body says; is it one concern; does it contradict a rule; is the door
call right by the path list; is anything claimed but unverified; does the prose match the code.

Where you can, RUN it. Your verdict names the commit you read: `REVIEW: pass <sha>` or
`REVIEW: block <sha>`. Post exactly one comment, then reply with the verdict, the URL, and what you
ran versus reasoned.
```

`AGENTS.md` § Review requires the issue and the claim file in that list. An earlier draft of this manual
omitted them while calling the brief verbatim; a team copying it would have given its reviewer less than
the rule demands.

It never gets the author's conversation, reasoning or failed attempts, and is never invited to ask the
author. **If it cannot judge the change from that material, that is a blocking finding about the PR body.**

### Pass, block, and the difference from rubber-stamping

- **Block:** the diff does something the body does not say; two concerns; a rule contradicted; a one-way
  path declared two-way; evidence that does not exist; a check the change would fail.
- **Pass with notes:** wording that changes no instruction; a follow-up belonging elsewhere; a nit.

The strongest passes on this repo name what they executed — a stubbed `gh`, the snippet extracted from the
file, the frontier query against live issues. That is not universal: #24's pass said its evidence was "a
reading of the old sentence, not something run", and the reviewer wrote that down. A pass is credible when
it says what it did, including "I read this and did not run it".

A finding that mattered (#30, paraphrased): *the loop can merge a `REVIEW: block` — 'after the wake' lets
one cleared gate merge when the other already held, and nothing requires the verdict to be a pass.* It
names the line, the scenario and the consequence. A nit from the same PR: *"'passing the verdict's own sha
would bind nothing' is true of an abbreviated sha; a full one would bind"* — two lines, no block.


---

## 5. Waiting and merging

### `scripts/watch-pr.sh <owner/repo> <pr> [deadline-min] [interval-s]`

Polls every 30 s (floor 5). Snapshots existing comments at startup; reports only what arrives after.

| Exit | Meaning |
|---|---|
| 0 | a **new** comment starts `REVIEW:` or `APPROVED`; prints `woke:` then a TSV of id, author, createdAt, first line |
| 1 | deadline reached, or the PR is no longer `OPEN` |
| 2 | bad arguments, `jq`/`gh` missing, or the PR could not be read at startup |

Two fixes that took review to find:

- **A failed read is not an empty read.** The first version collapsed errors into "no comments", so a
  network blip made every historical comment look new. Startup now requires a successful read.
- **It reads `.comments` only.** A GitHub *review approval* lives in `.reviews` and will not wake it. The
  skill says so and requires transcribing such an approval into a comment.

### Two gates

1. `REVIEW: pass <sha>` for the commit being merged. **A block is terminal**, whatever else arrived.
2. On a one-way door only, a human approval naming the same commit.

Either may arrive first; neither is sufficient. After a wake, re-read the PR (comments **and** reviews),
apply the above, and re-run the watcher for the gate still missing.

### The merge, with the check that actually binds

```bash
sha=$(gh pr view <n> --repo <owner/repo> --json headRefOid --jq .headRefOid)
[ ${#verdict_sha} -ge 7 ] || { echo "verdict sha too short"; exit 1; }
case "$sha" in "$verdict_sha"*) ;; *) echo "verdict void"; exit 1 ;; esac
if [ -n "${approval_sha:-}" ]; then                       # one-way doors only
  [ ${#approval_sha} -ge 7 ] || { echo "approval sha too short"; exit 1; }
  case "$sha" in "$approval_sha"*) ;; *) echo "approval void"; exit 1 ;; esac
fi
gh pr merge <n> --repo <owner/repo> --squash --delete-branch --match-head-commit "$sha"
```

An earlier draft omitted the `if [ -n … ]` guard; `case` with an empty pattern matches everything, so
that draft merged a one-way door with no approval at all. Run your own snippet before publishing it.

Why the check is written this way:

- `git rev-parse HEAD` checks the local checkout; the merge acts on the **PR head**.
- `--match-head-commit "$sha"` compares the PR head with the value you pass. It does **not** read the
  verdict. Pass the head you just fetched and a stale `pass A` with head `B` sails through. The `case`
  lines bind; the flag closes the gap between check and merge.

`skills/waiting/SKILL.md` carries the same logic without `--delete-branch`; keep them in step or say which
is authoritative.

### When the merge is refused as "not mergeable"

`gh pr merge` immediately after `gh pr create` can fail because GitHub has not computed mergeability. Poll:

```bash
for i in 1 2 3 4 5 6; do
  s=$(gh pr view <n> --repo <owner/repo> --json mergeable --jq .mergeable)
  [ "$s" = "MERGEABLE" ] && gh pr merge <n> --repo <owner/repo> --squash --delete-branch && break
  sleep 4
done
```

This loop is not in `skills/waiting` today, and "fails silently" is an observation from practice rather
than something a test demonstrates. Verify by checking `git log` on `main` after every merge.


---

## 6. Skills as a system

Sixteen files in `skills/<name>/SKILL.md`, plain markdown, no tool-specific calls. The router maps
situations to files.

| Skill | Fires when | What it changed here |
|---|---|---|
| `waiting` | after opening a PR; any merge blocked on a person | written here from repeated review failures — the only rule with no upstream original |
| `pr` | writing a PR body | defines the artefact every other rule reads |
| `grilling` | a decision needs sharpening | one question at a time, with options and a recommendation |
| `change-scope` | a diff grew a second purpose | #25 and #28 were split because of it; #29 was closed for other reasons |
| `verify-can-fail` | a check or measurement is new | a check never seen fail proves nothing |
| `principle-explain-the-number` | reporting a measurement | forces "what limits this number" before the report |
| `diagnosing-bugs` | something is broken or slow | the loop for firmware and hardware faults |
| `implement` | executing a ticket | ticket → context → test at seams → PR |
| `grill-with-docs` | a decision that must also leave a record | produces ADR and glossary entries while grilling |
| `domain-modeling` | shared vocabulary, ADRs | one name per thing across two agents |
| `research` | a fact lives outside the repo | datasheets, standards, APIs, with citations |
| `live-document-edit` | a file someone else may also edit | two people in one document |
| `checkpoints` | deciding when to ask a human | pushes the checkpoint right |
| `handoff` | ending a session mid-thought | context that survives a session boundary |
| `unslop` | prose that reads machine-written | report and README quality |
| `wayfinder` | a large effort whose route is unclear | see §9 — used once, judged too heavy for this |

**Keep three:** `pr`, `waiting`, `grilling`. `pr` defines the artefact everything reads; `waiting` is the
only thing between a rule and a merge; `grilling` is how decisions stop being re-litigated.

**Adding:** only when a task has already repeated without it — that sentence is in `AGENTS.md` and
`skills/README.md`. `waiting` is the exception, and it earned it by being written from four failures
rather than from an idea.

**Changing or deleting:** `skills/**` is a one-way door — agent review plus human approval — and the same
PR updates the router row and `skills/README.md`.

**`skills/README.md`** records where each came from and what the port changed. Read a skill's own
frontmatter when provenance matters: `pr` carries credits to `show-me` by Dex Horthy / Humanlayer, and at
least one other file's metadata names a different author, so do not assume the table is exhaustive.


---

## 7. Two people, two agents

Both people write firmware, review, and claim. Nothing is owned permanently; ownership is temporary and
expressed by a claim, which is why the lock is a file rather than a role.

**One file, two agents.** A claim lists `files:`. Before editing, check `claims/` for an open claim naming
the file you are about to change; if found, comment on their issue instead. The rejected push catches the
simultaneous case; the `files:` line catches the overlapping one.

**What only a human does:** approve a one-way door, spend money, submit to Canvas, run the physical bench
test, decide scope. Everything else an agent can do.

**Rhythm.** No standup. The board is the status: `Backlog → Ready → Claimed → In progress → In review →
Done`. Work starts when someone wants; the repo answers "what is left".

**When the other person is asleep or in a lecture:** the review verdict does not depend on them — an agent
produces it. The approval on a one-way door does, by design. So keep one-way doors small and do them while
both people are around.

---

## 8. Documents and evidence

### The rule, and what exists

| Rule says | Exists today |
|---|---|
| `docs/adr/NNNN-title.en.md` + `.tr.md`, append-only | no `docs/adr/` directory, zero ADRs |
| `docs/notes/**` paired EN/TR | no `docs/notes/` |
| `docs/bench/YYYY-MM-DD.md`, append-only, English | no `docs/bench/` |
| `claims/<issue>-<slug>.md` | no `claims/` |
| `GLOSSARY.md`, one term per line | no `GLOSSARY.md` |
| paired = `docs/adr/*.md`, `docs/notes/**`, new explanatory docs in `docs/` | `AGENTS.md` § Documents |

Every one of those is a convention with no file behind it yet. The directories are created by the first
PR that needs them, and each carries a README stating its format. Until then, treat every path in that
table as a promise, not a fact.

**EN/TR in practice.** Paired documents are written in the same commit, neither is a translation of the
other, English wins a disagreement. English-only by rule: `README.md`, `AGENTS.md`, `skills/**`,
`docs/agents/**`, `docs/bench/**`, and every graded submission. The exemption for scaffolding READMEs is
**not** in `AGENTS.md` today (proposed in #28, deferred by #30), so the two lists do not quite agree; this
file is English-only under the `docs/agents/**` reading, which was the one-line change in the same PR that
added it.

**Evidence.** Firmware: a bench-log line, serial capture, logic-analyser trace or scope shot. Hardware: a
photo or a measurement with the instrument named. A process change: the failing case, run. The strict rule
"if it is not in a bench log it did not run" appears in a bench README that was never merged; `skills/pr`
accepts a bench-log line **or** a capture, and that is the rule in force.

**ADRs** are written when a decision is expensive to reverse, numbered, never renumbered, append-only; to
change a decision write a new ADR and mark the old `superseded by NNNN`. `docs/agents/tracker.md:72` still
names an older ADR shape — a known stale line, flagged in review and not yet fixed.

**Glossary** exists so two agents do not invent two words for one thing. It does not exist yet, and four
words already carry two meanings each ("door", "claim", "plan", "verdict").

---

## 9. Planning

**What wayfinder produced.** One plan issue (`#6`, `work:plan`) with **ten** native sub-issues (#7–#18), and
**two** blocking edges, both into #7 (from #9 and #14), one of which was later removed; the others carry no
edges. Eight of the ten closures produced a line in the plan's "Decisions so far" (#7, #10, #15, #11, #13,
#12, #14, #18); #8 and #18 have resolution comments but #8 was never added as a line. Counts matter here
because the first draft of this section got every one of them wrong.

**Why it is too heavy.** The plan is for work whose route is genuinely unclear. This route was not
unclear — it was long. Wayfinder turned "write a process" into ten decision tickets, each needing its own
PR with review and approval; the process work then cost more than the process saves. What it actually
bought is a numbered list of decisions with links, which a single `docs/plan.md` would have given free.

**What to use instead** for a semester with a demo date: `docs/plan.md`, one screen — milestones with
dates, and under each the issues that must close for it. Issues only for work that crosses a session
boundary. A decision that needs a conversation gets a `work:grilling` ticket, because that distinction —
decision versus task — is the one thing wayfinder got exactly right.


---

## 10. What I would build again

**Order:**

1. `AGENTS.md` skeleton, `claims/`, the PR template — half a day. Without claims and doors nothing else
   matters.
2. The reviewer contract and the verdict format. Highest value per line in the repo.
3. `scripts/watch-pr.sh`. There is no push notification from GitHub; without it an approval sits unseen.
   #24 went from approval to merge in 53 seconds once someone said "check" — the watcher exists so that
   someone does not have to.
4. Three skills: `pr`, `grilling`, `waiting`. Add a fourth when a task repeats without it.
5. The board, once issues exist. It is a view; it carries no rule.
6. Docs: bench logs from the first hardware session; ADRs from the first expensive-to-reverse decision;
   EN/TR only if a teammate actually reads Turkish.

**Never, in this shape:** sixteen skills up front (half are still unused); wayfinder for a route you can
already see; a bilingual rule before there is a person who needs it; and a document that claims a setting
nobody checked — our plan's Notes say `main` is protected against force-push and deletion, and
`gh api repos/OBODA0/ee304-project/branches/main/protection` returns 404 today. The repo is two days old,
so that sentence has never been true.

**The one rule on the wall:**

> **Every gate names a commit.** A review that does not name the commit it read, and an approval that does
> not name the commit it approved, describe code that may no longer exist.

Second line if there is room: *the reviewer never wrote the change, and never sees why the author thinks it
is right.*
