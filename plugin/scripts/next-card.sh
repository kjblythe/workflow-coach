#!/bin/sh
# Recap, then the next card, with no typing in between.
#
# Claude Code runs this when Claude finishes a reply, in every session where the Workflow Coach plugin is
# installed: the plugin's hooks/hooks.json registers it once, so it stays registered after a saved
# session is reopened. It does nothing unless the reply ends on the line below, which only the plugin's
# skills write (shared/voice.md, Recap, then the card).
# When the reply's last line is "**Next card:** <topic>", it asks Claude Code
# to carry on, so the next question card appears by itself, and the user sees one line between the
# two: "Stop hook feedback: Next card: <topic>". Any other reply (a plan, an answer, a message that
# ends a stage) ends the turn as usual.
#
# It never asks twice in a row for nothing. Claude Code's own limit of 8 in a row resets at every tool
# call, a refused card included, so it can't stop that loop alone. When Claude Code is already carrying
# on because of a Stop hook (the documented stop_hook_active), this asks again only if the session's
# transcript shows a card answered since its last ask (found by the output this script prints): a card call (the API's own tool_use with name
# AskUserQuestion) and a result for that call's id that isn't an error. If the transcript can't be read,
# or shows no ask of its own, it stays quiet: one card fewer, never a loop. A turn the user started
# (stop_hook_active false: they typed, or reopened after Esc) always gets its card.
#
# Needs only sh and awk, so it runs on a stock Mac with nothing installed. It never blocks, never
# writes a file and always exits 0: if anything is off, the turn simply ends and the user types.
# A skill copied out of the plugin has no CLAUDE_PLUGIN_ROOT, so the command's "2>/dev/null || true"
# keeps the turn ending quietly, with no hook error; the user then types to go on.

awk '
  # Puts "with" back wherever "mark" stands (no gsub: awks differ on backslashes in its replacement).
  function restore(s, mark, with,    i, out) {
    out = ""
    while ((i = index(s, mark)) > 0) { out = out substr(s, 1, i - 1) with; s = substr(s, i + 1) }
    return out s
  }
  # The JSON string value of a top-level key, with each \n escape a line break and every other escape
  # kept as written; "\003" when the key is missing, null, not a string or cut off. Escaped backslashes
  # and quotes stand aside first (as bytes JSON never holds raw), so the first quote left is the
  # closing one. Whole-string substitutions keep a long reply fast.
  function value(json, name,    key, at, rest, end, v) {
    key = "\"" name "\""
    at = index(json, key)
    if (at == 0) return "\003"
    rest = substr(json, at + length(key))
    sub(/^[ \t\r\n]*:[ \t\r\n]*/, "", rest)
    if (substr(rest, 1, 1) != "\"") return "\003"
    rest = substr(rest, 2)
    gsub(/\\\\/, "\001", rest); gsub(/\\"/, "\002", rest)
    end = index(rest, "\"")
    if (end == 0) return "\003"
    v = substr(rest, 1, end - 1)
    gsub(/\\n/, "\n", v); gsub(/\\r/, "", v)
    return v
  }
  # The value of the last "id":"..." in s, or "".
  function last_id(s,    i, at, rest) {
    at = 0
    while ((i = index(substr(s, at + 1), "\"id\":\"")) > 0) at += i
    if (at == 0) return ""
    rest = substr(s, at + 6)
    return substr(rest, 1, index(rest, "\"") - 1)
  }
  # True when this hook should stay quiet: Claude Code is carrying on because of a Stop hook, and the
  # transcript does not show a card answered since this hook last asked for one.
  function asked_for_nothing(active, path,    l, s, i, from, id, ok, read, fired, pending, asked, next_result, src) {
    if (!active) return 0
    if (path == "\003" || path == "" || index(path, "\002")) return 1
    # Each escaped backslash back as one. A Windows path (C:\Users\... or \\server\share) then goes to
    # forward slashes, which Git Bash, its awk and its tail all read as the same file.
    path = restore(path, "\001", "\\")
    if (path ~ /^[A-Za-z]:\\/ || substr(path, 1, 2) == "\\\\") path = restore(path, "\\", "/")
    read = 0; fired = 0; pending = 0; next_result = 0
    # Only the last 8 MB of the log: the last ask and what followed it are recent, and the log of a long
    # session can run to hundreds of MB. A path that tail could misread is read whole. Spaces (a Windows
    # user folder), brackets and the tilde of a short name (RUNNER~1) stay as written inside the double quotes.
    if (path ~ /^([A-Za-z]:)?[A-Za-z0-9_\/.+~ ()-]+$/) src = "tail -c 8000000 \"" path "\" 2>/dev/null"; else src = ""
    while ((src != "" ? (src | getline l) : (getline l < path)) > 0) {
      read = 1
      # An ask by this hook: its own printed output, however the line around it is labelled. Not the
      # copies of the reminder Claude Code writes later, not text by Claude, not a file read.
      if (match(l, /additionalContext[\\"]*:[\\"]*Next card: /) && !index(l, "\"type\":\"assistant\"") && !index(l, "tool_result")) {
        fired = 1; pending = 1; split("", asked); next_result = 0; continue
      }
      # A card call after that ask: a tool_use block from the API (not the tool list), its id just before
      # the name; when the id comes after it instead, the next tool result is taken as its result.
      s = l
      while ((i = index(s, "\"name\":\"AskUserQuestion\"")) > 0) {
        from = (i > 200) ? i - 200 : 1
        if (index(substr(s, from, i - from), "\"tool_use\"") || index(substr(s, i + 24, 40), "\"tool_use\"")) {
          id = last_id(substr(s, from, i - from))
          if (id != "") asked[id] = 1; else next_result = 1
        }
        s = substr(s, i + 24)
      }
      # Its result: the same id (or the next result), and not an error (a refused or failed card).
      if (index(l, "tool_result") && index(l, "\"tool_use_id\":\"")) {
        ok = !index(l, "\"is_error\":true")
        if (next_result) { if (ok) pending = 0; next_result = 0 }
        else if (ok) for (id in asked) if (index(l, "\"tool_use_id\":\"" id "\"")) pending = 0
      }
    }
    if (src != "") close(src); else close(path)
    if (!read || !fired) return 1
    return pending
  }
  # Read the hook input whole (Claude Code sends one JSON object).
  { input = input $0 "\n" }
  END {
    msg = value(input, "last_assistant_message")
    if (msg == "\003") exit 0

    # The last line with any text on it.
    lines = split(msg, line, "\n")
    last = ""
    for (j = lines; j >= 1; j--) if (line[j] ~ /[^ \t]/) { last = line[j]; break }
    sub(/^[ \t]+/, "", last); sub(/[ \t]+$/, "", last)

    if (substr(last, 1, 14) != "**Next card:**") exit 0
    topic = substr(last, 15)
    sub(/^[ \t]+/, "", topic)
    if (topic == "") exit 0
    if (asked_for_nothing(match(input, /"stop_hook_active"[ \t\r\n]*:[ \t\r\n]*true/), value(input, "transcript_path"))) exit 0
    topic = restore(restore(topic, "\001", "\\" "\\"), "\002", "\\" "\"")
    # A topic is a few words. Cut a runaway one at a space, which never splits a character or an escape.
    if (length(topic) > 120) {
      cut = substr(topic, 1, 120)
      if (match(cut, /.* /)) topic = substr(cut, 1, RLENGTH - 1) "..."
    }
    printf "{\"hookSpecificOutput\":{\"hookEventName\":\"Stop\",\"additionalContext\":\"Next card: %s\"}}\n", topic
  }
'
exit 0
