#!/usr/bin/env python3
"""Run the deck's quick checks in headless Chrome (or Edge) and print the result.

    python3 checks/run.py           run the checks; exit 1 if any fails
    python3 checks/run.py --prove   plant a fault for each check in a copy of the deck and confirm
                                    each one is caught, then good decks that look a little like a
                                    fault, which must pass; exit 1 if a check gets either wrong

The checks themselves live in checks.js and run against slides.js in a real browser, so they see
the slides exactly as the deck builds them. Two run here instead: offline fails when the deck fetches
anything from outside its folder (a font, a script, an image, data), since it must run with no network. It
reads the files the deck reaches from index.html, and the browser's own record of what the deck and its live pieces asked for while every
beat played, with every outside address refused, so nothing leaves the machine; print prints the deck's
print view to a PDF and fails unless it has exactly one page per slide (a stray element,
such as a hidden notice fixed to the window, adds a blank page). The browser is CHROME=/path/to/browser
when set, then Playwright's headless shell, then an installed Chrome, Edge or Chromium.

Then the craft warnings (craft.js, in checks/craft.html, which plays the real deck): captions narrating
the motion, and something that never stops moving. They print WARN and never fail the run; a measuring
page that couldn't run prints FAIL craft, so "nothing found" and "not measured" never look the same.
Two more run there and do fail: scale, a mark carrying data-value drawn longer or shorter than its
number on its chart's scale (README, Drawn to scale); and overflow, words that run past a slide's edge,
where the slide cuts them off.

    python3 checks/run.py --film 3.2   film slide 3's beat 2 as a strip of frames, about every half
                                       second from the press until it rests, into checks/film/
The browser runs with a fresh profile in a temporary folder, in its own process group (on Windows, its
own process tree); only that is stopped, and the folder is deleted afterwards.
"""
import html
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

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

