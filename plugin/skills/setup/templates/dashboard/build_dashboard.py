#!/usr/bin/env python3
"""Build the data-health page from the export, when the Dashboard artifact isn't used. Standard library only.

Copy this file into the research folder's pipeline/ (next to export.py). It reads exports/ only, never the
database, and writes one plain, self-contained page: dashboard/index.html.

    python3 pipeline/build_dashboard.py              write dashboard/index.html from exports/
    python3 pipeline/build_dashboard.py --check      fail if the page is missing, older than the export, or
                                                     differs from what the export gives now (edited by hand)
    python3 pipeline/build_dashboard.py --self-test  prove the page and the check, in a scratch folder

Rules it keeps:
  * Every number on the page is traced to its export file and column: each table's caption names the file,
    each column heading names the column, each figure carries data-source and data-field.
  * Totals and summaries only. It shows the sections below and nothing else, and the export it reads
    already refuses row-level data. No per-person data reaches the page.
  * No percentage alone: a percentage is shown with its numerator and base.
  * The page is generated, never edited. --check rebuilds it in memory and compares, and fails when the
    page is older than any export file.
  * It refuses to build over a stale export (the database changed after the last export): run
    python3 pipeline/manifest.py --check, then python3 pipeline/export.py --write, first.
"""
import argparse
import csv
import hashlib
import html
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Each section: export file, heading, the columns shown (column, label), and an optional row filter.
SECTIONS = [
    ("rows_per_source.csv", "Rows per source",
     [("source_id", "Source"), ("title", "Title"), ("files", "Files"), ("rows", "Rows"),
      ("respondents", "Respondents"), ("respondents_excluded", "Left out"), ("open_flags", "Open flags"),
      ("last_pull_at", "Last pull")], None),
    ("rows_per_pull.csv", "Rows per pull",
     [("pull", "Pull"), ("source_id", "Source"), ("pulled_at", "Pulled"), ("files", "Files"), ("rows", "Rows"),
      ("respondents", "Respondents")], None),
    ("changes_since_last_pull.csv", "Since the last pull",
     [("source_id", "Source"), ("rows_before", "Rows before"), ("rows_added", "Rows added"),
      ("rows_now", "Rows now"), ("flags_raised", "Flags raised")], None),
    ("results.csv", "Results with bases",
     [("label", "Result"), ("pct", "Percent"), ("numerator", "Count"), ("base", "Base"),
      ("base_definition", "Base is")], None),
    ("means.csv", "Averages with n",
     [("label", "Average"), ("mean", "Mean"), ("n", "n"), ("blanks_excluded", "Blanks left out"), ("base", "Base"),
      ("base_definition", "Base is")], None),
    ("filters.csv", "Filters applied",
     [("description", "Filter"), ("rows_before", "Before"), ("rows_after", "After"), ("removed", "Removed")], None),
    ("data_quality.csv", "Open data-quality flags",
     [("flag_id", "Flag"), ("source_id", "Source"), ("kind", "Kind"), ("severity", "Severity"),
      ("description", "What")], ("status", "open")),
    ("flags_by_kind.csv", "Flags by kind",
     [("source_id", "Source"), ("kind", "Kind"), ("status", "Status"), ("flags", "Flags"),
      ("flags_leaving_someone_out", "Leaving someone out")], None),
    ("code_counts.csv", "Themes by respondent",
     [("code", "Theme"), ("respondents", "Respondents"), ("base", "Base"), ("pct", "Percent")], None),
    ("code_counts_by_key.csv", "Themes by file or row",
     [("code", "Theme"), ("source_id", "Source"), ("counted_by", "Counted by"), ("units", "Count"), ("base", "Base"),
      ("pct", "Percent")], None),
]
TOTALS = ("totals.csv", [("sources", "Sources"), ("pulls", "Pulls"), ("files", "Files"), ("rows", "Rows"),
                         ("open_flags", "Open flags"), ("closed_flags", "Closed flags"), ("results", "Results"),
                         ("decisions", "Decisions"), ("last_pull_at", "Last pull")])
NUMERIC = {"pull", "files", "rows", "respondents", "respondents_excluded", "open_flags", "rows_before", "rows_added",
           "rows_now", "flags_raised", "pct", "numerator", "base", "rows_after", "removed", "flags",
           "flags_leaving_someone_out", "sources", "pulls", "closed_flags", "results", "decisions", "mean", "n",
           "blanks_excluded", "units"}

