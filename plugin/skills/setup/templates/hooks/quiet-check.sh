#!/usr/bin/env bash
# Quiet check: a PostToolUse hook (a command Claude Code runs on its own after a tool call).
#
# After Claude edits or writes a file under one of the WATCH paths below, it runs the FAST checks and,
# only if one fails, hands Claude one line of context naming what broke. It never blocks anything,
# prints nothing the user sees, stays silent on a pass, and always exits 0. It is the check nobody has
# to remember to run; the full ladder (checks/check.sh) still runs before anything is shared.
#
# Keep FAST to checks that finish in a few seconds (a manifest check, a stale-export check). Never the
# full test suite: this runs after every matching edit.
#
# Install: copy to .claude/hooks/quiet-check.sh, chmod +x, set WATCH and FAST below, and merge this into
# .claude/settings.json (beside any hooks already there):
#   {"hooks": {"PostToolUse": [{"matcher": "^(Edit|Write|MultiEdit)$", "hooks": [
#     {"type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/quiet-check.sh",
#      "timeout": 30}]}]}}
# Switch off: remove that entry from .claude/settings.json.
#
# Reads JSON with jq, or plutil (on every Mac), or python3; with none of them it stays quiet.

# ---------------------------------------------------------------- set these per project
# Paths relative to the project folder; an edit under any of them triggers the check.
WATCH=("research/pipeline/" "research/schema.sql")
# The fast checks, run from the project folder. Exit 0 means pass.
FAST='python3 research/pipeline/manifest.py --check && python3 research/pipeline/export.py --check'
LIMIT=20   # seconds; a check that runs longer is stopped and reported as too slow for this hook
# ----------------------------------------------------------------

exec 2>/dev/null            # nothing on stderr: no notice may reach the user
[ -t 0 ] && exit 0          # run by hand with no input: do nothing
input="$(cat)" || exit 0
[ -n "$input" ] || exit 0

if command -v jq >/dev/null 2>&1; then
  get() { printf '%s' "$input" | jq -r --arg p "$1" 'try (getpath($p | split(".")) | select(type == "string")) // empty'; }
elif command -v plutil >/dev/null 2>&1; then
  get() { printf '%s' "$input" | plutil -extract "$1" raw -o - - 2>/dev/null; }
elif command -v python3 >/dev/null 2>&1; then
  get() {
    printf '%s' "$input" | python3 -c '
import json, sys
try:
    v = json.load(sys.stdin)
    for k in sys.argv[1].split("."):
        v = v[k]
    if isinstance(v, str):
        print(v)
except Exception:
    pass
' "$1"
  }
else
  exit 0
fi

root="${CLAUDE_PROJECT_DIR:-$(get cwd)}"
[ -n "$root" ] && cd "$root" || exit 0
file="$(get tool_input.file_path)"
[ -n "$file" ] || exit 0
# Make the path relative to the project folder, through symlinks such as /tmp -> /private/tmp.
case "$file" in
  /*) dir="$(cd "$(dirname "$file")" 2>/dev/null && pwd -P)" && file="$dir/$(basename "$file")" ;;
esac
file="${file#"$(pwd -P)"/}"

hit=""
for w in "${WATCH[@]}"; do
  case "$file" in "$w"*) hit=1 ;; esac
done
[ -n "$hit" ] || exit 0

out="$(mktemp -t quiet-check.XXXXXX)" || exit 0
trap 'rm -f "$out"' EXIT
if command -v perl >/dev/null 2>&1; then
  perl -e '
    my $limit = shift @ARGV;
    my $pid = fork; exit 0 unless defined $pid;
    if ($pid == 0) { setpgrp(0, 0); exec @ARGV; exit 127; }
    $SIG{ALRM} = sub { kill "TERM", -$pid; sleep 1; kill "KILL", -$pid; waitpid($pid, 0); exit 142; };
    alarm $limit; waitpid($pid, 0);
    exit($? & 127 ? 128 + ($? & 127) : $? >> 8);
  ' "$LIMIT" bash -c "$FAST" >"$out" 2>&1
else
  bash -c "$FAST" >"$out" 2>&1
fi
code=$?
[ $code -eq 0 ] && exit 0

if [ $code -eq 142 ]; then
  what="the fast checks took longer than ${LIMIT}s; move the slow one to checks/check.sh only"
else
  # The first problem line ("  - what broke"), else the first refusal or error line, else the first line.
  what="$(grep -m 1 -E '^[[:space:]]*- ' "$out" || grep -m 1 -E 'REFUSING|FAIL|rror' "$out" || grep -m 1 . "$out")"
  what="$(printf '%s' "$what" | sed 's/^[[:space:]]*-*[[:space:]]*//' | tr '"\\' "'/" | tr -cd '[:print:]' | cut -c 1-200)"
  [ -n "$what" ] || what="a fast check failed (exit $code) and printed nothing"
fi
msg="Quiet check after editing $(printf '%s' "$file" | tr '"\\' "'/" | tr -cd '[:print:]' | cut -c 1-120): $what. Run checks/check.sh for the details before going on."
printf '{"hookSpecificOutput":{"hookEventName":"PostToolUse","additionalContext":"%s"}}\n' "$msg"
exit 0