# A live piece on slide 1, written into its own address (a data: page), that sends the message given to
# planted(...) when it loads. Used by the piece faults below.
PIECE = ("function planted(msg) { const s = DECK.slides[0]; s.html += '<div data-piece></div>';"
         " s.piece = { src: 'data:text/html,' + encodeURIComponent('<script>parent.postMessage('"
         " + JSON.stringify(msg) + \", '*')<\\/script>\"), frame: 'window', steps: 1 }; }"
         " const QUIET = { type: 'piece:ready', steps: 1, motion: [0], words: [] }; ")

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
    ("beats", "a count written with a decimal comma, which would run to 25%",
     "DECK.slides[0].html += '<b data-count>2,5%</b>';"),
    ("beats", "a count written with a space between thousands, which would run to 1",
     "DECK.slides[0].html += '<b data-count>1 600</b>';"),
    ("beats", "a count on a line with two numbers, which would count the wrong one",
     "DECK.slides[0].html += '<b data-count>Q3 2026: 40%</b>';"),
    ("beats", "a count written with a point between thousands, which reads two ways",
     "DECK.slides[0].html += '<b data-count>1.600</b>';"),
    ("beats", "a count on a decimal with no figure before the point, which would pass .9 on its way to .25",
     "DECK.slides[0].html += '<b data-count>.25</b>';"),
    ("beats", "a count on a fraction, which would show 1½ on its way to 2½",
     "DECK.slides[0].html += '<b data-count>2½</b>';"),
    ("notes", "a beat with no note",
     "DECK.notes = 'beat'; DECK.slides[0].beats[0] = { note: '' };"),
    ("timing", "a planned length far shorter than the notes",
     "DECK.minutes = 0.01;"),
    ("timing", "a planned length far longer than the notes",
     "DECK.minutes = 999;"),
    ("offline", "a font loaded from a font service",
     "DECK.slides[0].css = (DECK.slides[0].css || '') + \" @import url('https://fonts.example.invalid/css2?family=Inter');\";"),
    ("offline", "an image loaded from another site",
     "DECK.slides[0].html += '<img alt=\"\" src=\"https://pictures.example.invalid/a.png\">';"),
    ("offline", "a live piece that loads a script from a CDN",
     PIECE + "planted(QUIET); DECK.slides[0].piece.src += encodeURIComponent('<script src=\"https://cdn.example.invalid/chart.js\"><\\/script>');"),
    # no address in the file to read: only the browser's record of the live piece's own request shows it
    ("offline", "a live piece that fetches data from an address it builds",
     PIECE + "planted(QUIET); DECK.slides[0].piece.src += encodeURIComponent("
     "'<script>fetch([\"https:\", \"\", \"data.example.invalid\", \"q\"].join(\"/\"))<\\/script>');"),
    ("print", "a hidden notice fixed to the window, left in print, adding a page",
     "DECK.slides[0].css = (DECK.slides[0].css || '') + ' @media print { .toast { display: block !important; } }';"),
    # the craft warnings (craft.js): caught means a WARN line for that warning
    ("loops", "something that never stops moving",
     "DECK.slides[0].html += '<i class=\"planted-loop\"></i>';"
     " DECK.slides[0].css = (DECK.slides[0].css || '') + ' @keyframes planted-spin { to { rotate: 1turn; } } .planted-loop { display: block; width: 4px; height: 4px; animation: planted-spin 1s linear infinite; }';"),
    ("captions", "a sentence arriving after a mark, saying what it did",
     "DECK.slides[0].html += '<div data-stagger data-in=\"fade\"><i style=\"display:block;width:8px;height:8px\"></i>"
     "<p>The mark has just arrived, and this line says so.</p></div>';"),
    # a live piece reports what the deck can't see inside it (README, "A live piece"); its own report
    # counts with the slide's, and a piece that reports nothing leaves its slide not measured
    ("loops", "a live piece that reports something never stops",
     PIECE + "planted({ type: 'piece:ready', steps: 1, motion: [1200], loops: true, words: [] });"),
    ("captions", "a live piece whose sentence arrives after its marks move",
     PIECE + "planted({ type: 'piece:ready', steps: 1, motion: [1200], words: [{ step: 1, at: 900, "
     "text: 'The light stops at the break.' }] });"),
    ("not measured", "a live piece that reports neither its motion nor its words",
     PIECE + "planted({ type: 'piece:ready', steps: 1 });"),
    # drawn to scale (craft.js): a FAIL, since a mark that contradicts its number misleads
    ("scale", "a bar drawn shorter than the smaller number beside it",
     "DECK.slides[0].html += '<div data-scale aria-label=\"planted\" style=\"width:400px\">"
     "<i data-value=\"17\" style=\"display:block;height:8px;width:170px\"></i>"
     "<i data-value=\"22\" style=\"display:block;height:8px;width:150px\"></i></div>';"),
    ("scale", "a bar squeezed by a long label in its row",
     "DECK.slides[0].html += '<div data-scale style=\"width:300px\">"
     "<span style=\"display:flex;width:300px\"><i data-value=\"20\" style=\"display:block;height:8px;width:200px;flex-shrink:1 !important\"></i>"
     "<b style=\"white-space:nowrap\">a label long enough to squeeze the bar</b></span>"
     "<span style=\"display:flex;width:300px\"><i data-value=\"10\" style=\"display:block;height:8px;width:100px\"></i></span></div>';"),
    ("scale", "a mark with data-value outside any data-scale",
     "DECK.slides[0].html += '<i data-value=\"5\" style=\"display:block;height:8px;width:50px\"></i>';"),
    # words past the slide's edge (craft.js): a FAIL, since the slide cuts them off and nothing else says so
    ("overflow", "a list whose last line runs off the foot of the slide",
     "DECK.slides[0].html += '<ul>' + '<li style=\"font-size:40px\">One more line</li>'.repeat(30) + '</ul>';"),
    ("overflow", "a long line that runs off the side of the slide",
     "DECK.slides[0].html += '<p style=\"font-size:60px;white-space:nowrap\">' + 'a line that never wraps '.repeat(8) + '</p>';"),
    ("overflow", "words cut off on the first beat only, and gone by the last",
     "DECK.slides[0].beats.push({ note: 'x' }); DECK.slides[0].html += '<p class=\"planted-early\" style=\"position:absolute;bottom:-30px\">Cut off early</p>';"
     " DECK.slides[0].css = (DECK.slides[0].css || '') + ' .at-2 .planted-early { visibility: hidden; }';"),
    ("overflow", "words cut at the slide's edge by a full-slide wrapper that clips",
     "DECK.slides[0].html += '<div style=\"position:absolute;inset:0;overflow:hidden\"><p style=\"position:absolute;bottom:-30px\">Cut by the edge</p></div>';"),
    ("overflow", "a panel that slides in but stops with its words half off the slide",
     "DECK.slides[0].html += '<p class=\"planted-panel\">A panel that stops short of the slide</p>'; if (DECK.slides[0].beats.length < 2) DECK.slides[0].beats.push({ note: 'x' });"
     " DECK.slides[0].css = (DECK.slides[0].css || '') + ' .planted-panel { position: absolute; top: 0; right: 0; margin: 0; width: 300px; transform: translateX(400px); }"
     " .at-2 .planted-panel { transform: translateX(150px); }';"),
    ("overflow", "a panel parked off the slide that never comes on",
     "DECK.slides[0].html += '<p style=\"position:absolute;top:0;right:-400px;width:300px\">Never seen</p>';"),
    ("craft", "a measuring page with no deck to measure",
     "window.DECK = { title: 'x', slides: [] };"),
]
WARNINGS = {"loops", "captions"}

