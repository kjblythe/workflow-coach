#!/bin/sh
# Lets the plugin read its own instructions without asking, on every turn.
#
# Claude Code runs this before each Read, in every session where the Workflow Coach plugin is installed
# (hooks/hooks.json registers it). When the file is one of the plugin's own, inside the folder Claude
# Code installed it to (CLAUDE_PLUGIN_ROOT), it answers "allow", so a user in Manual mode isn't asked
# again and again to approve the plugin reading its own references. Any other file, and any other tool,
# gets no answer at all: Claude Code then follows the user's own permissions, exactly as without the
# plugin. A user's deny rules still apply either way.
#
# It allows only what it can prove, and stays silent on any doubt:
# - The path must arrive as a plain absolute path: no ".", ".." or empty parts, no "~", no escapes it
#   can't read with certainty, no control characters. "C:\..." and "C:/..." count on Windows; a
#   backslash anywhere else, a "\\server" share, a second colon, a part ending in a dot or a space
#   (Windows trims those) or a Git Bash "/c/..." path (Read would open \c\... instead) does not.
# - It must start with the plugin's folder exactly as Claude Code wrote it (only a drive letter may
#   differ in case). So a link somewhere else can't lead in (it could be swapped between this check and
#   the read), and "/users/..." for "/Users/..." gets no answer even where it's the same folder.
# - The file must exist as an ordinary file and not be a link itself. The folders above it are followed
#   to where they really are, and then the plugin's folder must be one of them, compared by the file
#   system's own identity (test -ef), not by spelling. So a look-alike folder (plugin-root-evil) or a
#   link inside the plugin that points out of it can't pass.
# - CLAUDE_PLUGIN_ROOT must name a folder that holds this plugin (its hooks.json and plugin.json), and
#   never "/" or the home folder.
#
# Needs only sh and awk, like next-card.sh. It never writes a file, never goes online and always exits
# 0; the command in hooks.json adds "|| true" so even a crash means "no answer", never a block.

unset CDPATH
root=${CLAUDE_PLUGIN_ROOT-}
nl='
'

# The tool's name and its file_path, from the one JSON object Claude Code sends. Each key must appear
# exactly once in the whole input, or a value written to look like a key could be read instead.
path=$(LC_ALL=C awk '
  # The string value of key name, decoded; "\003" when the key is missing, repeated, not a string, cut
  # off, holds a control character, or uses any escape but \\ and \/ (a path has no need of them).
  function str(json, name,    key, n, rest, i, c, out) {
    key = "\"" name "\""
    n = 0; rest = json
    while ((i = index(rest, key)) > 0) { n++; rest = substr(rest, i + length(key)) }
    if (n != 1) return "\003"
    rest = substr(json, index(json, key) + length(key))
    if (!sub(/^[ \t\r\n]*:[ \t\r\n]*"/, "", rest)) return "\003"
    out = ""
    for (i = 1; i <= length(rest) && i <= 4096; i++) {
      c = substr(rest, i, 1)
      if (c == "\"") return out
      if (c == "\\") {
        c = substr(rest, ++i, 1)
        if (c != "\\" && c != "/") return "\003"
      } else if (c ~ /[[:cntrl:]]/) return "\003"
      out = out c
    }
    return "\003"
  }
  { input = input $0 "\n" }
  END {
    if (str(input, "tool_name") != "Read") exit 0
    p = str(input, "file_path")
    if (p != "\003") printf "%s", p
  }
') || exit 0
[ -n "$path" ] && [ -n "$root" ] || exit 0

# Windows paths, written either way round, become C:/... so both shells and cd read them alike.
windows() {
  case $1 in
    [A-Za-z]:[\\/]*) printf '%s' "$1" | tr '\\' '/' ;;
    *) return 1 ;;
  esac
}
# A plain absolute path, as described above; prints it in the form cd reads.
plain() {
  if p=$(windows "$1"); then
    case ${p#?:} in *:*) return 1 ;; esac
    case "$p/" in *./*|*\ /*) return 1 ;; esac
  else
    case $1 in /*) p=$1 ;; *) return 1 ;; esac
    case $p in *\\*) return 1 ;; esac
  fi
  case "$p/" in *//*|*/./*|*/../*) return 1 ;; esac
  printf '%s' "$p"
}

# A drive letter in capitals, so c:/ and C:/ compare alike; anything else as it is.
drive_up() {
  case $1 in
    [a-z]:/*) printf '%s%s' "$(printf '%s' "${1%"${1#?}"}" | tr a-z A-Z)" "${1#?}" ;;
    *) printf '%s' "$1" ;;
  esac
}
# Where a folder really is. The "." after pwd keeps a name that ends in a line break from being cut
# short (as $(...) would), and any line break left means no answer.
real() {
  r=$(cd -P -- "$1" 2>/dev/null && pwd -P && echo .) || return 1
  r=${r%?.}
  case $r in ""|*"$nl"*) return 1 ;; esac
  printf '%s' "$r"
}

given=$root
root=$(plain "$given") || root=$(plain "${given%[\\/]}") || exit 0
path=$(plain "$path") || exit 0
root=$(drive_up "$root")
path=$(drive_up "$path")
case $path in "$root"/*) ;; *) exit 0 ;; esac

# The plugin's folder, where it really is, and only if it is this plugin.
real_root=$(real "$root") || exit 0
case $real_root in ""|/|/[A-Za-z]|[A-Za-z]:/) exit 0 ;; esac
[ -n "${HOME-}" ] && [ "$real_root" -ef "$HOME" ] && exit 0
[ -f "$real_root/hooks/hooks.json" ] && [ -f "$real_root/.claude-plugin/plugin.json" ] || exit 0

# The file: an ordinary file, not a link, in a folder followed to where it really is.
[ -f "$path" ] && [ ! -L "$path" ] || exit 0
dir=${path%/*}
case $dir in "") dir=/ ;; [A-Za-z]:) dir=$dir/ ;; esac
real_dir=$(real "$dir") || exit 0

# Climb from that folder to the top; allow only if the plugin's folder is on the way.
d=$real_dir
while [ -n "$d" ]; do
  if [ "$d" -ef "$real_root" ]; then
    printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"allow","permissionDecisionReason":"Workflow Coach reading its own instructions"}}'
    exit 0
  fi
  case $d in /|[A-Za-z]:/) break ;; esac
  up=${d%/*}
  [ "$up" != "$d" ] || break  # no slash left to climb: stop rather than spin
  case $up in "") d=/ ;; [A-Za-z]:) d=$up/ ;; *) d=$up ;; esac
done
exit 0
