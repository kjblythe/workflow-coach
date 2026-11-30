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
arriving last, are not captions. Needs Chrome, Edge or Chromium, like run.py. Exits 1 on any miss.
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


def craft_lines(slides_js):
    tmp = Path(tempfile.mkdtemp(prefix="craft-cal-"))
    try:
        copy = tmp / "deck"
        shutil.copytree(DECK, copy, ignore=shutil.ignore_patterns("film", "exports", "*.pdf"))
        (copy / "slides.js").write_text(slides_js, encoding="utf-8")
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
    cases = [
        ("study 4 (approved)", (FIX / "study-4-quiet-summary.js").read_text("utf-8"), set(), 124),
        ("study 1v3 (rejected)", (FIX / "study-1v3-tonights-line.js").read_text("utf-8"), {"motion", "captions", "words"}, 134),
        ("a label and a source line after a mark", LABELS, set(), None),
    ]
    for label, js, want, words in cases:
        lines = craft_lines(js)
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
    print("every case came out as it must" if not misses else "\n".join("MISSED " + m for m in misses))
    return 1 if misses else 0


if __name__ == "__main__":
    sys.exit(main())