# Good decks that look a little like a fault: (the check that must not fail, what it is, the JavaScript
# appended to a copy of slides.js, files added to the copy). A check that fails one of these cries wolf.
GOOD = [
    ("beats", "counts beside units with raised and lowered digits",
     "DECK.slides[0].html += '<b data-count>1,200 m²</b><b data-count>40% less CO₂</b><b data-count>1,200 tCO₂e</b>';", {}),
    ("offline", "a saved page beside the deck that no slide opens",
     "", {"references/saved.html": '<!doctype html><script src="https://cdn.example.invalid/a.js"></script>',
          "references/index.html": '<!doctype html><img src="https://cdn.example.invalid/a.png">'}),
    ("offline", "code shown as words on a slide",
     "DECK.slides[0].html += '<p style=\"position:absolute;top:0;font-size:9px\">&lt;script src=\"https://cdn.example.invalid/a.js\"&gt;</p>"
     "<pre style=\"position:absolute;top:20px;font-size:9px\"><code>&lt;script&gt;fetch(\"https://api.example.invalid/x\")&lt;/script&gt;</code></pre>';", {}),
    ("overflow", "a panel parked off the slide that slides in at beat 2",
     "DECK.slides[0].html += '<p class=\"planted-panel\">A panel that slides in</p>'; if (DECK.slides[0].beats.length < 2) DECK.slides[0].beats.push({ note: 'x' });"
     " DECK.slides[0].css = (DECK.slides[0].css || '') + ' .planted-panel { position: absolute; top: 0; right: 0; margin: 0; width: 300px; transform: translateX(400px); }"
     " .at-2 .planted-panel { transform: none; }';", {}),
    ("overflow", "a one-line label cut short with an ellipsis in a box of its own",
     "DECK.slides[0].html += '<p style=\"position:absolute;top:0;right:20px;width:200px;margin:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis\">'"
     " + 'a label far longer than its box '.repeat(9) + '</p>';", {}),
    ("overflow", "a long list in a frame of its own that clips it",
     "DECK.slides[0].html += '<div style=\"position:absolute;top:20px;right:20px;width:200px;height:200px;overflow:hidden\"><ul>' + '<li>One more line</li>'.repeat(60) + '</ul></div>';", {}),
]