CSS = """
:root { --bg: #ffffff; --fg: #1a1a1a; --muted: #555555; --line: #d0d0d0; --head: #f2f2f2; }
@media (prefers-color-scheme: dark) { :root { --bg: #161616; --fg: #ececec; --muted: #b0b0b0; --line: #444444; --head: #222222; } }
body { background: var(--bg); color: var(--fg); font: 16px/1.5 system-ui, sans-serif; margin: 0 auto;
       max-width: 72rem; padding: 1rem; }
h1 { font-size: 1.5rem; } h2 { font-size: 1.15rem; margin-top: 2rem; }
p, caption, .src { color: var(--muted); }
.src { font-size: 0.85rem; }
dl { display: grid; grid-template-columns: repeat(auto-fill, minmax(10rem, 1fr)); gap: 0.75rem; }
dl div { border: 1px solid var(--line); padding: 0.5rem 0.75rem; }
dt { font-size: 0.9rem; } dd { margin: 0; font-size: 1.25rem; font-variant-numeric: tabular-nums; }
.wrap { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; }
caption { text-align: left; padding-bottom: 0.25rem; }
th, td { border-bottom: 1px solid var(--line); padding: 0.35rem 0.5rem; text-align: left; vertical-align: top; }
thead th { background: var(--head); }
td.num { text-align: right; font-variant-numeric: tabular-nums; }
code { font-size: 0.85em; }
"""


def paths(root=None):
    root = Path(root or ROOT)
    return root, root / "exports", root / "dashboard" / "index.html", root / "research.db"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(exports, name):
    p = exports / name
    if not p.exists():
        return None
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(v):
    return html.escape("" if v is None else str(v))


def cell(source, field, value, extra=""):
    cls = ' class="num"' if field in NUMERIC else ""
    shown = f"{value}%" if field == "pct" and value != "" else value
    return f'<td{cls} data-source="{esc(source)}" data-field="{esc(field)}"{extra}>{esc(shown)}</td>'


class Refusal(Exception):
    pass


def render(root=None):
    """The page, as bytes, from exports/ alone. Raises Refusal when the export is missing or stale."""
    root, exports, _page, db = paths(root)
    meta_path = exports / "export_meta.json"
    if not meta_path.exists():
        raise Refusal("there is no export yet. Fix: python3 pipeline/export.py --write")
    meta = json.loads(meta_path.read_text())
    if db.exists() and meta.get("db_sha256") != sha256(db):
        raise Refusal("the database changed after the last export, so the page would show stale numbers. Fix: "
                      "python3 pipeline/manifest.py --check; when it passes, python3 pipeline/export.py --write")
    out = ['<!doctype html>', '<html lang="en">', '<head>', '<meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<title>Data health</title>',
           f'<meta name="export-meta-sha256" content="{sha256(meta_path)}">',
           f'<style>{CSS}</style>', '</head>', '<body>', '<main>', '<h1>Data health</h1>',
           f'<p>Built from the export written {esc(meta.get("generated_at", "at an unknown time"))}. Every number '
           'below comes from the export file and column named beside it. This page holds totals and summaries '
           'only; it is rebuilt after each export and never edited by hand.</p>']
    left_out = []
    totals = read(exports, TOTALS[0])
    if totals:
        out.append(f'<h2 id="totals">Totals</h2><p class="src">From <code>exports/{TOTALS[0]}</code>.</p><dl>')
        for field, label in TOTALS[1]:
            out.append(f'<div><dt>{esc(label)} <span class="src">(<code>{field}</code>)</span></dt>'
                       f'<dd data-source="{TOTALS[0]}" data-field="{field}">{esc(totals[0].get(field, ""))}</dd></div>')
        out.append('</dl>')
    for name, title, cols, keep in SECTIONS:
        rows = read(exports, name)
        if rows is not None and keep:
            rows = [r for r in rows if r.get(keep[0]) == keep[1]]
        if not rows:
            left_out.append(title)
            continue
        cols = [(c, l) for c, l in cols if c in rows[0]]
        sid = name.replace(".csv", "")
        out.append(f'<h2 id="{sid}">{esc(title)}</h2><div class="wrap"><table>'
                   f'<caption>From <code>exports/{name}</code>; each heading names its column.</caption><thead><tr>')
        out += [f'<th scope="col">{esc(l)} <span class="src">(<code>{c}</code>)</span></th>' for c, l in cols]
        out.append('</tr></thead><tbody>')
        for r in rows:
            out.append('<tr>' + "".join(cell(name, c, r.get(c, "")) for c, _l in cols) + '</tr>')
        out.append('</tbody></table></div>')
    if left_out:
        out.append(f'<p>Left out, since their export has no rows yet: {esc(", ".join(left_out))}.</p>')
    out += ['</main>', '</body>', '</html>', '']
    return "\n".join(out).encode("utf-8")


def write(root=None):
    root, _exports, page, _db = paths(root)
    data = render(root)
    page.parent.mkdir(exist_ok=True)
    page.write_bytes(data)
    return page


