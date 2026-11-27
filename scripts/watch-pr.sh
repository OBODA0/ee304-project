#!/usr/bin/env bash
# watch-pr.sh <owner/repo> <pr-number> [deadline-minutes] [interval-seconds]
#
# Polls one PR and EXITS as soon as a NEW comment arrives whose first line starts
# with REVIEW: or APPROVED. The exit is the point: a completion notice wakes the
# calling agent instead of it sitting in a turn.
#
#   exit 0  a new triggering comment exists (printed on stdout)
#   exit 1  deadline reached, or the PR is no longer open
#   exit 2  bad arguments, or the PR could not be read at startup
#
# A failed read is never treated as an empty read: if gh cannot be queried the
# iteration is skipped. Collapsing an error into "no comments" would make every
# historical comment look new.

set -u

REPO=${1:-}
PR=${2:-}
DEADLINE_MIN=${3:-180}
INTERVAL=${4:-30}

die() { printf 'watch-pr: %s\n' "$1" >&2; exit 2; }

[ -n "$REPO" ] && [ -n "$PR" ] || die "usage: watch-pr.sh owner/repo pr-number [deadline-min] [interval-s]"
case "$PR" in ''|*[!0-9]*) die "pr-number must be an integer, got '$PR'";; esac
case "$DEADLINE_MIN" in ''|*[!0-9]*) die "deadline must be an integer (minutes), got '$DEADLINE_MIN'";; esac
case "$INTERVAL" in ''|*[!0-9]*) die "interval must be an integer (seconds), got '$INTERVAL'";; esac
[ "$INTERVAL" -ge 5 ] || die "interval must be >= 5 seconds, got '$INTERVAL'"
[ "$DEADLINE_MIN" -ge 1 ] || die "deadline must be >= 1 minute, got '$DEADLINE_MIN'"

command -v jq >/dev/null 2>&1 || die "jq is required"
command -v gh >/dev/null 2>&1 || die "gh is required"

# Print the JSON for the PR. Returns non-zero if gh failed or timed out.
fetch() {
  timeout 20 gh pr view "$PR" --repo "$REPO" --json state,comments 2>/dev/null
}

# Triggering comments as "id<TAB>author<TAB>createdAt<TAB>first line".
triggers_from() {
  printf '%s' "$1" | jq -r '
    .comments[]
    | select(.body | test("^(REVIEW:|APPROVED)"))
    | [.id, .author.login, .createdAt, (.body | split("\n")[0])]
    | @tsv' 2>/dev/null
}

# --- baseline: must succeed, or we do not start at all -----------------------
raw=""
ok=0
for attempt in 1 2 3; do
  if raw=$(fetch); then ok=1; break; fi
  [ "$attempt" -lt 3 ] && sleep 5
done
[ "$ok" -eq 1 ] || die "could not read $REPO#$PR at startup; refusing to guess a baseline"

baseline=$(triggers_from "$raw" | sort)
[ -z "$baseline" ] && baseline="__none__"

end=$(( $(date +%s) + DEADLINE_MIN * 60 ))

while [ "$(date +%s)" -lt "$end" ]; do
  sleep "$INTERVAL"

  if ! raw=$(fetch); then
    printf 'watch-pr: read failed, retrying (%s)\n' "$(date -Is)" >&2
    continue
  fi

  state=$(printf '%s' "$raw" | jq -r '.state' 2>/dev/null)
  if [ "$state" != "OPEN" ]; then
    printf 'watch-pr: PR is %s, stopping\n' "$state"
    exit 1
  fi

  now=$(triggers_from "$raw" | sort)
  [ -z "$now" ] && continue

  new=$(comm -13 <(printf '%s\n' "$baseline" | sort) <(printf '%s\n' "$now" | sort))
  if [ -n "$new" ]; then
    printf 'woke: %s\n%s\n' "$(date -Is)" "$new"
    exit 0
  fi
done

printf 'watch-pr: deadline of %s min reached with no new REVIEW: or APPROVED comment\n' "$DEADLINE_MIN"
exit 1