# An outside address (another site's; this machine's own is not the network), and the places in a file
# that fetch one: a tag that loads (never an ordinary link, nor a <link> that only names a page), a url()
# or @import, and a script's import, fetch and the like, a src it sets, or a piece's src. An address in
# words, a note, a comment or a namespace is not fetched. What code builds as it runs can't be read here:
# the browser's record of what the deck asked for has that (asked_for).
LOCAL_HOST = r"(?:localhost|127\.\d+\.\d+\.\d+|\[::1\])(?![\w.-])"
OUTSIDE = r"(?:(?:https?|wss?):)?//(?!" + LOCAL_HOST + r")[\w\[][^\s'\"`)<>\\]*"
QUOTE = r"\\?['\"`]"
FETCHES = [re.compile(p, re.I) for p in (
    r"<(?!a\b|area\b)[a-z][\w:-]*\s(?:[^<>]*?\s)?(?:src|poster|data|(?:xlink:)?href)\s*=\s*(?:" + QUOTE + r")?\s*(" + OUTSIDE + ")",
    r"\ssrcset\s*=\s*" + QUOTE + r"[^'\"`<>]*?(?<![\w:/.])(" + OUTSIDE + ")",
    r"(?:\burl\(|\bimage-set\(|@import)\s*(?:" + QUOTE + r")?\s*(" + OUTSIDE + ")",
    r"(?:\bimport|\bfrom)\s*\(?\s*" + QUOTE + "(" + OUTSIDE + ")",
    r"\b(?:fetch|importScripts|sendBeacon|WebSocket|EventSource|Worker|SharedWorker|Audio|Request|loadScript|getScript|getJSON|json|csv|tsv)\(\s*" + QUOTE + "(" + OUTSIDE + ")",
    r"\.open\(\s*" + QUOTE + r"[A-Z]+" + QUOTE + r"\s*,\s*" + QUOTE + "(" + OUTSIDE + ")",
    r"\b(?:src|srcset|poster)" + QUOTE + r"?\s*[=:,]\s*" + QUOTE + "(" + OUTSIDE + ")",
)]
NAMES_ONLY = re.compile(r"\brel\s*=\s*\\?['\"]?(?:canonical|alternate|author|license|me|help)\b", re.I)
COMMENTS = re.compile(r"<!--.*?-->|^[ \t]*/\*.*?\*/|^[ \t]*//[^\n]*", re.S | re.M)   # a comment that starts its own line
SHOWN_TAG = re.compile(r"&(?:lt|#60|#x3c);/?[a-z!][^<>]*?&(?:gt|#62|#x3e);", re.I)      # a tag written out as words: &lt;script ...&gt;
SHOWN_CODE = re.compile(r"<(pre|code|samp|kbd)\b[^<>]*>.*?</\1>", re.I | re.S)          # code set as words on a slide
LOADED = (".css", ".html", ".htm", ".js", ".mjs", ".svg")   # the files that can fetch something themselves
MENTION = re.compile(r"[^\s'\"`()<>=,;]+\.(?:html?|css|m?js|svg)\b|(?<=['\"`(])[^'\"`()<>\n]+\.(?:html?|css|m?js|svg)\b", re.I)


def as_run(path):
    """A file's text without what the browser never runs: comments, and markup or code shown as words. A real
    tag inside a <pre> or <code> stays."""
    text = COMMENTS.sub(" ", path.read_text("utf-8", "replace"))
    text = SHOWN_CODE.sub(lambda m: re.sub(r">[^<>]*", "> ", m.group(0)), text)
    return SHOWN_TAG.sub(" ", text)


def deck_files(deck_dir):
    """(the files the deck reaches, the rest), as paths. Reached: index.html, and every page, style, script and
    drawing named in a file already reached, from that file's folder or the deck's. A name with a part filled in
    as it runs (pieces/${id}.html) reaches every file it could be."""
    root = Path(deck_dir).resolve()
    every = {p.resolve(): p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in LOADED
             and p.relative_to(root).parts[0] not in ("checks", "exports")}
    reached, todo = [], [p for p in every if p == root / "index.html"]
    while todo:
        p = todo.pop()
        reached.append(p)
        for name in {unquote(m) for m in MENTION.findall(as_run(p).replace("\\", ""))}:
            for base in (p.parent, root):
                if "${" in name:
                    parts = [re.escape(x) for x in re.split(r"\$\{[^}]*\}", name.lstrip("./"))]
                    like = re.compile(".*".join(parts))
                    found = [f for f in every if f.is_relative_to(base) and like.fullmatch(f.relative_to(base).as_posix())]
                else:
                    try:
                        found = [f for f in [(base / name).resolve()] if f in every]
                    except (OSError, ValueError):
                        found = []
                todo += [f for f in found if f not in reached and f not in todo]
    if not reached:                        # no index.html to start from: leave nothing out
        reached = list(every)
    return sorted(reached), sorted(f for f in every if f not in reached)