def check(root=None):
    """[(problem, fix)]; empty when the page is newer than the export and matches it."""
    root, exports, page, _db = paths(root)
    fix = "python3 pipeline/build_dashboard.py"
    if not page.exists():
        return [("dashboard/index.html doesn't exist", fix)]
    try:
        fresh = render(root)
    except Refusal as r:
        return [(str(r), "see the Fix above")]
    problems = []
    newest = max((p for p in exports.iterdir() if p.is_file()), key=lambda p: p.stat().st_mtime)
    if page.stat().st_mtime < newest.stat().st_mtime:
        problems.append((f"the page is older than exports/{newest.name}: the export changed after it was built", fix))
    if page.read_bytes() != fresh:
        problems.append(("the page differs from what the export gives now (stale, or edited by hand)", fix))
    return problems


def self_test():
    results = []

    def expect(label, ok):
        results.append((label, ok))
        print(f"  {'ok  ' if ok else 'FAIL'}  {label}")

    tmp = Path(tempfile.mkdtemp(prefix="dashboard-self-test-"))
    try:
        ex = tmp / "exports"
        ex.mkdir()
        (ex / "totals.csv").write_text("sources,pulls,files,rows,open_flags,closed_flags,results,decisions,last_pull_at\n"
                                       "2,3,4,120,1,2,1,2,2026-04-20T09:00:00+00:00\n")
        (ex / "rows_per_pull.csv").write_text("pull,source_id,pulled_at,files,rows,respondents\n"
                                              "1,survey,2026-04-06T09:00:00+00:00,1,80,79\n"
                                              "2,survey,2026-04-13T09:00:00+00:00,1,40,40\n")
        (ex / "results.csv").write_text("result_id,label,numerator,base,pct,base_id,base_definition\n"
                                        "q1-top,Rated ease 6 or 7,7,9,77.8,rated,Everyone who rated q1\n")
        (ex / "data_quality.csv").write_text("flag_id,source_id,kind,severity,status,description\n"
                                             "DQ-1,survey,test-row,low,open,A row looks like a test entry\n"
                                             "DQ-2,survey,other,low,closed,An old problem\n")
        (ex / "code_counts.csv").write_text("code,source_id,respondents,mentions,base,pct\n")
        (ex / "export_meta.json").write_text(json.dumps({"generated_at": "2026-04-20T09:05:00+00:00"}))
        write(tmp)
        page = (tmp / "dashboard" / "index.html").read_text()
        expect("the page renders from the export", "<h1>Data health</h1>" in page)
        expect("every figure names its export file and column",
               'data-source="totals.csv" data-field="open_flags">1<' in page
               and 'data-source="results.csv" data-field="base">9<' in page)
        expect("rows per pull, which data-health.md promises, has its section, each pull's rows traced to its column",
               '<h2 id="rows_per_pull">Rows per pull</h2>' in page
               and 'data-source="rows_per_pull.csv" data-field="rows">40<' in page)
        expect("a percentage appears with its count and base", 'data-field="pct">77.8%<' in page
               and 'data-field="numerator">7<' in page)
        expect("open flags only, and an empty export is left out with a note",
               "DQ-1" in page and "DQ-2" not in page and "Left out" in page and "Themes by respondent" in page)
        expect("no script and a language set (plain and accessible)", "<script" not in page and 'lang="en"' in page)
        expect("--check passes right after a build", check(tmp) == [])
        meta = ex / "export_meta.json"
        meta.write_text(json.dumps({"generated_at": "2026-04-27T09:05:00+00:00"}))   # a new export
        earlier = meta.stat().st_mtime - 5
        os.utime(tmp / "dashboard" / "index.html", (earlier, earlier))                # the page predates it
        expect("--check fails when the export is newer than the page", len(check(tmp)) == 2)
        write(tmp)
        expect("--check passes once rebuilt", check(tmp) == [])
        p = tmp / "dashboard" / "index.html"
        p.write_text(p.read_text().replace('data-field="rows">120<', 'data-field="rows">121<'))
        expect("--check fails on a number edited by hand", check(tmp) != [])
        (tmp / "research.db").write_bytes(b"not the database the export came from")
        try:
            render(tmp)
            expect("refuses to build over an export older than the database", False)
        except Refusal:
            expect("refuses to build over an export older than the database", True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    failed = [l for l, ok in results if not ok]
    print(f"REFUSING: self-test failed {len(failed)} of {len(results)}" if failed
          else f"self-test passed: {len(results)} of {len(results)}")
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true", help="fail if the page is missing, stale or edited")
    g.add_argument("--self-test", action="store_true", help="prove the page and the check")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.check:
        problems = check()
        if problems:
            print(f"REFUSING: dashboard check found {len(problems)} problem(s)")
            for what, fix in problems:
                print(f"  - {what}\n    Fix: {fix}")
            return 1
        print("dashboard check passed: the page is newer than the export and matches it")
        return 0
    try:
        page = write()
    except Refusal as r:
        print(f"REFUSING: {r}")
        return 1
    print(f"dashboard: wrote {os.path.relpath(page, ROOT)} from exports/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
