---
name: waiting
description: Wait for a review verdict and, on a one-way door, a human approval without sitting in a turn. Use after opening a PR, and whenever a merge is blocked on something a human or a reviewer has to do.
---

# Waiting

A merge needs a **`REVIEW: pass`** for the commit being merged, and — on a one-way door — a **human
approval** for that same commit. A `REVIEW: block` stops the merge outright, whatever else has arrived.
Neither gate is a merge on its own, and one passing gate never substitutes for the other.

## Read before you watch

The watcher snapshots the comments that already exist when it starts and reports only what arrives
afterwards. So before any run:

```bash
gh pr view <n> --repo <owner/repo> --json state,headRefOid,comments,reviews
```

Read what is already there: the verdict, the approval, and the commit each one names. If both gates
already hold for the current head, merge. Do not start a watcher to discover something you could have
read, and do not watch for a comment that predates the run — it will never fire.

## Then watch, and end the turn

```bash
scripts/watch-pr.sh <owner/repo> <n> 180
```

It polls every 30 s. Exit 0 on the first new comment whose first line starts with `REVIEW:` or
`APPROVED`; exit 1 at the deadline or when the PR stops being open; exit 2 on bad arguments or when the
PR cannot be read at startup. On exit 0 it prints a `woke:` line and then one tab-separated line per
matching comment: id, author, createdAt, first line. The process exit is what wakes the agent, so end
the turn rather than waiting inside it.

The watcher reads `.comments` only. A GitHub *review approval* lives in `.reviews` and will not wake
it — transcribe such an approval into a comment, or check for it by reading the PR.

## After the wake

1. Read the PR again: state, head commit, the gates and the commit each one names.
2. **A `REVIEW: block` ends it.** Reply on the PR, fix the findings, and start over. Nothing else that
   arrives makes a block mergeable.
3. Merge only when all of these hold: `REVIEW: pass <sha>` where `<sha>` is the current head; and, for
   a one-way door, an approval naming that same head.
4. One gate present and the other missing: if the missing gate is a thing someone still has to do,
   start the watcher again for it; if it is not coming, say so on the PR and stop.
5. Exit 1 at the deadline: read the PR yourself. If a gate is still missing and you expect it, run the
   watcher again; otherwise say so and stop. The watcher never decides a merge.

## Approval sources

All three end up recorded on the PR:

- a comment starting with `APPROVED`;
- a GitHub review approval, transcribed into a comment by the agent;
- the human saying so in chat, transcribed verbatim with its source and time:
  `APPROVED <sha> (via chat, <date time>) — "<their exact words>"`.

Never paraphrase, and never invent a worked example with a real-looking quote: a fabricated record is
indistinguishable from a true one, which is the property the whole gate depends on.

## Bind both gates to a commit

An unbound verdict or approval describes code that may no longer exist.

- The reviewer ends its verdict `REVIEW: pass <sha>` or `REVIEW: block <sha>`, naming the head it read.
  A short sha (7 or more characters) is enough; the check below compares it as a prefix of the full
  head, so `153fe83` and `153fe83583c6200376ff7ce525f46fd904918dc8` both bind to the same commit.
- Every approval names that same commit.
- Before merging, compare the gate's commit with the PR head — never with the working tree — then pin
  the merge to that head:

```bash
section=$(gh pr view <n> --repo <owner/repo> --json body --jq .body \
          | awk '/^## Merge Danger/{f=1;next} /^## /{f=0} f')
n=$(printf '%s\n' "$section" | grep -cE '^[[:space:]]*[-*]?[[:space:]]*\*\*Door:\*\*')
[ "$n" = "1" ] || { echo "expected exactly one Door: line under ## Merge Danger, found $n"; exit 1; }
door=$(printf '%s\n' "$section" \
       | sed -n 's/^[[:space:]]*[-*]\{0,1\}[[:space:]]*\*\*Door:\*\*[[:space:]]*//p' \
       | tr -d '`' | tr 'A-Z' 'a-z' | awk '{print $1}' | sed 's/[^a-z-].*$//')
case "$door" in
  one-way|two-way) ;;
  *) echo "door unparseable: '$door'"; exit 1 ;;
esac
head=$(gh pr view <n> --repo <owner/repo> --json headRefOid --jq .headRefOid)

verdict_sha=<the sha in "REVIEW: pass <sha>">
[ ${#verdict_sha} -ge 7 ] || { echo "verdict sha too short"; exit 1; }
case "$head" in
  "$verdict_sha"*) ;;
  *) echo "verdict is for $verdict_sha, head is $head — void, ask again"; exit 1 ;;
esac

if [ "$door" = "one-way" ]; then
  approval_sha=<the sha in "APPROVED <sha>">
  [ ${#approval_sha} -ge 7 ] || { echo "one-way door with no approval naming a commit"; exit 1; }
  case "$head" in
    "$approval_sha"*) ;;
    *) echo "approval is for $approval_sha, head is $head — void, ask again"; exit 1 ;;
  esac
fi

gh pr merge <n> --repo <owner/repo> --squash --match-head-commit "$head"
```

The binding is the `case` line: it refuses a verdict that names a different commit, which the flag
could never do. `--match-head-commit` then makes the server refuse if the head moves between that check
and the merge. Both are needed and neither substitutes for the other: the flag compares against the PR
head and never reads the verdict, so passing it the verdict's own sha would bind nothing, and skipping
the `case` line would accept a stale verdict entirely.

If either gate names a different commit, it is void: ask again. A squash merge produces a new commit;
the gates bind the branch head that was merged, not the squash sha.

## If the merge is refused as "not mergeable"

GitHub may not have computed mergeability in the seconds after a PR is created, so the first merge attempt
can be refused. Wait for it, without carrying the merge:

```bash
ok=0
for i in 1 2 3 4 5 6; do
  s=$(gh pr view <n> --repo <owner/repo> --json mergeable --jq .mergeable)
  [ "$s" = "MERGEABLE" ] && { ok=1; break; }
  [ "$s" = "CONFLICTING" ] && { echo "PR has conflicts; resolve before merging"; exit 1; }
  sleep 4
done
[ "$ok" = 1 ] || { echo "still not MERGEABLE after six checks"; exit 1; }
```

Then run the merge sequence above. A loop that carries the merge itself would merge with no gate check and
no `--match-head-commit`.

## After the merge

A merge that did not happen looks exactly like a quiet one. Ask the PR, not the log — a later commit makes
`git log` look wrong in both directions:

```bash
gh pr view <n> --repo <owner/repo> --json state,mergedAt --jq '"\(.state) \(.mergedAt)"'
```

`MERGED` with a timestamp means it happened. `OPEN` means it did not — most often because the first attempt
was refused as "not mergeable" — and the sequence above has to be run again.

**Editing the `Door:` line after a pass voids that pass.** The door is read from the pull request body, which
nobody binds to the head the verdict names, so a change from `one-way` to `two-way` removes the approval
branch while the verdict still matches. Treat the door call as part of what the reviewer approved, and if it
changes, ask for a fresh verdict.

## If a gate never arrives

Say so on the PR and stop. Do not merge on "seems fine", do not paraphrase an approval from earlier in
a session, and do not treat a reviewer's pass as a merge approval: it clears one of the two gates.