def written_fetches(deck_dir, files):
    """[(file, address)] for every outside address these files of the deck fetch, as written in them."""
    root = Path(deck_dir).resolve()
    hits = []
    for p in files:
        rel = p.relative_to(root).as_posix()
        text = as_run(p)
        for pattern in FETCHES:
            for m in pattern.finditer(text):
                tag = text[m.start():(text.find(">", m.end()) + 1 or len(text))] if m.group(0).lower().startswith("<link") else ""
                if not NAMES_ONLY.search(tag) and (rel, m.group(1)) not in hits:
                    hits.append((rel, m.group(1)))
    return hits


CANARY = "http://deck-offline-check.invalid/"   # what craft.html?record asks for, to prove the record works


def asked_for(log):
    """The outside addresses the deck and its live pieces asked for while craft.html played them, from the
    browser's own record (its net log), or None when that record can't be read. The browser's own background
    requests are in there too; they come from no page, so they are left out."""
    try:
        data = json.loads(Path(log).read_text("utf-8", "replace"))
        start = data["constants"]["logEventTypes"]["URL_REQUEST_START_JOB"]
        asked = [e["params"] for e in data["events"] if e.get("type") == start and "url" in e.get("params", {})]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    urls = [str(p["url"]) for p in asked if p.get("initiator") and not re.match(r"not an origin|chrome", str(p["initiator"]))]
    if CANARY not in urls:
        return None
    return [u for u in dict.fromkeys(urls) if u != CANARY and re.match(OUTSIDE, u, re.I)]


def offline(deck_dir, asked):
    """The offline lines: the verdict, then a NOTE naming files that fetch from outside but that nothing the
    check can follow opens. asked: what asked_for returned, None when the browser's record could not be read."""
    reached, rest = deck_files(deck_dir)
    spare = sorted({rel for rel, _ in written_fetches(deck_dir, rest)})
    note = [f"NOTE offline: {', '.join(spare[:3])}{f' (and {len(spare) - 3} more)' if len(spare) > 3 else ''} would fetch from outside "
            f"the deck's folder, but no slide, piece or style names {'them' if len(spare) > 1 else 'it'}, so the deck was not failed for "
            f"{'them' if len(spare) > 1 else 'it'}. If a script opens {'one' if len(spare) > 1 else 'it'} by a name it builds, fix it too"] if spare else []
    return [offline_verdict(written_fetches(deck_dir, reached), asked)] + note


def offline_verdict(written, asked):
    hits = [f"{address[:70]} ({rel})" for rel, address in written]
    hits += [f"{u[:70]} (asked for while the deck played)" for u in asked or [] if not any(u[:70].rstrip("/") in h for h in hits)]
    if hits:
        more = f" (and {len(hits) - 3} more)" if len(hits) > 3 else ""
        return (f"FAIL offline: the deck fetches from outside its folder, so it needs a network: {'; '.join(hits[:3])}{more}. "
                f"Copy each one into the deck's folder (README, Fonts and images)")
    if asked is None:
        return ("FAIL offline: no outside address is written in the deck's files, but the browser's record of what the deck "
                "asked for while it played could not be read, so an address built by a script would not be seen")
    return "PASS offline: nothing is fetched from outside the deck's folder, in its files or while every beat played"


PAGE = re.compile(rb"/Type\s*/Page(?![A-Za-z])")
COUNT = re.compile(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)|/Count\s+(\d+)[^>]*?/Type\s*/Pages\b", re.S)


def print_pages(deck_dir, slides):
    """Print the deck's print view to a PDF, headless, and compare its pages with the slides."""
    if slides is None:
        return "FAIL print: the slides could not be counted (slides.js did not load), so the PDF was not checked"
    page = (Path(deck_dir) / "index.html").resolve().as_uri() + "#print"
    out = Path(tempfile.mkdtemp(prefix="deck-print-"))
    pdf = out / "deck.pdf"
    ok, _ = headless(["--no-pdf-header-footer", "--virtual-time-budget=10000", "--print-to-pdf=" + str(pdf), page])
    try:
        data = pdf.read_bytes() if pdf.exists() else b""
    finally:
        shutil.rmtree(out, ignore_errors=True)
    if not ok:
        return "FAIL print: the browser did not finish printing within 90 s"
    if not data.startswith(b"%PDF"):
        return "FAIL print: the browser wrote no PDF (print the deck by hand: README, Export a PDF)"
    n = len(PAGE.findall(data))
    if not n:                      # page objects packed into object streams: read the page tree's count
        m = COUNT.search(data)
        n = int(m.group(1) or m.group(2)) if m else 0
    if not n:
        return "FAIL print: the PDF's pages could not be counted (open it and count them by hand)"
    if n != slides:
        return (f"FAIL print: the PDF has {n} page{'s' if n != 1 else ''} for {slides} slide{'s' if slides != 1 else ''}; "
                f"each slide must print on exactly one page (look for an element outside the slides that prints)")
    return f"PASS print: the PDF has one page per slide ({n})"



