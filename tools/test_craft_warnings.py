#!/usr/bin/env python3
"""Calibrates the deck starter's craft warnings against the two studies they were set from.

    python3 tools/test_craft_warnings.py

The warnings (plugin/skills/guide/templates/interactive-deck/checks/craft.js) must stay quiet on study 4,
the decisions slide the plugin's owner approved, and warn on study 1v3, a rejected round of the same
slide. Each study is ported into the starter as a fixture in tools/craft_fixtures/ (words and timings
only; see each file's header). A copy of the starter gets the fixture as its slides.js and runs the
starter's own run.py; the starter itself is never changed.

It also checks the counts the fixtures were ported from (124 and 134 words: what each study renders) and
a few cases the warnings must not mistake: a short label arriving with its mark, and a source line
arriving last, are not captions. A panel's line on screen before its picture arrives must warn (order);
the same line arriving with its picture must not.

Then decks the slide around them can't see into, as a board pack built from full-bleed pieces is: a
slide that is one live piece drawing itself on a script timeline (no CSS animation for the deck to
read), and a slide that is one video. What each reports about itself counts (its motion, the lines
arriving after its marks move, and its words at the print step); a piece that reports nothing, or a
video with no data-words or data-print-words, is not measured (a NOTE line, never a PASS).

Last, the scale check on the re-run's own panel A (tools/craft_fixtures/rerun-panel-a.js): every bar
carrying its number passes, and one bar sized by hand fails. Needs Chrome, Edge
or Chromium, like run.py. Exits 1 on any miss.
"""
import importlib.util
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECK = ROOT / "plugin" / "skills" / "guide" / "templates" / "interactive-deck"
FIX = Path(__file__).resolve().parent / "craft_fixtures"

spec = importlib.util.spec_from_file_location("deck_run", DECK / "checks" / "run.py")
deck_run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deck_run)

# A slide with one mark, then a short label and a source sentence after it: neither is a caption.
LABELS = """window.DECK = { title: 'labels', minutes: 1, notes: 'slide', slides: [{ id: 'l', note: 'x',
  html: `<h1 class="title" data-in="rise">Week 6 was the busiest</h1>
    <div data-stagger data-in="fade"><i style="display:block;width:8px;height:8px"></i><p>18 people at week 6</p>
    <p class="source">Sample figures, one dot per person. Replace them with the deck's own.</p></div>` }] };"""


# A panel whose picture arrives at beat 2 under a line already on screen: words ahead of their evidence.
# The same panel with the line arriving with its picture is evidence first.
AHEAD = """window.DECK = { title: 'ahead', minutes: 1, notes: 'slide', slides: [{ id: 'a', note: 'x',
  html: `<h1 class="title" data-in="rise">Four decisions, and what we propose</h1>
    <section class="panel"><h2>a · Saturday hours</h2>
      <div class="chart" data-beat="2" data-in="reveal"><i style="display:block;width:96px;height:13px"></i></div>
      <p class="proposal" LINE>Saturday afternoons back, for one quiet weekday afternoon</p></section>`,
  beats: [{}, {}] }] };"""


# Two pictures in one panel, the second arriving later: the first chart's labels are not a line ahead of it.
TWO_CHARTS = """window.DECK = { title: 'two charts', minutes: 1, notes: 'slide', slides: [{ id: 't', note: 'x',
  html: `<h1 class="title">Two charts</h1><section class="panel">
      <div class="chart" data-beat="2"><i style="display:block;width:96px;height:13px"></i><b>Northgate Eastfield Southmoor Westbury Ashby</b></div>
      <div class="chart" data-beat="3"><i style="display:block;width:60px;height:13px"></i></div></section>`,
  beats: [{}, {}, {}] }] };"""


# One slide that is one full-bleed live piece. The piece draws itself from a script clock, as the
# board pack's pieces do, so only its own report tells the deck how long it moves and what it says.
FULL_BLEED = """window.DECK = { title: 'full bleed', minutes: 1, notes: 'slide', slides: [{ id: 'board', note: 'x',
  css: `[data-slide="board"] [data-piece] { position: absolute; inset: 0; }`,
  html: `<div data-piece></div>`,
  piece: { src: 'pieces/board.html', frame: 'window', steps: 3 },
  beats: [{}, {}, {}] }] };"""


