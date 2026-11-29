#!/usr/bin/env bash
# Check ladder: runs every registered check, fastest first, and prints one line per check.
#
#   checks/check.sh             run them all
#   checks/check.sh --list      list the registered checks without running them
#   checks/check.sh --known FILE "WHAT"   for a check: pass if checks/known.txt lists this case (below)
#   SKIP="Name one,Name two" checks/check.sh     skip checks for this run only (each skip is printed)
#
# On a failure it prints REFUSING, what broke and the command that fixes it, and exits 1.
# An advisory check prints "warn" and never fails the run.
# A passing check is silent beyond its "ok" line, except for output lines that begin with "known:" or
# "nothing to check yet:" (see No vacuous checks below). The first known: line is printed beside the
# "ok" (with a count of any more), so a check can pass while naming problems already acknowledged.
#
# Known problems. A problem already found is acknowledged in one of two places, so a new check doesn't
# fail on the day it is installed and only a new case fails:
#   - checks/known.txt, in every project: one line per known problem, fields separated by " | ":
#       id | file | what's wrong | the decision, or open | date found (YYYY-MM-DD)
#       K-1 | raw/signups/week-03.csv | volunteer id v114 appears twice | open | 2026-10-11
#     Ids are K-1, K-2, ... (never DQ-n). Lines starting with # are comments. A check asks about each case
#     it finds with `checks/check.sh --known FILE "WHAT"`: when a line has that file and that what's-wrong
#     text, it prints "known: K-n WHAT (open)" or "(decided: ...)" and exits 0; otherwise it prints the
#     case as new, with the line to add if it is accepted, and exits 1.
#   - with a database, its data-quality log: the check prints "known: DQ-n ..." through
#     python3 research/pipeline/flag.py known DQ-n, or, case by case, known --file PATH --key KEY. A flag
#     covers its problem while open, and for good once resolved by a decision on a file that is unchanged
#     ("known: DQ-n resolved by D-n: ..."). The data's problems belong there, not in known.txt.
# The ladder re-confirms EVERY known: line a check prints, not only the first: a K-n id must be listed
# in checks/known.txt, and a DQ-n id must pass python3 $FLAGS known DQ-n (FLAGS below). One line that
# fails confirmation fails the check. A check with several cases loops over them and fails if any case
# is new:
#   rc=0; for id in $(<repeated ids>); do checks/check.sh --known raw/signups/week-03.csv "volunteer id $id appears twice" || rc=1; done; exit $rc
#
# No vacuous checks. A check that has nothing to look at yet (no tables, no deliverable) must not pass
# in silence: it exits 0 and prints a line beginning "nothing to check yet:" naming what is missing.
# The ladder shows that line beside the "ok", like a known: note, and counts it in the summary. Prove
# such a check with a case it can see: plant a file with the fault, see it fail, remove the file, see
# the "nothing to check yet" note come back.
#
# To add a check, add one `register` line in the block below, in speed order (fastest first):
#   register "Name" "command to run" "command or step that fixes it" [required|advisory]
# A check passes when its command exits 0. Commands run from the folder above checks/.
# To switch a check off for good, delete its line or put a # in front of it, and remove its row from the
# project README's "What the checks mean" table, where every check is listed in plain words (a folder
# README that describes the check loses its row too).
#
# Portable bash 3.2 (the version macOS ships). No GNU-only flags, no `timeout` command.

set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LIMIT="${CHECK_TIME_LIMIT:-300}"   # seconds before a check is stopped and counted as failed
FLAGS="${FLAGS:-research/pipeline/flag.py}"   # confirms known: DQ-n lines; from ROOT; rename with the data folder
KNOWN="${KNOWN:-checks/known.txt}"             # the known-problems list; from ROOT

NAMES=(); CMDS=(); FIXES=(); KINDS=()
register() {
  NAMES+=("$1"); CMDS+=("$2"); FIXES+=("$3"); KINDS+=("${4:-required}")
}

# ---------------------------------------------------------------- registered checks (fastest first)

# Kept when the approved checks include "a check that the check scripts themselves run";
# otherwise delete this line.
register "Check scripts parse" \
  "for f in checks/*.sh; do bash -n \"\$f\" || exit 1; done" \
  "fix the syntax error bash reports in the file named above"

