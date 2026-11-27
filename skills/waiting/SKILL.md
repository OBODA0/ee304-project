---
name: waiting
description: Wait for a review verdict and, on a one-way door, a human approval without sitting in a turn. Use after opening a PR, and whenever a merge is blocked on something a human or a reviewer has to do.
---

# Waiting

Two gates must clear before a merge: the review verdict, and — only for a one-way door — a human
approval. Either may arrive first. Neither is sufficient alone.

## Read before you watch

The watcher snapshots the comments that already exist when it starts and reports only what arrives
afterwards. So before any run:

```bash
gh pr view <n> --repo <owner/repo> --json state,headRefOid,comments,reviews
```

Read what is already there: the verdict, the approval, the head commit they name. If both gates
already hold for the current head, merge — do not start a watcher to discover something you could have
read.

## Then watch, and end the turn

```bash
scripts/watch-pr.sh <owner/repo> <n> 180
```

It polls every 30 s. Exit 0 on the first new comment whose first line starts with `REVIEW:` or
`APPROVED` (that first line is all it prints); exit 1 at the deadline or when the PR stops being open;
exit 2 on bad arguments or when the PR cannot be read at startup. The process exit is what wakes the
agent, so end the turn rather than waiting inside it.

## After the wake

- **One gate seen:** read the PR again. If the other gate already held, merge; if not, start the
  watcher again for it.
- **Both seen:** merge.
- **Exit 1:** read the PR yourself. The watcher never decides a merge; it only stops you waiting blind.

## Approval sources

All three end up recorded on the PR:

- a comment starting with `APPROVED`;
- a GitHub review approval — the watcher reads `.comments` only, so transcribe the review approval into
  a comment;
- the human saying so in chat, transcribed verbatim with its source and time:
  `APPROVED <sha> (via chat, <date time>) — "<their exact words>"`.

Never paraphrase, and never invent a worked example with a real-looking quote: a fabricated record is
indistinguishable from a true one, which is the property the whole gate depends on.

## Bind both gates to a commit

An unbound verdict or approval describes code that may no longer exist.

- The reviewer ends its verdict `REVIEW: pass <sha>` or `REVIEW: block <sha>`, naming the head it read.
- Every approval names the same commit.
- Before merging, compare against the **PR head**, not the local checkout:

```bash
sha=$(gh pr view <n> --repo <owner/repo> --json headRefOid --jq .headRefOid)
gh pr merge <n> --repo <owner/repo> --squash --match-head-commit "$sha"
```

`--match-head-commit` is the check that matters, because the merge acts on the PR head, not on
whatever the working tree holds. If either gate names a different commit, it is void — ask again. A
squash merge produces a new commit; the gates bind the branch head that was merged, not the squash sha.

## If a gate never arrives

Say so in the PR and stop. Do not merge on "seems fine", do not paraphrase an approval from earlier in
a session, and do not treat a reviewer's pass as a merge approval: it is one of the two gates.
