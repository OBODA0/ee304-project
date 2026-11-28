# How this workflow actually works

Written for a team that wants to copy the mechanism rather than the files. Everything below is what
this repo does today; where a rule was changed after a review found it wrong, the change is named.

Status: written 2026-11-27 from `main` at `ef9721b`. If a command here disagrees with `AGENTS.md`,
`AGENTS.md` wins and this file is stale.

---

## 1. The shape

Every file that carries the workflow, and when it is read.

| Path | What it is for | Read |
|---|---|---|
| `AGENTS.md` | The rules and the router: non-negotiables, the loop, claims, doors, review, documents, the skill table | every session, first |
| `docs/agents/tracker.md` | GitHub operations: label vocabulary, sub-issues, dependencies, the frontier query, project and field ids | when touching issues, the board, or a claim |
| `claims/` | One file per claimed task; the file, not the issue, is the lock | every time you start work |
| `skills/` | 16 procedures as plain markdown, pointed at by the router | when the router names one |
| `scripts/` | `watch-pr.sh` — the process whose exit wakes an agent waiting on a review or approval | after opening a PR |
| `.github/` | PR template (door call, evidence, claim, checks) and the issue form (the brief) | every PR, every task |
| `docs/agents/how-it-works.md` | this file | once, when adopting |
| `firmware/` | STM32 sources, CMSIS | when changing code |
| `hardware/` | pin map, wiring, BOM | when wiring or buying; one-way door |
| `docs/` | proposal, report, slides, ADRs, notes, bench logs | per deliverable |

**Read every session:** `AGENTS.md`. Nothing else. The rest are reached *from* it, which is why the
router table exists and why `AGENTS.md` must stay short enough to read in full.

---

## 2. AGENTS.md as a router

The rule inside the file: **if a rule needs more than two lines, it belongs in a skill.** The file
states that in its own first paragraph, and it has been broken once — `## Waiting` was written inline
at 33 lines and a reviewer blocked the PR for it. The rule survived contact with its own author, which
is the only evidence that matters.

Three destinations, and the decision between them:

- **A line in `AGENTS.md`** — anything an agent must obey without being told to read something first.
  Non-negotiables, the loop, the door list, the review contract. These are cheap and must never move.
- **A skill** — a procedure with steps, that fires in a named situation. `waiting`, `pr`, `grilling`,
  `diagnosing-bugs`. If you can say "when X happens, do these steps", it is a skill.
- **A doc** — reference an agent looks up, or a human reads: `docs/agents/tracker.md`,
  `docs/adr/NNNN-*.md`, bench logs. Not instructions; facts, decisions and evidence.

The failure when the line is drawn wrong, in both directions:

- **Too much in `AGENTS.md`** — it stops being read in full. An agent skims a 300-line file and follows
  the parts it happened to notice. Every rule you add dilutes the ones that stop damage.
- **Too little in `AGENTS.md`** — an agent never learns a rule exists, because nothing told it to open
  the skill. A skill nobody routes to is a file, not a rule. We shipped exactly that: `scripts/watch-pr.sh`
  merged in #26 and no rule told an agent to run it, so it was dead code with a passing review.

---

## 3. The day-to-day loop, as a transcript

One task, start to finish. Commands are real; `<n>` is the issue number.

### 3.1 Choose what to work on — the frontier query

Open, unassigned, no *open* blockers:

```bash
R="OBODA0/ee304-project"
for n in $(gh issue list --repo "$R" --state open --json number --jq '.[].number'); do
  open_blockers=$(gh api "repos/$R/issues/$n/dependencies/blocked_by" \
      --jq '[.[] | select(.state=="open")] | length')
  assignees=$(gh issue view "$n" --repo "$R" --json assignees --jq '.assignees | length')
  if [ "$open_blockers" = "0" ] && [ "$assignees" = "0" ]; then
    gh issue view "$n" --repo "$R" --json number,title --jq '"\(.number) \(.title)"'
  fi
done
```

Everything else on the plan is either claimed, blocked, or a decision already made.

### 3.2 Claim it

```bash
git checkout main && git pull --ff-only
mkdir -p claims
cat > claims/12-adc-oversampling.md <<'EOF'
- issue: #12 — ADC oversampling for the thermistor
- owner: @oboda  (started 2026-11-27 21:14)
- files: firmware/src/adc.c, firmware/inc/adc.h
- release: deleted in the PR that closes #12
EOF
git add claims/12-adc-oversampling.md
git commit -m "claim: #12 ADC oversampling"
git push
```

The push is the lock. If it is rejected, someone else claimed first: `git pull`, read `claims/`, choose
another task. **Never force-push a claim.**

