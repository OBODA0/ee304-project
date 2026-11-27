# Architecture decisions

One file per decision: `NNNN-short-title.en.md` and `NNNN-short-title.tr.md`, numbered in order and
never renumbered.

```markdown
# NNNN — Title

- Date:
- Status: accepted | superseded by NNNN

## Context
## Decision
## Consequences
```

ADRs are append-only. To change a decision, write a new ADR that supersedes the old one and set the
old one's status — do not edit history.

Written when a decision is made, by `skills/grill-with-docs/SKILL.md` or by hand. A decision that
lives only in a chat will be re-decided.
