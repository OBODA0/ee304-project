#!/usr/bin/env bash
# watch-pr.sh <owner/repo> <pr-number> [deadline-minutes] [interval-seconds]
#
# Polls one PR and EXITS as soon as a new comment arrives that starts with
# REVIEW: or APPROVED. The exit is the point: the calling agent gets a
# completion notice instead of having to wait inside a turn.
#
#   exit 0  a triggering comment exists (printed on stdout)
#   exit 1  deadline reached with nothing new
#   exit 2  usage or gh error

set -u
REPO=${1:?usage: watch-pr.sh owner/repo pr-number [deadline-min] [interval-s]}
PR=${2:?usage: watch-pr.sh owner/repo pr-number [deadline-min] [interval-s]}
DEADLINE_MIN=${3:-180}
INTERVAL=${4:-30}

end=$(( $(date +%s) + DEADLINE_MIN * 60 ))

triggering() {
  gh pr view "$PR" --repo "$REPO" --json comments \
    --jq '.comments[] | select(.body | test("^(REVIEW:|APPROVED)")) | "\(.id)\t\(.author.login)\t\(.createdAt)\t\(.body | split("\n")[0])"' \
    2>/dev/null || true
}

baseline=$(triggering)
[ -z "$baseline" ] && baseline="__none__"

while [ "$(date +%s)" -lt "$end" ]; do
  sleep "$INTERVAL"
  now=$(triggering)
  [ -z "$now" ] && continue
  new=$(comm -13 <(printf '%s\n' "$baseline" | sort) <(printf '%s\n' "$now" | sort))
  if [ -n "$new" ]; then
    printf 'woke: %s\n%s\n' "$(date -Is)" "$new"
    exit 0
  fi
done

echo "deadline: no REVIEW: or APPROVED comment in ${DEADLINE_MIN} min"
exit 1