def headless_shell():
    """Playwright's headless shell, when it's installed: unlike the installed Chrome, it never shows in the Dock.
    The newest whole build by its number (chromium_headless_shell-1000 before -999; Playwright writes
    INSTALLATION_COMPLETE into a build's folder once its download finishes, so a cut-short one is skipped),
    from PLAYWRIGHT_BROWSERS_PATH when that is set and holds one, otherwise from all of Playwright's usual folders."""
    def newest(roots):
        builds = [(int(m.group(1)), b) for root in roots for b in Path(root).glob("chromium_headless_shell-*")
                  for m in [re.fullmatch(r"chromium_headless_shell-(\d+)", b.name)]
                  if m and (b / "INSTALLATION_COMPLETE").is_file()]
        for _, build in sorted(builds, reverse=True):
            found = sorted(p for p in build.glob("*/chrome-headless-shell*")
                           if p.name in ("chrome-headless-shell", "chrome-headless-shell.exe") and p.is_file())
            if found:
                return str(found[0])
        return None
    usual = [os.path.expanduser("~/Library/Caches/ms-playwright"), os.path.expanduser("~/.cache/ms-playwright")]
    if os.environ.get("LOCALAPPDATA"):
        usual.append(os.path.join(os.environ["LOCALAPPDATA"], "ms-playwright"))
    chosen = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    return (newest([chosen]) if chosen else None) or newest(usual)


def browser():
    env = os.environ.get("CHROME")
    if env and Path(env).exists():
        return env
    shell = headless_shell()
    if shell:
        return shell
    for p in BROWSERS:
        if Path(p).exists():
            return p
    for name in ("google-chrome", "chromium", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    sys.exit("No Chrome, Edge or Chromium found. Set CHROME=/path/to/browser and run again.")


def stop_group(proc):
    """Stop the browser and the helpers it started, and nothing else."""
    if hasattr(os, "killpg"):     # macOS and Linux: the browser's own process group
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError, OSError):
            pass
    else:                         # Windows has no process groups to signal: stop the tree under the browser
        try:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=30)
        except (OSError, subprocess.SubprocessError):
            pass
    if proc.poll() is None:       # the browser itself, whatever the above could reach
        try:
            proc.kill()
        except OSError:
            pass


def headless(args, timeout=90, cmd=None):
    """Run headless Chrome with args on a fresh profile; return (finished, stdout). A page dump that
    comes back empty (Chrome now and then exits with no output, about one run in a hundred under load)
    is run once more."""
    finished, out = headless_once(args, timeout, cmd)
    if finished and not out and "--dump-dom" in args:
        finished, out = headless_once(args, timeout, cmd)
    return finished, out


def headless_once(args, timeout=90, cmd=None):
    profile = tempfile.mkdtemp(prefix="deck-check-")
    if cmd is None:
        cmd = [browser(), "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               "--user-data-dir=" + profile] + args
    kwargs = {"start_new_session": True} if os.name == "posix" else {}
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **kwargs)
    out = None
    try:
        out, _ = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        pass
    finally:                      # also on Ctrl-C: nothing left running, no profile left behind
        stop_group(proc)          # helpers of this browser only, never another browser
        try:
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            pass
        shutil.rmtree(profile, ignore_errors=True)
    return out is not None, out


def prove_stop():
    """A browser that never finishes is stopped at the time limit, even where os.killpg doesn't exist
    (Windows): a stand-in browser that hangs, run with killpg hidden. True when it was stopped."""
    import threading
    hang = [sys.executable, "-c", "import time; time.sleep(60)"]   # past the 40 s wait, and gone soon after a miss
    saved = getattr(os, "killpg", None)
    result = []
    try:
        if saved:
            del os.killpg
        t = threading.Thread(target=lambda: result.append(headless([], timeout=2, cmd=hang)), daemon=True)
        t.start()
        t.join(40)
    finally:
        if saved:
            os.killpg = saved
    return bool(result) and result[0][0] is False