Then mirror it on the issue, for humans:

```bash
gh issue edit 12 --repo "$R" --add-assignee @me --add-label "work:task"
# Status=Claimed on the board (field and option ids are in docs/agents/tracker.md)
```

### 3.3 Branch and commit

```bash
git checkout -b feat/12-adc-oversampling
```

Branch shape: `feat|fix|docs/<issue>-<slug>`. Work that no ticket covers — process, tooling — uses
`docs|chore/<slug>` with no number and no claim (this route is legalised only once the corresponding PR
merges; until then every process PR technically breaks the convention, which is itself a finding).

```bash
git add firmware/src/adc.c firmware/inc/adc.h      # named paths, never -A
git commit -m "adc: average 16 samples in the conversion ISR

Oversamples by 16 and right-shifts by 4. Costs 40 us per conversion at 72 MHz."
```

Shape: a scope, a colon, an imperative subject, then *why* in the body. `git add -A` once swept an
unrelated edit of the human's into the wrong commit; stage names.


### 3.4 The PR

```bash
git push -u origin feat/12-adc-oversampling
gh pr create --repo "$R" --title "ADC oversampling for the thermistor" --body-file /tmp/pr12.md
```

`/tmp/pr12.md`, as filled in (the template is `.github/pull_request_template.md`):

```markdown
## Summary

Sixteen-sample average in the conversion ISR, replacing the single read.

## Evidence

- **Before:** 12-bit raw, ±3 LSB jitter at 1 kHz sampling.
- **After:** ±1 LSB at the same rate; bench log `docs/bench/2026-11-28.md`, line 3.

## Merge Danger

**Door:** two-way

**Blast Radius:** adc.c is used by the thermistor only.

## Checks

- [x] Issue: #12
- [x] Claim file `claims/12-adc-oversampling.md` included here and deleted by this merge
- [x] Only the files named in the claim are touched
- [x] Review posted by a spawned agent — see below
- [x] Builds
- [ ] Paired documents updated: not applicable
- [ ] Could not verify: behaviour above 60 °C, no heater available
```

`Closes #12` belongs in the body once the template PR lands; today the issue is closed by hand.

### 3.5 Spawn the reviewer, then wait

The author never reviews its own change. See §4 for the exact brief. Then:

```bash
scripts/watch-pr.sh OBODA0/ee304-project 12 180
```

and end the turn. The process exits when a verdict or an approval arrives; its exit wakes the agent.
See §5 for what each exit code means.

### 3.6 Merge and close

```bash
verdict_sha=4a1b2c3
head=$(gh pr view 12 --repo "$R" --json headRefOid --jq .headRefOid)
case "$head" in "$verdict_sha"*) ;; *) echo "verdict is for $verdict_sha, head is $head"; exit 1 ;; esac
gh pr merge 12 --repo "$R" --squash --delete-branch --match-head-commit "$head"
```

The claim file is deleted inside the same PR, so the merge clears the lock. The issue closes on merge
once `Closes #12` is in the body.

---

## 4. The reviewer, exhaustively

### How it is spawned

Two mechanisms, depending on the host. In this session: `rlm.spawn(brief, name="reviewer-12")` — a
subagent with a fresh context window, same model as the parent. On a host without subagents: a new
session (`prime-agent send <session-id>`) or a fresh `prime-agent` run in the same checkout. The
important property is **fresh context**, not the mechanism.

It runs in the same checkout on the same machine, with `gh` authenticated, and it is told it is
read-only:

- may: read any file, run `git diff`, `git log`, `gh pr view`, `gh pr diff`, and post **one** comment;
- may not: edit, commit, push, merge, or fix what it finds;
- scratch: `/tmp` is allowed, and anything it starts must be cleaned up.

### The brief, verbatim

This is the shape used for #30, with the numbers changed. It is long on purpose: the reviewer's quality
is entirely a function of what it is given and what it is forbidden to see.

```
You are the reviewer for PR #<n> in <owner/repo> (private). Repo on `<host/checkout instructions>`.

Read `AGENTS.md` first; `## Review` defines your role and inputs. READ-ONLY: no edits, commits,
pushes, merges. /tmp scratch is allowed; clean up any process you start.

Read: the PR body (`gh pr view <n> --json body`), the diff (`gh pr diff <n>`), and the skills the
review calls for — `skills/pr/SKILL.md` always, `skills/change-scope/SKILL.md` when the diff may hold
two purposes, `skills/verify-can-fail/SKILL.md` when a check or a measurement is involved.

