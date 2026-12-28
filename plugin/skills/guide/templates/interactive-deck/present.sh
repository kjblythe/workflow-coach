#!/usr/bin/env bash
# Open this deck in a browser that keeps drawing every window, ready to present (macOS).
#
#   bash present.sh                Chrome, this folder's index.html
#   bash present.sh edge           Microsoft Edge instead
#   bash present.sh chrome <url>   a hosted copy of the deck
#
# Why it exists: macOS reports a window on another Space, or one covered by another window, as
# hidden, and Chrome and Edge stop drawing it. The presenter view still says the audience is in
# step, but the audience window, or a call's share of it, sits frozen on the last slide it drew.
# --disable-backgrounding-occluded-windows turns that off. The browser reads it only when it starts,
# so a running browser is quit first (this asks), and it lasts until the browser quits: quit after
# the talk and the browser is back to normal. It costs some battery while on; it changes no security
# setting.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
case "${1:-chrome}" in
  chrome|Chrome) BROWSER="Google Chrome" ;;
  edge|Edge)     BROWSER="Microsoft Edge" ;;
  *) printf 'Usage: bash present.sh [chrome|edge] [url]\n'; exit 1 ;;
esac
TARGET="${2:-$HERE/index.html}"

if [ "$(uname)" != "Darwin" ]; then
  printf 'This launcher is for macOS. Elsewhere, start the browser with --disable-backgrounding-occluded-windows.\n'
  exit 1
fi
APP=""                  # installed for everyone, or for this user alone
for dir in /Applications "$HOME/Applications"; do
  if [ -d "$dir/$BROWSER.app" ]; then APP="$dir/$BROWSER.app"; break; fi
done
if [ -z "$APP" ]; then
  printf '%s is not in /Applications or %s/Applications. Try: bash present.sh %s\n' "$BROWSER" "$HOME" "$([ "$BROWSER" = "Google Chrome" ] && echo edge || echo chrome)"
  exit 1
fi

# The setting applies only at launch, so a browser that is already open has to be quit first.
if pgrep -xq "$BROWSER"; then
  printf '%s is open, and the setting only applies when it starts. Quit it and reopen it ready to present? [y/N] ' "$BROWSER"
  read -r answer
  case "$answer" in
    y|Y) osascript -e "quit app \"$BROWSER\"" ;;
    *) printf 'Nothing changed.\n'; exit 1 ;;
  esac
  for _ in $(seq 1 40); do pgrep -xq "$BROWSER" || break; sleep 0.25; done
  if pgrep -xq "$BROWSER"; then
    printf '%s is still open (a dialog may be waiting). Quit it yourself, then run this again.\n' "$BROWSER"
    exit 1
  fi
fi

open -na "$APP" --args --disable-backgrounding-occluded-windows "$TARGET"
case "$TARGET" in
  https://claude.ai/*) STEP1='Click the slide once, then press P: the presenter view opens in a new tab.
     Drag the audience tab out into a window of its own.' ;;
  *)     STEP1='Press P for the presenter view; allow the pop-up if asked.' ;;
esac
cat <<TXT

  Opened in $BROWSER with every window kept drawing.

  1. $STEP1
  2. Move the audience window to the room's screen and press F in it.
     On a call, share that window, not the whole screen.
  3. Quit $BROWSER after the talk to put the setting back.
TXT