# Examples the setup skill adds when the project has them. Uncomment the ones that apply.
# register "Inbox unchanged" \
#   "python3 research/pipeline/manifest.py --check" \
#   "a file named above that changed or vanished: fetch the original again from where it came from (the export or email) or ask the user; research/backups/ holds database copies only. A file that arrived unloaded: python3 research/pipeline/ingest.py --write. Data changed in the database outside the scripts: find out what changed it; put back the backup from before the change, or rebuild from raw/ with ingest"
# Optional, for ongoing work: one line per analysis script that has a --check (the research README shows
# the pattern); it fails when a pull was loaded after the analysis last ran.
# register "Analysis up to date" \
#   "python3 research/pipeline/analyze_q1.py --check" \
#   "run the analysis named above (a pull was loaded but not analyzed), then python3 research/pipeline/export.py --write"
# register "Summaries up to date" \
#   "python3 research/pipeline/export.py --check" \
#   "if the export is only stale: find out what changed since the last script run before re-exporting (python3 research/pipeline/manifest.py --check); only when it passes, python3 research/pipeline/export.py --write. Any other problem above has its own Fix line"
# register "Export refusals still work" \
#   "python3 research/pipeline/export.py --self-test && python3 research/pipeline/means.py --self-test" \
#   "read the failed line; the export's guard, or the rule for averages, named there no longer refuses what it should"
# register "Loading and inbox checks still work" \
#   "python3 research/pipeline/ingest.py --self-test && python3 research/pipeline/manifest.py --self-test && python3 research/pipeline/flag.py --self-test" \
#   "read the failed line; the loading rule or manifest check named there no longer catches what it should"
# A check whose input may not exist yet says so (see No vacuous checks above):
# register "Every percentage shows its base" \
#   "set -- tables/*.csv; [ -e \"\$1\" ] || { echo 'nothing to check yet: no tables in tables/'; exit 0; }; ! grep -nE '[0-9]%' \"\$@\" | grep -vE 'of [0-9]+'" \
#   "give each percentage listed above its base (\"of N\"), taken from the script that computed it"
# register "No TODO left in the deliverable" \
#   "! grep -rn 'TODO' deliverable/" \
#   "resolve or remove each TODO listed above" advisory
# A check with several cases, each acknowledged or new (see Known problems above):
# register "Each volunteer id appears once" \
#   "rc=0; for id in \$(tail -n +2 raw/signups/week-03.csv | cut -d, -f1 | sort | uniq -d); do checks/check.sh --known raw/signups/week-03.csv \"volunteer id \$id appears twice\" || rc=1; done; exit \$rc" \
#   "a new repeated id is named above: decide which row counts, then add the line printed above to checks/known.txt with the decision"

# ---------------------------------------------------------------- runner (no need to edit below)

now_ms() {
  # Milliseconds since the epoch; falls back to whole seconds where perl is missing.
  if command -v perl >/dev/null 2>&1; then
    perl -MTime::HiRes=time -e 'printf "%d\n", time * 1000'
  else
    echo $(( $(date +%s) * 1000 ))
  fi
}

run_limited() {
  # Run a command with a time limit. macOS has no `timeout`, so perl does the job: the command runs
  # in its own process group, and when time is up the whole group is stopped (exit 142), so nothing
  # it started is left running. Without perl, the command runs with no limit.
  if command -v perl >/dev/null 2>&1; then
    perl -e '
      my $limit = shift @ARGV;
      my $pid = fork;
      die "fork failed\n" unless defined $pid;
      if ($pid == 0) { setpgrp(0, 0); exec @ARGV; exit 127; }
      $SIG{ALRM} = sub { kill "TERM", -$pid; sleep 1; kill "KILL", -$pid; waitpid($pid, 0); exit 142; };
      alarm $limit;
      waitpid($pid, 0);
      exit($? & 127 ? 128 + ($? & 127) : $? >> 8);
    ' "$LIMIT" bash -c "$1"
  else
    bash -c "$1"
  fi
}

skipped() {
  local name="$1" item
  local IFS=','
  for item in ${SKIP:-}; do
    item="$(printf '%s' "$item" | sed 's/^ *//; s/ *$//')"
    [ "$item" = "$name" ] && return 0
  done
  return 1
}

