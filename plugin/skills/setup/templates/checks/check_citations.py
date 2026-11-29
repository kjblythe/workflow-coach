#!/usr/bin/env python3
"""Citation check: every source a draft cites is in sources.md and was opened. Python 3 standard library only.

    python3 checks/check_citations.py                       check every draft under the project folder
    python3 checks/check_citations.py DRAFT_OR_FOLDER ...   check only these (a deliverable's folder, say)
    python3 checks/check_citations.py --self-test           prove each failure fires, in a scratch folder

Run from the project folder, as checks/check.sh runs it. sources.md (or --sources PATH) is the list: one
table row per source, | Id | Source | Link or file | Date opened | What it supports |, ids S-1, S-2, ...

A draft is a .md, .txt or .html file that cites a source by id in square brackets ([S-3], [S-3, S-7]),
or any file named on the command line. raw/ (material as it arrived), checks/, research/, .claude/ and
.git/ are never read as drafts, nor are sources.md, CLAUDE.md and README files.

It fails (exit 1) when:
  * a draft cites an id that isn't in the list;
  * a cited source has no date opened (YYYY-MM-DD): it was found, not read;
  * a draft links to an address (http or https) that isn't in the list's Link column;
  * the list itself is broken: a row with the wrong number of cells, an id that isn't S-n, an id listed
    twice, or a row with nothing under What it supports.
With no draft citing anything yet, it prints "nothing to check yet:" and passes, so the ladder shows it.
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CITE = re.compile(r"\[(S-\d+(?:\s*[,;]\s*S-\d+)*)\]")
LINK = re.compile(r"https?://[^\s)\]>\"'|]+")
SKIP_DIRS = {"raw", "checks", "research", ".claude", ".git", "node_modules"}
SKIP_FILES = {"sources.md", "claude.md"}
DRAFT_SUFFIXES = {".md", ".txt", ".html"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def norm_link(u):
    return u.rstrip(".,;:").rstrip("/").lower()


def read_sources(path):
    """({id: {"link", "opened", "supports"}}, [problems])."""
    if not path.exists():
        return {}, [f"{path} doesn't exist; the citation check has no list to check against"]
    rows, problems, header_seen = {}, [], False
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not header_seen:
            header_seen = True  # the header row
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue  # the |---| row
        if len(cells) != 5:
            problems.append(f"{path}:{n}: needs 5 cells (Id | Source | Link or file | Date opened | What it supports)")
            continue
        sid, _title, link, opened, supports = cells
        if "{{" in line:
            continue  # the template's example row, not yet filled
        if not re.fullmatch(r"S-\d+", sid):
            problems.append(f"{path}:{n}: the id '{sid}' should look like S-1")
            continue
        if sid in rows:
            problems.append(f"{path}:{n}: {sid} is listed twice")
        if not supports:
            problems.append(f"{path}:{n}: {sid} says nothing under What it supports")
        rows[sid] = {"link": link, "opened": opened, "supports": supports}
    return rows, problems


def draft_files(root, given):
    if given:
        out = []
        for g in given:
            p = Path(g)
            out += [f for f in sorted(p.rglob("*")) if f.is_file() and f.suffix.lower() in DRAFT_SUFFIXES] if p.is_dir() else [p]
        return out, True
    out = []
    for f in sorted(root.rglob("*")):
        rel = f.relative_to(root)
        if not f.is_file() or f.suffix.lower() not in DRAFT_SUFFIXES:
            continue
        if any(part in SKIP_DIRS for part in rel.parts[:-1]) or f.name.lower() in SKIP_FILES \
                or f.name.lower().startswith("readme"):
            continue
        out.append(f)
    return out, False


def check(root, sources_path, given=()):
    root = Path(root)
    listed, problems = read_sources(sources_path)
    links = {norm_link(m) for s in listed.values() for m in LINK.findall(s["link"])}
    files, named = draft_files(root, given)
    drafts = 0
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        cited = [i.strip() for m in CITE.findall(text) for i in re.split(r"[,;]", m)]
        if not cited and not named:
            continue
        drafts += 1
        where = f.relative_to(root) if f.is_absolute() and root in f.parents else f
        for sid in sorted(set(cited), key=lambda x: int(x[2:])):
            if sid not in listed:
                problems.append(f"{where}: cites {sid}, which isn't in {sources_path.name}")
            elif not DATE.match(listed[sid]["opened"]):
                problems.append(f"{where}: cites {sid}, which has no date opened in {sources_path.name} "
                                "(found, not read)")
        for url in sorted({norm_link(u) for u in LINK.findall(text)}):
            if url not in links:
                problems.append(f"{where}: links to {url}, which isn't in {sources_path.name}")
    if drafts == 0 and not sources_path.exists():
        problems = []   # no list yet, and nothing cites one: nothing to check yet
    if problems:
        print(f"REFUSING: citation check found {len(problems)} problem(s)")
        for p in problems:
            print(f"  - {p}")
        print(f"  Fix: open and read each source named above and add its row to {sources_path.name} (with the date "
              "opened and what it supports), or take the citation out of the draft")
        return 1
    if drafts == 0:
        print("nothing to check yet: no draft cites a source ([S-n]) yet")
        return 0
    print(f"citation check passed: {drafts} draft(s), every cited source listed and opened")
    return 0


def self_test():
    here = Path(__file__).resolve()
    results = []

    def expect(label, ok):
        results.append((label, ok))
        print(f"  {'ok  ' if ok else 'FAIL'}  {label}")

    tmp = Path(tempfile.mkdtemp(prefix="citations-self-test-"))
    try:
        (tmp / "checks").mkdir()
        shutil.copy2(here, tmp / "checks" / here.name)
        (tmp / "raw").mkdir()
        (tmp / "raw" / "saved-page.md").write_text("A page as it arrived: https://elsewhere.example/x [S-99]\n")

        def run(*args):
            p = subprocess.run([sys.executable, f"checks/{here.name}", *args], cwd=tmp, capture_output=True, text=True)
            return p.returncode, p.stdout + p.stderr

        code, out = run()
        expect("with no sources.md yet and no draft citing anything, it says there is nothing to check yet",
               code == 0 and out.startswith("nothing to check yet:"))
        (tmp / "early.md").write_text("Costs rose [S-1].\n")
        code, out = run()
        expect("with no sources.md yet, a draft that cites a source fails", code == 1 and "doesn't exist" in out)
        (tmp / "early.md").unlink()
        (tmp / "sources.md").write_text(
            "# Sources\n\n| Id | Source | Link or file | Date opened | What it supports |\n|---|---|---|---|---|\n"
            "| S-1 | A report | https://example.org/report | 2026-01-05 | Costs rose |\n"
            "| S-2 | A survey note | raw/note.pdf | 2026-01-06 | Most people walk |\n"
            "| S-3 | A search result | https://example.org/other |  | Not read yet |\n")
        code, out = run()
        expect("with no draft citing anything, it says there is nothing to check yet",
               code == 0 and out.startswith("nothing to check yet:"))
        (tmp / "brief").mkdir()
        draft = tmp / "brief" / "draft.md"
        draft.write_text("Costs rose [S-1], and most people walk [S-1, S-2]. See https://example.org/report.\n")
        code, out = run()
        expect("a clean draft passes, and raw/ is never read as a draft", code == 0 and "passed: 1 draft" in out)
        clean = draft.read_text()
        draft.write_text(clean + "Prices doubled [S-4].\n")
        code, out = run()
        expect("fails on a cited id that isn't in the list", code == 1 and "cites S-4" in out)
        draft.write_text(clean + "Usage fell [S-3].\n")
        code, out = run()
        expect("fails on a cited source with no date opened", code == 1 and "no date opened" in out)
        draft.write_text(clean + "More at https://example.net/blog.\n")
        code, out = run()
        expect("fails on a link that isn't in the list", code == 1 and "example.net/blog" in out)
        draft.write_text(clean)
        listed = (tmp / "sources.md").read_text()
        (tmp / "sources.md").write_text(listed + "| S-2 | Twice | x | 2026-01-07 | Again |\n")
        code, out = run()
        expect("fails on an id listed twice", code == 1 and "listed twice" in out)
        (tmp / "sources.md").write_text(listed)
        notes = tmp / "notes.md"
        notes.write_text("My own notes, with a link I haven't read: https://example.com/later\n")
        code, out = run()
        expect("a file that cites nothing (the user's own notes) isn't read as a draft", code == 0)
        code, out = run("notes.md")
        expect("a file named on the command line is checked even with no citation", code == 1 and "example.com/later" in out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    failed = [label for label, ok in results if not ok]
    if failed:
        print(f"REFUSING: self-test failed {len(failed)} of {len(results)}")
        return 1
    print(f"self-test passed: {len(results)} of {len(results)}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("drafts", nargs="*", help="drafts or folders to check; default: every draft under the project")
    ap.add_argument("--sources", default="sources.md", help="the sources list (default sources.md)")
    ap.add_argument("--self-test", action="store_true", help="prove each failure fires, in a scratch folder")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    return check(Path.cwd(), Path(a.sources), a.drafts)


if __name__ == "__main__":
    sys.exit(main())
