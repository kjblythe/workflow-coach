# Running a browser or helper process safely

Rendering a page means starting a browser (headless Chrome) or another program and stopping it after.
Done wrong, the stop step closes every app on the user's computer. It has happened: a command built a
list of processes with `grep` on a folder name, the folder name came out empty, `grep` matched every
process, and `kill -9` quit everything the user had open, Claude included. Copy this file word for word
into every brief for a helper that renders, records or runs a server.

**Pick a browser with no window.** The installed Google Chrome puts its icon in the user's Dock on every
start, even headless. Use the `CHROME` setting, then Playwright's headless shell, and the installed
Chrome only when neither is there. Of the headless shell, take the newest whole build by its number
(`-1000` before `-999`; Playwright writes `INSTALLATION_COMPLETE` once a download finishes), from
`PLAYWRIGHT_BROWSERS_PATH` when that is set and holds one, otherwise from all of Playwright's usual
folders. It runs in bash and in zsh, the Mac's own shell:
```bash
newest_shell() { find "$@" -mindepth 3 -maxdepth 3 -path '*/chromium_headless_shell-*/*/chrome-headless-shell' -type f 2>/dev/null |
  while IFS= read -r f; do b=${f%/*/*}; case ${b##*-} in (''|*[!0-9]*) continue;; esac
    [ -f "$b/INSTALLATION_COMPLETE" ] && echo "${b##*-} $f"; done | sort -n | tail -1 | cut -d' ' -f2-; }
C=${CHROME:-${PLAYWRIGHT_BROWSERS_PATH:+$(newest_shell "$PLAYWRIGHT_BROWSERS_PATH")}}
C=${C:-$(newest_shell "$HOME/Library/Caches/ms-playwright" "$HOME/.cache/ms-playwright")}
C=${C:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}
```

**Start it so you know its id, or so it ends itself.**
- Foreground, with a time limit, so it ends on its own:
  `perl -e 'alarm 40; exec @ARGV' "$C" --headless=new --user-data-dir="$P" ...`
- Or in the background, taking its id straight away: `"<program>" ... & PID=$!`

**Stop it only by that id:** `kill "$PID"`. Nothing else.

**Never:**
- find processes to stop with `ps`, `pgrep`, `lsof` or `grep`, or pipe any list into `kill` or `xargs kill`;
- stop anything by name or pattern (`pkill`, `killall`), even "only Chrome";
- use `kill -9` on anything you didn't start yourself and hold the id of.

**A folder variable that comes out empty must stop the command, not widen it.**
- Make the parent first, then the folder, and stop if that fails:
  `mkdir -p "$SCRATCH/tmp" && P=$(mktemp -d "$SCRATCH/tmp/prof-XXXX") || exit 1`
- Use it only with a guard: `"${P:?}"`, and `[ -d "$P" ]` before relying on it.
- Delete the profile folder after with `rm -rf "${P:?}"`, never with a bare `"$P"`.

**Leftovers.** If a browser you started is still running after its time limit, stop it by the id you
hold. A process you hold no id for is not yours: leave it, and say so in your report.