def run(deck_dir):
    """Return (passed, lines) for the deck in deck_dir."""
    page = (Path(deck_dir) / "checks" / "check.html").resolve().as_uri()
    finished, out = headless(["--virtual-time-budget=10000", "--dump-dom", page])
    if not finished:
        return False, ["FAIL run: the browser did not finish within 90 s"]
    text = out.decode("utf-8", "replace")
    m = re.search(r"==CHECKS==(.*?)==END==", text, re.S)
    if not m:
        return False, ["FAIL run: the check page produced no result (open checks/check.html in a browser to see why)"]
    lines = [re.sub(r"<[^>]+>", "", l).strip() for l in re.split(r"</div>|\n", m.group(1))]
    lines = [l.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&").replace("&quot;", '"')
             for l in lines if l]
    counted = [l for l in lines if l.startswith("SLIDES: ")]
    slides = int(counted[0].split()[1]) if counted and counted[0].split()[1].isdigit() else None
    lines = [l for l in lines if not l.startswith(("RESULT:", "SLIDES: "))]
    asked, measured = craft_record(deck_dir)
    lines += offline(deck_dir, asked) + [print_pages(deck_dir, slides)] + measured
    failed = sorted({l.split(":")[0][5:] for l in lines if l.startswith("FAIL ")})
    warned = sorted({l.split(":")[0][5:] for l in lines if l.startswith("WARN ")})
    note = f" with warnings ({', '.join(warned)})" if warned else ""
    lines.append("RESULT: FAIL (" + ", ".join(failed) + ")" if failed else "RESULT: PASS" + note)
    return not failed, lines


def craft(deck_dir):
    """The craft lines alone."""
    return craft_record(deck_dir)[1]


def craft_record(deck_dir):
    """craft.html plays the deck and measures each slide (craft.js), with every outside address refused before
    it leaves the machine. Returns (what the deck asked the network for, or None; the craft lines)."""
    page = (Path(deck_dir) / "checks" / "craft.html").resolve().as_uri() + "?record"
    folder = tempfile.mkdtemp(prefix="deck-net-")
    log = Path(folder) / "net.json"
    try:
        finished, out = headless(["--window-size=1600,900", "--virtual-time-budget=10000",
                                  "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1, EXCLUDE [::1]",
                                  "--log-net-log=" + str(log), "--dump-dom", page])
        return (asked_for(log) if finished else None), craft_lines(finished, out)
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def craft_lines(finished, out):
    if not finished:
        return ["FAIL craft: the browser did not finish measuring within 90 s"]
    m = re.search(r"==CRAFT==(.*?)==END==", out.decode("utf-8", "replace"), re.S)
    if not m:
        return ["FAIL craft: the measuring page produced no result (open checks/craft.html in a browser to see why)"]
    lines = [html.unescape(re.sub(r"<[^>]+>", "", l)).strip() for l in re.split(r"</div>|\n", m.group(1))]
    return [l for l in lines if l and not l.startswith("MEASURED: ")]