known_problems() {
  # Prints what is wrong with checks/known.txt, one line each; prints nothing when it is fine or absent.
  [ -f "$KNOWN" ] || return 0
  awk -F'|' '
    function trim(s) { gsub(/^[ \t]+|[ \t\r]+$/, "", s); return s }
    /^[ \t]*(#|$)/ { next }
    {
      where = FILENAME ":" FNR
      if (NF != 5) { print where ": needs 5 fields separated by \" | \" (id | file | what is wrong | decision or open | date)"; next }
      id = trim($1); dec = trim($4); day = trim($5)
      if (id !~ /^[A-Z]+-[0-9]+$/) print where ": the id " id " should look like K-1"
      if (id ~ /^DQ-/) print where ": " id " is a data-quality flag id; a flag lives in the flag log, and known.txt uses K-n"
      if (trim($2) == "" || trim($3) == "") print where ": the file and what is wrong must both be filled in"
      if (dec == "") print where ": the decision is empty; write the decision, or open"
      if (day !~ /^[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/) print where ": the date " day " should be YYYY-MM-DD"
      if (id in seen) print where ": " id " is listed twice"
      seen[id] = 1
    }' "$KNOWN"
}

known_lookup() {
  # $1 file, $2 what is wrong. Prints the known: line and returns 0, or returns 1 when no line matches.
  [ -f "$KNOWN" ] || return 1
  awk -F'|' -v file="$1" -v what="$2" '
    function trim(s) { gsub(/^[ \t]+|[ \t\r]+$/, "", s); return s }
    /^[ \t]*(#|$)/ || NF != 5 { next }
    trim($2) == trim(file) && tolower(trim($3)) == tolower(trim(what)) {
      dec = trim($4)
      printf "known: %s %s (%s)\n", trim($1), trim($3), (tolower(dec) == "open" ? "open" : "decided: " dec)
      found = 1; exit
    }
    END { exit found ? 0 : 1 }' "$KNOWN"
}

known_listed() {
  # $1 an id: is it a line of checks/known.txt?
  [ -f "$KNOWN" ] || return 1
  awk -F'|' -v id="$1" '
    function trim(s) { gsub(/^[ \t]+|[ \t\r]+$/, "", s); return s }
    /^[ \t]*(#|$)/ || NF != 5 { next }
    trim($1) == id { found = 1; exit }
    END { exit found ? 0 : 1 }' "$KNOWN"
}

next_known_id() {
  local n=""
  [ -f "$KNOWN" ] && n="$(sed -n 's/^[[:space:]]*K-\([0-9][0-9]*\)[[:space:]]*|.*/\1/p' "$KNOWN" | sort -n | tail -n 1)"
  echo "K-$(( ${n:-0} + 1 ))"
}

if [ "${1:-}" = "--known" ]; then
  if [ $# -ne 3 ] || [ -z "$2" ] || [ -z "$3" ]; then
    echo "usage: checks/check.sh --known FILE \"what is wrong\"" >&2
    exit 2
  fi
  cd "$ROOT" || exit 1
  bad="$(known_problems)"
  if [ -n "$bad" ]; then
    printf '%s\n' "$bad"
    echo "fix $KNOWN as named above, then run the checks again"
    exit 1
  fi
  known_lookup "$2" "$3" && exit 0
  printf 'new: %s: %s\n' "$2" "$3"
  printf '  not in %s. If it is accepted, add: %s | %s | %s | open | %s\n' "$KNOWN" "$(next_known_id)" "$2" "$3" "$(date +%Y-%m-%d)"
  exit 1
fi

if [ "${1:-}" = "--list" ]; then
  i=0
  while [ $i -lt ${#NAMES[@]} ]; do
    printf '  %-9s %s\n    runs: %s\n' "${KINDS[$i]}" "${NAMES[$i]}" "${CMDS[$i]}"
    i=$((i + 1))
  done
  exit 0
fi
if [ $# -gt 0 ]; then
  echo "usage: checks/check.sh [--list | --known FILE \"what is wrong\"]   (SKIP=\"Name,Name\" to skip checks for one run)" >&2
  exit 2
fi

if [ ${#NAMES[@]} -eq 0 ]; then
  echo "checks: none registered yet (add a register line to checks/check.sh)"
  exit 0
fi

cd "$ROOT" || exit 1
OUT="$(mktemp -t checks.XXXXXX)" || exit 1
FAILS="$(mktemp -t checks-fails.XXXXXX)" || exit 1
trap 'rm -f "$OUT" "$FAILS"' EXIT

failed=0; warned=0; passed=0; skips=0; known=0; empties=0
bad_known="$(known_problems)"
if [ -n "$bad_known" ]; then
  # A known-problems list nobody can read can't acknowledge anything: count it as a failed check.
  printf '  FAIL  Known problems list (%s)\n' "$KNOWN"
  failed=$((failed + 1))
  {
    printf '\nKnown problems list (%s)\n' "$KNOWN"
    printf '%s\n' "$bad_known" | sed 's/^/    /'
    printf '  Fix: correct each line named above; the header of checks/check.sh shows the form\n'
  } >>"$FAILS"
fi
i=0
while [ $i -lt ${#NAMES[@]} ]; do
  name="${NAMES[$i]}"; cmd="${CMDS[$i]}"; fix="${FIXES[$i]}"; kind="${KINDS[$i]}"
  i=$((i + 1))
  if skipped "$name"; then
    printf '  skip  %s (SKIP for this run)\n' "$name"
    skips=$((skips + 1))
    continue
  fi
  start=$(now_ms)
  run_limited "$cmd" >"$OUT" 2>&1
  code=$?
  secs=$(awk -v ms=$(( $(now_ms) - start )) 'BEGIN { printf "%.1f", ms / 1000 }')
  note="$(grep -m 1 '^known:' "$OUT" | cut -c 1-140)"
  notes=$(grep -c '^known:' "$OUT")
  empty="$(grep -m 1 '^nothing to check yet' "$OUT" | cut -c 1-140)"
  if [ $code -eq 0 ] && [ -n "$note" ]; then
    # Every known: line must still be acknowledged, not only the first; one that isn't fails the check.
    unconfirmed=0
    while IFS= read -r line; do
      id="$(printf '%s\n' "$line" | sed -n 's/^known: \([^ ]*\).*/\1/p')"
      case "$id" in
        DQ-[0-9]*)
          if [ ! -f "$FLAGS" ]; then
            echo "not confirmed: $id: no flag log at $FLAGS" >>"$OUT"; unconfirmed=$((unconfirmed + 1))
          elif ! said="$(python3 "$FLAGS" known "$id" 2>&1 </dev/null)"; then
            printf '%s\nnot confirmed: %s no longer covers the problem (above)\n' "$said" "$id" >>"$OUT"
            unconfirmed=$((unconfirmed + 1))
          fi ;;
        *)
          if [ -z "$id" ] || ! known_listed "$id" </dev/null; then
            echo "not confirmed: '$line' names no line of $KNOWN" >>"$OUT"; unconfirmed=$((unconfirmed + 1))
          fi ;;
      esac
    done <<EOF_KNOWN
$(grep '^known:' "$OUT")
EOF_KNOWN
    if [ $unconfirmed -gt 0 ]; then
      code=1
      fix="each line marked 'not confirmed' above is a problem no longer acknowledged, so it counts again: fix it, or acknowledge it again (a line in $KNOWN, or a flag, with the decision)"
    fi
  fi
  if [ $code -eq 0 ]; then
    shown="${note:-$empty}"
    [ -n "$note" ] && [ "$notes" -gt 1 ] && shown="$shown (+$((notes - 1)) more known)"
    printf '  ok    %s (%ss)%s\n' "$name" "$secs" "${shown:+: $shown}"
    passed=$((passed + 1))
    if [ -n "$note" ]; then known=$((known + 1)); elif [ -n "$empty" ]; then empties=$((empties + 1)); fi
    continue
  fi
  why=""
  [ $code -eq 142 ] && why=" (stopped after ${LIMIT}s)"
  if [ "$kind" = "advisory" ]; then
    first="$(grep -m 1 . "$OUT" | cut -c 1-100)"
    printf '  warn  %s (%ss)%s%s\n' "$name" "$secs" "$why" "${first:+: $first}"
    warned=$((warned + 1))
    continue
  fi
  printf '  FAIL  %s (%ss)%s\n' "$name" "$secs" "$why"
  failed=$((failed + 1))
  {
    printf '\n%s%s\n' "$name" "$why"
    tail -n 12 "$OUT" | sed 's/^/    /'
    printf '  Fix: %s\n' "$fix"
  } >>"$FAILS"
done

if [ $failed -gt 0 ]; then
  printf '\nREFUSING: %d check(s) failed.\n' "$failed"
  cat "$FAILS"
  exit 1
fi
summary="checks passed: $passed"
extra=""
[ $known -gt 0 ] && extra="$known noting a known issue"
[ $empties -gt 0 ] && extra="${extra:+$extra, }$empties with nothing to check yet"
[ -n "$extra" ] && summary="$summary ($extra)"
[ $warned -gt 0 ] && summary="$summary, $warned advisory warning(s)"
[ $skips -gt 0 ] && summary="$summary, $skips skipped"
echo "$summary"
exit 0