def board_piece(report):
    """A piece that moves on its own clock; report is the JavaScript for its piece:ready extras."""
    return """<!doctype html><meta charset="utf-8"><title>Board</title>
<style>html,body{margin:0;height:100%;background:#123} i{position:absolute;left:10%;top:40%;width:20px;height:20px;background:#fc3}
p{position:absolute;left:10%;top:60%;color:#fff;font:32px system-ui}</style>
<i></i><p></p>
<script>
  const dot = document.querySelector('i'), line = document.querySelector('p');
  const LINES = ['The light stops at the break.', 'The largest falls short of the gap.', 'Saturdays carry the rest of the year.'];
  let raf = 0;
  function play(step, rest) {
    cancelAnimationFrame(raf);
    const t0 = performance.now(), END = 2500;
    (function frame(now) {
      const t = rest ? END : Math.min(END, now - t0);
      dot.style.left = (10 + 70 * t / END) + '%';
      line.textContent = t > 900 ? LINES[step - 1] || '' : '';
      if (t < END) raf = requestAnimationFrame(frame);
    })(t0);
  }
  addEventListener('message', (e) => { const d = e.data || {}; if (d.type === 'deck:step') play(d.step, d.mode !== 'play'); });
  parent.postMessage(Object.assign({ type: 'piece:ready', steps: 3 }, REPORT), '*');
</script>""".replace("REPORT", report)


# The same piece's honest report: each step moves for 2.5 s, its line arrives 0.9 s in, and at its print
# step (the last) it shows that step's line, 7 words.
HONEST = ("{ motion: [2500, 2500, 2500], words: LINES.map((text, k) => ({ step: k + 1, at: 900, text })), printWords: 7 }")

# One slide that is one 7-second video, played at beat 1.
VIDEO = """window.DECK = { title: 'video', minutes: 1, notes: 'slide', slides: [{ id: 'film', note: 'x',
  html: `<video src="media/seven-seconds.webm" muted playsinline data-play-at="1" WORDS PRINT></video>`,
  beats: [{}] }] };"""


def craft_lines(slides_js, files=None):
    tmp = Path(tempfile.mkdtemp(prefix="craft-cal-"))
    try:
        copy = tmp / "deck"
        shutil.copytree(DECK, copy, ignore=shutil.ignore_patterns("film", "exports", "*.pdf"))
        (copy / "slides.js").write_text(slides_js, encoding="utf-8")
        for rel, data in (files or {}).items():
            (copy / rel).parent.mkdir(parents=True, exist_ok=True)
            (copy / rel).write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
        return deck_run.craft(copy)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def measured(lines):
    return [l for l in lines if l.startswith(("PASS ", "WARN ", "FAIL ", "NOTE "))]


def words_on(lines):
    text = " ".join(lines)
    m = re.search(r"most: (\d+)", text) or re.search(r"carries (\d+) words at", text)
    return int(m.group(1)) if m else None