def film(deck_dir, place, out_dir):
    """Film one beat as a strip of frames: the deck plays it at load (craft.html?film=i.b), and the
    browser's virtual time stops at each moment. Times are about right, not exact."""
    m = re.fullmatch(r"(\d+)(?:\.(\d+))?", place or "")
    if not m:
        sys.exit("--film needs a place, such as 3.2 (slide 3, beat 2)")
    out_dir.mkdir(parents=True, exist_ok=True)
    page = (Path(deck_dir) / "checks" / "craft.html").resolve().as_uri() + f"?film={m.group(1)}.{m.group(2) or 1}"
    finished, dom = headless(["--virtual-time-budget=2000", "--dump-dom", page])
    found = re.search(r"No slide \d+ beat \d+ in this deck[^<]*", (dom or b"").decode("utf-8", "replace"))
    if not finished or found:
        print("FAIL film: " + (found.group(0) if found else "the deck did not load within 90 s"))
        return 1
    prev, shots, moved = None, [], False
    for k in range(0, 21):
        t = k * 500
        shot = out_dir / f"slide{m.group(1)}-beat{m.group(2) or 1}-{t:05d}ms.png"
        headless(["--window-size=1600,900", "--hide-scrollbars", f"--virtual-time-budget={max(t, 1)}", "--screenshot=" + str(shot), page])
        data = shot.read_bytes() if shot.exists() else None
        if data is None:
            print(f"FAIL film: no frame came back at {t} ms")
            return 1
        shots.append(shot)
        if data == prev and (moved or t >= 2000):   # rested: nothing changed since the last frame
            shot.unlink()
            shots.pop()
            break
        moved = moved or (prev is not None and data != prev)
        prev = data
    print(f"{len(shots)} frames in {out_dir}, about 0.5 s apart from the press; the last is the rest frame"
          + ("" if len(shots) < 21 else " (still moving at 10 s)"))
    return 0


def prove():
    stopped = prove_stop()
    print(("caught " if stopped else "MISSED ") + "time limit: a browser that hangs, with no process groups (as on Windows)")
    unread = offline_verdict([], asked_for(Path(tempfile.gettempdir()) / "deck-no-such-record.json")).startswith("FAIL offline: no outside")
    print(("caught " if unread else "MISSED ") + "offline: a browser that kept no record of what the deck asked for")
    if not unread:
        return 1
    if not stopped:
        print("  the hung browser was not stopped within 40 s")
        return 1
    ok, lines = run(DECK)
    # the starter draws no number by length, so its scale check has nothing to hold: that NOTE is expected,
    # and so is overflow's on a deck whose every slide is one live piece, with no words of its own, and offline's
    # on a file kept beside the deck
    if not ok or any(l.startswith(("WARN ", "NOTE ")) and not l.startswith(("NOTE scale:", "NOTE overflow:", "NOTE offline:")) for l in lines):
        print("The deck must pass its checks, with no warnings and every slide measured, before the checks can be proven:")
        print("\n".join("  " + l for l in lines))
        return 1
    missed = 0
    for check, what, js, files in [(*f, {}) for f in FAULTS] + GOOD:
        good = (check, what, js, files) in GOOD
        tmp = Path(tempfile.mkdtemp(prefix="deck-prove-"))
        try:
            copy = tmp / "deck"
            shutil.copytree(DECK, copy, ignore=shutil.ignore_patterns(".git", "exports", "*.pdf"))
            with open(copy / "slides.js", "a", encoding="utf-8") as fh:
                fh.write("\n/* planted */\n" + js + "\n")
            for rel, text in files.items():
                (copy / rel).parent.mkdir(parents=True, exist_ok=True)
                (copy / rel).write_text(text, "utf-8")
            ok, lines = run(copy)
            if good:                      # judged, and passed: the check ran, and has no FAIL to its name
                caught = (any(l.startswith("PASS " + check + ":") for l in lines)
                          and not any(l.startswith("FAIL " + check + ":") for l in lines))
            elif check == "not measured":   # a NOTE line for each warning, and no PASS that covers the slide
                caught = (all(any(l.startswith(f"NOTE {w}: slide 1 ") for l in lines) for w in WARNINGS)
                          and not any(l.startswith(tuple(f"PASS {w}:" for w in WARNINGS)) and "measured" not in l
                                      for l in lines))
            else:
                kind = "WARN " if check in WARNINGS else "FAIL "
                caught = any(l.startswith(kind + check + ":") for l in lines)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print((("passed " if caught else "WRONGLY FAILED ") if good else ("caught " if caught else "MISSED ")) + check + ": " + what)
        if not caught:
            missed += 1
            print("\n".join("  " + l for l in lines))
    print("every check caught its planted fault, and passed every good deck" if not missed
          else str(missed) + " check(s) missed a planted fault or failed a good deck")
    return 1 if missed else 0


def main():
    if "--prove" in sys.argv[1:]:
        return prove()
    if "--film" in sys.argv[1:]:
        args = sys.argv[1:]
        place = args[args.index("--film") + 1] if args.index("--film") + 1 < len(args) else ""
        return film(DECK, place, HERE / "film")
    ok, lines = run(DECK)
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
