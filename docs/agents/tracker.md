# Issue tracker

**Tracker:** GitHub Issues in `OBODA0/ee304-project` (private). Drive it with `gh`, authenticated
as `OBODA0` on Alfred. There is no other tracker, no local markdown fallback in use, and no
Projects board.

## Labels

| Label | Applied to | Meaning |
|---|---|---|
| `wayfinder:map` | the one map issue | the map, an index of decisions, not a store |
| `wayfinder:grilling` | ticket | a decision resolved by talking it through |
| `wayfinder:research` | ticket | a fact gathered from outside the repo |
| `wayfinder:prototype` | ticket | a rough artifact exists to react to |
| `wayfinder:task` | ticket | manual work that must happen before a decision can be made |

`wayfinder:*` are the only labels a map and its tickets carry. Do not add triage labels to them.

## Wayfinding operations

Verified 2026-11-26 on this repo: **native sub-issues** and **native issue dependencies** are both
enabled, so children and blockers render in the GitHub UI. Use them; do not fall back to body
conventions while they work.

```bash
R="OBODA0/ee304-project"

# the map
gh issue create --repo "$R" --title "Map: <effort>" --label "wayfinder:map" --body-file map.md

# a ticket
gh issue create --repo "$R" --title "<the question, as a title>"     --label "wayfinder:grilling" --body-file ticket.md

# make a ticket a child of the map (needs the numeric id, not the number)
CHILD=$(gh api "repos/$R/issues/<ticket#>")
gh api -X POST "repos/$R/issues/<map#>/sub_issues" -F sub_issue_id="$(echo "$CHILD" | jq .id)"

# X is blocked by Y (again: numeric ids)
Y=$(gh api "repos/$R/issues/<Y#>" --jq .id)
gh api -X POST "repos/$R/issues/<X#>/dependencies/blocked_by" -F issue_id="$Y"

# claim
gh issue edit <n> --repo "$R" --add-assignee @me

# resolve
gh issue comment <n> --repo "$R" --body-file resolution.md
gh issue close <n> --repo "$R"
```

**Frontier** — open, unassigned, no *open* blockers:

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

**Fallback** if either feature is ever unavailable: list children as a task list in the map body,
write blockers as a `Blocked by: #12, #13` line in the ticket body, and compute the frontier by
reading bodies instead of dependencies. Say so in the map's Notes when it happens.

## Where things live

- Map issue body: Destination, Notes, Decisions so far, Not yet specified, Out of scope.
- Ticket body: the question only. Answers go in a resolution comment, assets in links.
- Decisions that outlive the map: `docs/adr/NNNN-title.md`. Shared vocabulary: `GLOSSARY.md`.