def main():
    misses = []
    clip = (FIX / "seven-seconds.webm").read_bytes()
    # (label, slides.js, files, warnings wanted, words wanted, what must be not measured)
    cases = [
        ("study 4 (approved)", (FIX / "study-4-quiet-summary.js").read_text("utf-8"), {}, set(), 124, set()),
        ("study 1v3 (rejected)", (FIX / "study-1v3-tonights-line.js").read_text("utf-8"), {}, {"motion", "captions", "words"}, 134, set()),
        ("a label and a source line after a mark", LABELS, {}, set(), None, set()),
        ("a panel's line on screen before its picture arrives", AHEAD.replace("LINE", ""), {}, {"order"}, None, set()),
        ("two charts in one panel, the second arriving later", TWO_CHARTS, {}, set(), None, set()),
        ("the same line arriving with its picture", AHEAD.replace("LINE", 'data-beat="2" data-in="fade"'), {}, set(), None, set()),
        ("a full-bleed piece reporting 7.5 s and a sentence each beat", FULL_BLEED,
         {"pieces/board.html": board_piece(HONEST)}, {"motion", "captions"}, 7, set()),
        ("the same piece, its lines reported as short labels", FULL_BLEED,
         {"pieces/board.html": board_piece("{ motion: [1000, 1000, 1000], words: [{ step: 1, at: 900, text: 'Week 6' }], printWords: 2 }")},
         set(), 2, set()),
        ("the same piece, showing 200 words at its print step", FULL_BLEED,
         {"pieces/board.html": board_piece("{ motion: [1000, 1000, 1000], words: [], printWords: 200 }")}, {"words"}, 200, set()),
        ("the same piece, reporting nothing", FULL_BLEED, {"pieces/board.html": board_piece("{}")},
         set(), None, {"motion", "captions", "words"}),
        ("the same slide, its piece missing", FULL_BLEED, {}, set(), None, {"motion", "captions", "words"}),
        ("the same piece, its report unreadable", FULL_BLEED,
         {"pieces/board.html": board_piece("{ motion: 'long', words: 'some', printWords: 'many' }")}, set(), None,
         {"motion", "captions", "words"}),
        ("a 7 s video with a sentence in its data-words", VIDEO.replace("PRINT", 'data-print-words="0"').replace("WORDS", "data-words='[{\"at\": 2000, \"text\": \"The light stops at the break.\"}]'"),
         {"media/seven-seconds.webm": clip}, {"motion", "captions"}, None, set()),
        ("the same video with no data-words", VIDEO.replace("PRINT", 'data-print-words="0"').replace("WORDS", ""),
         {"media/seven-seconds.webm": clip}, {"motion"}, None, {"captions"}),
        ("a video whose file is missing", VIDEO.replace("PRINT", 'data-print-words="0"').replace("WORDS", "data-words='[]'"), {}, set(), None, {"motion"}),
        ("the same video with no data-print-words", VIDEO.replace("PRINT", "").replace("WORDS", "data-words='[]'"),
         {"media/seven-seconds.webm": clip}, {"motion"}, None, {"words"}),
        ("a video played by hand, from its controls", VIDEO.replace("PRINT", 'data-print-words="0"').replace('data-play-at="1" WORDS', "controls data-words='[]'"),
         {"media/seven-seconds.webm": clip}, set(), None, {"motion"}),
        ("a video whose <source> is missing", VIDEO.replace('src="media/seven-seconds.webm" muted playsinline data-play-at="1" WORDS PRINT',
         "muted playsinline data-play-at=\"1\" data-words='[]' data-print-words=\"0\"><source src=\"media/gone.webm\""), {}, set(), None, {"motion"}),
    ]
    for label, js, files, want, words, unmeasured in cases:
        lines = craft_lines(js, files)
        shown = measured(lines)
        print(label + ":")
        print("\n".join("  " + l for l in shown) or "  (nothing came back)")
        if any(l.startswith("FAIL ") for l in lines) or not shown:
            misses.append(f"{label}: the warnings did not run")
            continue
        got = {l.split(":")[0][5:] for l in lines if l.startswith("WARN ")}
        if got != want:
            misses.append(f"{label}: expected warnings {sorted(want) or 'none'}, got {sorted(got) or 'none'}")
        if words is not None and words_on(lines) != words:
            misses.append(f"{label}: the fixture shows {words_on(lines)} words; the study renders {words}")
        # not measured: a NOTE line for it, and no PASS that covers the slide
        noted = {l.split(":")[0][5:] for l in lines if l.startswith("NOTE ") and "not measured" in l}
        if noted != unmeasured:
            misses.append(f"{label}: expected not measured {sorted(unmeasured) or 'nothing'}, got {sorted(noted) or 'nothing'}")
        passed = {l.split(":")[0][5:] for l in lines if l.startswith("PASS ")}
        if passed & unmeasured:
            misses.append(f"{label}: {sorted(passed & unmeasured)} passed though not measured")
    # drawn to scale: a FAIL line, not a warning. The re-run's own panel A must pass in the starter (its
    # deck.css keeps a bar from being squeezed), and the same rows with one bar sized by hand must fail.
    panel = (FIX / "rerun-panel-a.js").read_text("utf-8")
    for label, js, want in [
        ("the re-run's panel A, each bar carrying its number", panel, "PASS"),
        ("the same panel, Tannersby's 21.9 sized by hand as 16", panel.replace(
            "style=\"width:${Math.round(b.since * PX)}px\"",
            "style=\"width:${Math.round((b.name === 'Tannersby' ? 16 : b.since) * PX)}px\""), "FAIL"),
        ("the same panel, Saltry's change given as a loss (a negative number)", panel.replace(
            'data-value="${b.before}"', 'data-value="${b.name === \'Saltry\' ? -b.before : b.before}"'), "PASS"),
    ]:
        lines = [l for l in craft_lines(js) if l.startswith(("PASS scale:", "FAIL scale:", "NOTE scale:"))]
        print(label + ":")
        print("\n".join("  " + l for l in lines) or "  (no scale line came back)")
        if len(lines) != 1 or not lines[0].startswith(want + " scale:"):
            misses.append(f"{label}: expected one {want} scale line, got {lines or 'none'}")
        elif want == "PASS" and "8 marks in 1 chart" not in lines[0]:
            misses.append(f"{label}: expected all 8 bars measured, got {lines[0]}")
    print("every case came out as it must" if not misses else "\n".join("MISSED " + m for m in misses))
    return 1 if misses else 0


if __name__ == "__main__":
    sys.exit(main())
