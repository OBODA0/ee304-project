# Issue tracker

**Tracker:** GitHub Issues in `OBODA0/ee304-project` (private). Drive it with `gh`, authenticated
as `OBODA0` on Alfred. There is no other tracker, no local markdown fallback in use, and no
Projects board.

## Labels

| Label | Applied to | Meaning |
|---|---|---|
| `work:plan` | the one plan issue | the plan, an index of decisions, not a store |
| `work:grilling` | ticket | a decision resolved by talking it through |
| `work:research` | ticket | a fact gathered from outside the repo |
| `work:prototype` | ticket | a rough artifact exists to react to |
| `work:task` | ticket | manual work that must happen before a decision can be made |

`work:*` are the only labels a plan and its tickets carry. Do not add triage labels to them.

## Wayfinding operations

Verified 2026-11-26 on this repo: **native sub-issues** and **native issue dependencies** are both
enabled, so children and blockers render in the GitHub UI. Use them; do not fall back to body
conventions while they work.

```bash
R="OBODA0/ee304-project"

# the plan
gh issue create --repo "$R" --title "Plan: <effort>" --label "work:plan" --body-file plan.md

# a ticket
gh issue create --repo "$R" --title "<the question, as a title>"     --label "work:grilling" --body-file ticket.md

# make a ticket a child of the plan (needs the numeric id, not the number)
CHILD=$(gh api "repos/$R/issues/<ticket#>")
gh api -X POST "repos/$R/issues/<plan#>/sub_issues" -F sub_issue_id="$(echo "$CHILD" | jq .id)"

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
  labels=$(gh issue view "$n" --repo "$R" --json labels --jq '[.labels[].name] | join(",")')
  case "$labels" in *work:plan*) continue ;; esac
  open_blockers=$(gh api "repos/$R/issues/$n/dependencies/blocked_by" \
      --jq '[.[] | select(.state=="open")] | length')
  assignees=$(gh issue view "$n" --repo "$R" --json assignees --jq '.assignees | length')
  if [ "$open_blockers" = "0" ] && [ "$assignees" = "0" ]; then
    gh issue view "$n" --repo "$R" --json number,title --jq '"\(.number) \(.title)"'
  fi
done
```

**Fallback** if either feature is ever unavailable: list children as a task list in the plan body,
write blockers as a `Blocked by: #12, #13` line in the ticket body, and compute the frontier by
reading bodies instead of dependencies. Say so in the plan's Notes when it happens.

## Where things live

- Plan issue body: Destination, Notes, Decisions so far, Not yet specified, Out of scope.
- Ticket body: the question only. Answers go in a resolution comment, assets in links.
- Decisions that outlive the plan: `docs/adr/NNNN-title.md`. Shared vocabulary: `GLOSSARY.md`.

## Project board

- **Project:** `EE304 Project` — number **1**, <https://github.com/users/OBODA0/projects/1>, id `PVT_kwHOCqPEP84BtYEu`, linked to this repo.
- **Status field:** `PVTSSF_lAHOCqPEP84BtYEuzhrh19Y`, options:

| Status | Option id | Meaning |
|---|---|---|
| Backlog | `6a10620d` | not started |
| Ready | `79401d24` | specified, unclaimed |
| Claimed | `cafb1e82` | claim file pushed to main |
| In progress | `8146d1e2` | being worked |
| In review | `c76184c9` | PR open, review not yet posted |
| Done | `9fed08aa` | merged and closed |

**Setting an item's status** needs the item id (`gh project item-list 1 --owner OBODA0 --format json`):

```bash
gh api graphql -f query='
mutation($p:ID!,$i:ID!,$f:ID!,$o:String!){
  updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f,value:{singleSelectOptionId:$o}}){
    projectV2Item { id }
  }
}' -f p=PVT_kwHOCqPEP84BtYEu -f i=<item-id> \
   -f f=PVTSSF_lAHOCqPEP84BtYEuzhrh19Y -f o=cafb1e82
```

**Auth:** the fine-grained token `gh` normally uses can read projects but cannot create or edit them. Project-write commands need a token carrying the classic `project` scope:

```bash
GH_TOKEN=<classic token> gh project ... # or: export GH_TOKEN
```

Everything else (issues, PRs, labels, sub-issues, dependencies) works with the fine-grained token.