Judge: does the diff do what the body says; is it one concern; does it contradict anything already in
AGENTS.md; is the door call right by the path list; is anything claimed but unverified; does the prose
match the code it describes.

Where you can, RUN it. A finding you executed beats a finding you reasoned about — the four defects
this repo's reviewers caught were all found by running the rule, not reading it.

Your verdict names the commit you read: `REVIEW: pass <sha>` or `REVIEW: block <sha>`. Post exactly
one comment, then reply with the verdict, the URL, and what you ran versus reasoned.
```

What it never gets: the author's conversation, the author's reasoning, its failed attempts, or an
invitation to ask the author questions. **If it cannot judge the change from the PR body and the diff,
that is a blocking finding about the PR body** — it happened on #24, where a PR with no door call was
correctly blocked.

### Pass vs block

- **Block** for: the diff does something the body does not say; two concerns in one PR; a rule in
  `AGENTS.md`/a skill contradicted; a one-way path declared two-way; a claim that is false; evidence
  that does not exist; a check the code would fail.
- **Pass** with notes for: wording that is imprecise but changes no instruction; a follow-up that
  belongs in another PR; a nit it can name in one line.

The distinction that keeps it from rubber-stamping: **a pass is only credible if the reviewer ran
something**. Every pass on this repo names what it executed — a stubbed `gh`, the actual snippet
extracted from the file, the frontier query against real issues.

### A good finding, and a nit

Good (blocking, from #30): *"The skill can merge a `REVIEW: block`. 'After the wake' says one gate
seen … if the other gate already held, merge; nothing requires the verdict to be a pass. Scenario:
human approves, watcher wakes on `REVIEW: block`, agent reads, approval already held → merge on one
cleared gate."* It names the line, the scenario, and the consequence.

Nit (non-blocking, same PR): *"'passing it the verdict's own sha would bind nothing' is true of an
abbreviated sha; a full 40-character one would bind. Adding 'abbreviated' would make the sentence
exact."* It says what is wrong and what to do, in two lines, and does not block.


---

## 5. Waiting and merging, mechanically

### `scripts/watch-pr.sh <owner/repo> <pr> [deadline-min] [interval-s]`

Polls a PR every 30 s (minimum 5). It snapshots the comments that already exist at startup and reports
only what arrives afterwards.

| Exit | Meaning |
|---|---|
| 0 | a **new** comment starts with `REVIEW:` or `APPROVED`; prints `woke:` then a TSV of id, author, createdAt, first line |
| 1 | deadline reached, or the PR is no longer `OPEN` |
| 2 | bad arguments, `jq`/`gh` missing, or the PR could not be read at startup (it refuses to guess a baseline) |

Two design points that took four reviews to get right:

- **A failed read is not an empty read.** The first version collapsed an error into "no comments", so
  one network blip made every historical comment look new — a six-day-old approval printed as a fresh
  wake. Startup now requires a successful read; mid-run failures are logged and skipped.
- **It reads `.comments` only.** A GitHub *review approval* lives in `.reviews` and will not wake it.
  The skill says so and tells the agent to transcribe such an approval into a comment.

### The two gates

A merge needs, for the commit being merged:

1. `REVIEW: pass <sha>` — a block is terminal, whatever else has arrived;
2. on a **one-way** door only, a human approval naming the same commit.

Either may arrive first; neither is sufficient alone. After a wake: re-read the PR (comments **and**
reviews), apply the above, and re-run the watcher for the gate that has not arrived.

### The merge sequence, exactly

```bash
sha=$(gh pr view <n> --repo <owner/repo> --json headRefOid --jq .headRefOid)
# verdict_sha and approval_sha are read out of the comments
[ ${#verdict_sha} -ge 7 ] || { echo "sha too short"; exit 1; }
case "$sha" in "$verdict_sha"*) ;; *) echo "verdict void"; exit 1 ;; esac
case "$sha" in "$approval_sha"*) ;; *) echo "approval void"; exit 1 ;; esac   # one-way only
gh pr merge <n> --repo <owner/repo> --squash --delete-branch --match-head-commit "$sha"
```

Why it is written this way, because the obvious version is wrong twice:

- `git rev-parse HEAD` checks **the local checkout**. The merge acts on the **PR head**; a local match
  with a moved remote passes and merges code nobody read.
- `--match-head-commit "$sha"` does **not** prove anything about the verdict. It compares the PR head
  to the value you pass. Pass the head you just fetched and a stale `pass A` with head `B` sails
  through. The `case` line is the binding; the flag closes the race between your check and the merge.

### "A block is terminal", in code

There is no script for this — it is a rule the agent applies after the wake, and it is stated as step 2
of the skill's after-the-wake list. In practice: if any comment for the current head begins
`REVIEW: block`, stop, reply on the PR, fix, and start over. No approval, no liveness, and no elapsed
time makes a block mergeable.

### When the merge is refused because the PR is not yet mergeable

`gh pr merge` immediately after `gh pr create` fails **silently** — GitHub has not computed
mergeability yet. Poll first:

```bash
for i in 1 2 3 4 5 6; do
  s=$(gh pr view <n> --repo <owner/repo> --json mergeable --jq .mergeable)
  [ "$s" = "MERGEABLE" ] && gh pr merge <n> --repo <owner/repo> --squash --delete-branch && break
  sleep 4
