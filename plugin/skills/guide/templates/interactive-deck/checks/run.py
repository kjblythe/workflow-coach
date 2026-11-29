#!/usr/bin/env python3
"""Run the deck's quick checks in headless Chrome (or Edge) and print the result.

    python3 checks/run.py           run the checks; exit 1 if any fails
    python3 checks/run.py --prove   plant a fault for each check in a copy of the deck and confirm
                                    each one is caught; exit 1 if a check misses its fault

The checks themselves live in checks.js and run against slides.js in a real browser, so they see
the slides exactly as the deck builds them. One reads files instead, here: fonts, which fails when a
font is loaded from outside the deck's folder, since the deck must run with no network. Set CHROME=/path/to/browser if none is found.
The browser runs with a fresh profile in a temporary folder, in its own process group; only that
group is stopped, and the folder is deleted afterwards.
"""
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DECK = HERE.parent

BROWSERS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

# One planted fault per check: (the check that must fail, what the fault is, the JavaScript appended to
# a copy of slides.js). Faults act on whatever slides the deck has, so --prove works on any deck.
FAULTS = [
    ("beats", "an element on a beat its slide doesn't have",
     "DECK.slides[0].html += '<i data-beat=\"99\"></i>';"),
    ("beats", "two slides sharing one id",
     "if (DECK.slides[1]) DECK.slides[1].id = DECK.slides[0].id; else DECK.slides.push(Object.assign({}, DECK.slides[0]));"),
    ("beats", "a build-up list with more items than its slide has beats",
     "DECK.slides[0].html += '<ul data-build>' + '<li>x</li>'.repeat(DECK.slides[0].beats.length + 1) + '</ul>';"),
    ("beats", "a change in place styled at a beat its slide doesn't have",
     "DECK.slides[0].css = (DECK.slides[0].css || '') + ' [data-slide=\"' + DECK.slides[0].id + '\"].at-99 .x { opacity: .5; }';"),
    ("beats", "an entrance the deck doesn't have",
     "DECK.slides[0].html += '<p data-in=\"swoosh\">x</p>';"),
    ("beats", "a count with no number in it",
     "DECK.slides[0].html += '<b data-count>soon</b>';"),
    ("notes", "a beat with no note",
     "DECK.notes = 'beat'; DECK.slides[0].beats[0] = { note: '' };"),
    ("timing", "a planned length far shorter than the notes",
     "DECK.minutes = 0.01;"),
    ("timing", "a planned length far longer than the notes",
     "DECK.minutes = 999;"),
    ("fonts", "a font loaded from a font service",
     "DECK.slides[0].css = (DECK.slides[0].css || '') + \" @import url('https://fonts.example.invalid/css2?family=Inter');\";"),
]

# A font from outside the folder: a font service, an @import of an outside address, or an @font-face
# whose source is an outside address.
OUTSIDE_FONT = re.compile(
    r"fonts\.googleapis\.com|fonts\.gstatic\.com|use\.typekit\.net|fonts\.bunny\.net"
    r"|@import\s+(?:url\()?\s*['\"]?(?:https?:)?//"
    r"|@font-face\s*\{[^}]*url\(\s*['\"]?(?:https?:)?//", re.I)


def fonts(deck_dir):
    deck_dir = Path(deck_dir)
    hits = []
    for p in sorted(deck_dir.rglob("*")):
        rel = p.relative_to(deck_dir)
        if not p.is_file() or p.suffix not in (".css", ".html", ".js") or rel.parts[0] in ("checks", "exports"):
            continue
        for m in OUTSIDE_FONT.finditer(p.read_text("utf-8", "replace")):
            hits.append(f"{rel} ({' '.join(m.group(0).split())[:50]})")
    if hits:
        return (f"FAIL fonts: a font is loaded from outside the deck's folder, so the deck needs a network: "
                f"{'; '.join(hits[:3])}. Copy the font into fonts/ (README, Fonts and images)")
    return "PASS fonts: every font comes from inside the deck's folder"



def browser():
    env = os.environ.get("CHROME")
    if env and Path(env).exists():
        return env
    for p in BROWSERS:
        if Path(p).exists():
            return p
    for name in ("google-chrome", "chromium", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    sys.exit("No Chrome, Edge or Chromium found. Set CHROME=/path/to/browser and run again.")


def stop_group(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError, AttributeError, OSError):
        pass


def run(deck_dir):
    """Return (passed, lines) for the deck in deck_dir."""
    page = (Path(deck_dir) / "checks" / "check.html").resolve().as_uri()
    profile = tempfile.mkdtemp(prefix="deck-check-")
    cmd = [browser(), "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
           "--user-data-dir=" + profile, "--virtual-time-budget=10000", "--dump-dom", page]
    kwargs = {"start_new_session": True} if os.name == "posix" else {}
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **kwargs)
    out = None
    try:
        out, _ = proc.communicate(timeout=90)
    except subprocess.TimeoutExpired:
        pass
    finally:                      # also on Ctrl-C: nothing left running, no profile left behind
        stop_group(proc)          # helpers of this browser only: its own process group
        proc.wait()
        shutil.rmtree(profile, ignore_errors=True)
    if out is None:
        return False, ["FAIL run: the browser did not finish within 90 s"]
    text = out.decode("utf-8", "replace")
    m = re.search(r"==CHECKS==(.*?)==END==", text, re.S)
    if not m:
        return False, ["FAIL run: the check page produced no result (open checks/check.html in a browser to see why)"]
    lines = [re.sub(r"<[^>]+>", "", l).strip() for l in re.split(r"</div>|\n", m.group(1))]
    lines = [l.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&").replace("&quot;", '"')
             for l in lines if l]
    lines = [l for l in lines if not l.startswith("RESULT:")] + [fonts(deck_dir)]
    failed = sorted({l.split(":")[0][5:] for l in lines if l.startswith("FAIL ")})
    lines.append("RESULT: FAIL (" + ", ".join(failed) + ")" if failed else "RESULT: PASS")
    return not failed, lines


def prove():
    ok, lines = run(DECK)
    if not ok:
        print("The deck must pass its checks before the checks can be proven:")
        print("\n".join("  " + l for l in lines))
        return 1
    missed = 0
    for check, what, js in FAULTS:
        tmp = Path(tempfile.mkdtemp(prefix="deck-prove-"))
        try:
            copy = tmp / "deck"
            shutil.copytree(DECK, copy, ignore=shutil.ignore_patterns(".git", "exports", "*.pdf"))
            with open(copy / "slides.js", "a") as fh:
                fh.write("\n/* planted fault */\n" + js + "\n")
            ok, lines = run(copy)
            caught = any(l.startswith("FAIL " + check + ":") for l in lines)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print(("caught " if caught else "MISSED ") + check + ": " + what)
        if not caught:
            missed += 1
            print("\n".join("  " + l for l in lines))
    print("every check caught its planted fault" if not missed else str(missed) + " check(s) missed a planted fault")
    return 1 if missed else 0


def main():
    if "--prove" in sys.argv[1:]:
        return prove()
    ok, lines = run(DECK)
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