done
```

And verify the result rather than trusting silence: check `git log` on `main` afterwards. This caught
two PRs that looked merged and were not.

---

## 6. Skills as a system

Sixteen procedures in `skills/<name>/SKILL.md`, plain markdown, no tool-specific calls, so any agent
product can follow them. The router in `AGENTS.md` maps *situations* to files.

| Skill | Fires when | What it changed here |
|---|---|---|
| `waiting` | after opening a PR; any merge blocked on a person | created in this repo after four blocked reviews; the only rule no upstream library had |
| `pr` | writing a PR body | defines the artefact every other rule reads: Summary, Evidence, Merge Danger, door call |
| `grilling` | a decision needs sharpening | turned "let's discuss" into one question with options and a recommendation |
| `change-scope` | a diff grew a second purpose | the reason #25, #28 and #29 were split instead of argued |
| `verify-can-fail` | a check or measurement is new | a rule that has never failed proves nothing |
| `principle-explain-the-number` | reporting a measurement | forces "what limits this number" before it reaches the report |
| `diagnosing-bugs` | something is broken or slow | the loop for hardware and firmware faults |
| `implement` | executing a ticket | ticket → context → test at seams → PR |
| `grill-with-docs` | a decision that must also leave a record | produces an ADR and glossary entries as it grills |
| `domain-modeling` | shared vocabulary, ADRs | keeps one name per thing across two agents |
| `research` | a fact lives outside the repo | datasheets, standards, APIs, with citations |
| `live-document-edit` | a file someone else may also edit | the rule for two people in one document |
| `checkpoints` | deciding when to ask a human | pushes the checkpoint right instead of per-increment |
| `handoff` | ending a session mid-thought | context that survives a session boundary |
| `unslop` | prose that reads machine-written | report and README quality |
| `wayfinder` | a large effort whose route is unclear | see §9 — used once, then judged too heavy |

**If I could keep three:** `pr`, `waiting`, `grilling`. `pr` defines the artefact everything else reads;
`waiting` is the only thing standing between a rule and a merge; `grilling` is how decisions stop being
re-litigated.

**How one is added:** only when a task has already repeated without it. That sentence is in `AGENTS.md`
and in `skills/README.md`, and it is the rule that keeps the router readable. `waiting` is the one
exception, and it earned it by being written from four failures rather than from an idea.

**How one is deleted or changed:** a skill is a file in `skills/**`, so it is a one-way door — agent
review plus human approval. The same PR updates the router row and `skills/README.md`. A skill that
contradicts `AGENTS.md` is a blocking finding; the reviewer reads both.

**`skills/README.md`** records provenance: which library each came from, what the port changed, and the
one entry whose author differs (`pr`, from `show-me` by Dex Horthy / Humanlayer — declared in its own
frontmatter, which is why provenance is read from the file rather than assumed).


---

## 7. Two people, two agents

**Who does what.** Both people write firmware, both review, both claim. Nothing is owned permanently;
ownership is temporary and expressed by a claim, which is why a claim is a file rather than a role.

**How two agents avoid one file.** The claim lists `files:`. Before editing, an agent checks `claims/`
for an open claim naming the file it is about to change. If found: comment on their issue, do not edit.
The push-rejected claim catches the case where both wrote their claim at the same instant; the `files:`
line catches the case where the claims differ but the files overlap.

**What the human does that the agent cannot:** approve a one-way door, spend money, submit to Canvas,
run the physical bench test, decide scope. Everything else an agent can do.

**Rhythm.** No standup. The board is the status: `Backlog → Ready → Claimed → In progress → In review
→ Done`. A person works when they want, claims before starting, and the repo answers "what is left"
without a conversation.

**When the other person is asleep or in a lecture:** nothing blocks. Two ways a PR can sit: the review
verdict (an agent produces it, so it does not depend on a human being awake) and the approval on a
one-way door (this one waits, by design — it is the one gate a human must pass). The practical rule:
keep one-way doors small and rare, and do them while both people are around.

---

## 8. Documents and evidence

**EN/TR pairing.** Any document a person has to read and act on exists twice, `X.en.md` and
`X.tr.md`, written in the same commit. Neither is a translation of the other: two versions of one
decision, both sources of truth, English wins a disagreement.

- Paired: `docs/adr/*.md`, `docs/notes/**`, new explanatory documents in `docs/`.
- Single, English only: `README.md`, `AGENTS.md`, `skills/**`, `docs/agents/**`, `docs/bench/**`,
  directory scaffolding, and every graded submission (marked in English).
- In practice: the Turkish file is written second, in the same sitting. A stale `.tr.md` is a bug but
  not a merge blocker, because English is authoritative.

**`docs/bench/`.** One file per bench session, append-only, English only. Fields: build (commit or hex
name), what it was flashed to, setup, observed, measured (with the instrument), not verified. The rule
the report depends on: **if it is not in a bench log or a linked capture, it did not run.** A PR that
changes firmware appends here or says in the body why there was nothing to run.

**Evidence, by kind.**

- Firmware: a bench-log line, a serial capture, a logic-analyser trace, a scope shot.
- Hardware: a photo or a measurement with the instrument named.
- A rule or process change: the failing case, run. Not "this is clearer".

**How an ADR gets written.** `docs/adr/NNNN-short-title.en.md` + `.tr.md`, numbered, never renumbered,
append-only: to change a decision write a new ADR and set the old one's status to `superseded by NNNN`.
`skills/grill-with-docs` produces one during a grilling session. Status: this repo has the directory
and the format, and **zero ADRs so far** — the decisions live in the plan issue and its closed tickets.

**Glossary.** `GLOSSARY.md`, one term per line with the definition the team agreed on, so two agents do
not invent two words for one thing. Exists because "door", "claim", "plan" and "verdict" each had two
meanings in the first week.

---

## 9. Planning

**What wayfinder produced here.** One issue (`Plan: EE304 team workflow`, `work:plan`), nine decision
tickets as native sub-issues, blocking edges between them, and a resolution comment per ticket that
became a line in the plan's "Decisions so far". It worked: eleven decisions were settled without
re-litigation, and the two that were deferred are recorded as fog rather than forgotten.

**Why it is too heavy for this.** The plan is a planning device for work whose route is genuinely
unclear. This workflow's route was not unclear; it was long. Wayfinder turned "write six documents"
into twenty tickets about writing them, and each ticket then needed its own PR, review and approval.
We spent more on meta-process than the process saves. The honest version of what it gave us is: **a
numbered list of decisions with links**, which a single `docs/plan.md` would have given for free.

**What I would use instead, for a semester with a hard demo date.** `docs/plan.md`, one screen: the
milestones with dates, and beneath each the issues that must close for it. Issues only for work that
crosses a session boundary; a decision that needs a conversation gets a `work:grilling` ticket, because
that is the one type wayfinder got exactly right — a decision is not a task, and mixing them is what
makes planning documents rot.


---

## 10. What I would build again

**Order, if I started tomorrow with the same repo and two students:**

1. **`AGENTS.md` skeleton + `claims/` + the PR template** — half a day. Without claims and doors
   nothing else matters; with them, two agents can work without talking.
2. **The reviewer contract and the verdict format** — one page. This is the highest-value rule in the
   repo, and it is the one that caught every real defect.
3. **`scripts/watch-pr.sh`** — because there is no push notification from GitHub, and without it an
   approval sits unseen (we lost an hour to exactly that on #24).
4. **Three skills**: `pr`, `grilling`, `waiting`. Add a fourth when a task repeats without it.
5. **The board**, once issues exist. It is a view; it never carries a rule.
6. **Docs**: bench logs from the first hardware session, ADRs from the first decision that is
   expensive to reverse, EN/TR only if someone actually reads Turkish.

**Never, in this shape:** the 16-skill library up front (they were ported in a day and half are still
unused); wayfinder for a route you can already see; a bilingual rule before there is a person who needs
it; a branch-protection claim in a document without the setting behind it — ours said `main` was
protected for a week and `gh api branches/main/protection` said otherwise.

**The one rule on the wall:**

> **Every gate names a commit.** A review that does not name the commit it read, and an approval that
> does not name the commit it approved, are descriptions of code that may no longer exist.

If a second line fits under it: *the reviewer never wrote the change, and never sees why the author
thinks it is right.* Those two statements stopped every real defect this repo has had — including four
that a rule, written carefully, still permitted.
