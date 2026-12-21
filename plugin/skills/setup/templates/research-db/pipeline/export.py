#!/usr/bin/env python3
"""Export totals and summaries from the research database for a dashboard. Standard library only.

    python3 pipeline/export.py              dry run: say what would be written, change nothing
    python3 pipeline/export.py --write      write exports/*.csv and exports/export_meta.json
    python3 pipeline/export.py --check      fail if the export is missing, older than the database, or differs
    python3 pipeline/export.py --self-test  prove every refusal and the --check fire, in a scratch copy

The export is the only thing a dashboard reads. Anyone who opens the dashboard can read its files, so
the export holds totals and summaries only, never one row per person. It refuses to write when:
  1. an export's SQL reads record_key other than as COUNT(DISTINCT ...record_key) or the
     blank-key test, or reads a record's value, an excerpt, a record_id or a flag's detail;
  2. an export has a column named like a person's identifier (respondent, participant, email...);
  3. any text cell carries a respondent id (keys of respondent-keyed sources with a letter in them,
     such as r014, are checked; keys of row-keyed sources, such as a week or a region, are labels;
     ingest flags a source whose ids are plain numbers, which this can't check),
     or names a row number ("row 14"): a flag's row-level evidence stays in the database;
  4. an export has a percentage column with no base column beside it, or an average (mean, avg) with no n
     column beside it; or its SQL averages with AVG, which counts a blank cast to a number as 0 and keeps
     no n (averages come from the means table, written by pipeline/means.py);
  5. a coded excerpt doesn't appear word for word in its record (the verbatim check);
  6. a filter changed nothing and isn't marked as expected to, with a decision saying why (a filter
     that filters nothing is a bug);
  7. a repeated-key flag is open: a key that appears twice in one file (someone who sent the form
     twice) counts once, from one row, and a decision must say which (flag.py resolve --decision).

To add an export: append to EXPORTS below (name, title, grain, sql), run --write, then --check.
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import manifest  # noqa: E402  (same folder: the read-only open that survives '#' in a folder name)

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "research.db"
OUT = ROOT / "exports"
META = "export_meta.json"

# Each export: name (file name and dashboard dataset id), title (two to five words),
# grain (the columns that tell rows apart), sql (one SELECT; totals and summaries only).
EXPORTS = [
    {
        "name": "totals",
        "title": "Totals",
        "grain": [],
        "sql": """
            SELECT (SELECT COUNT(*) FROM sources)                                   AS sources,
                   (SELECT COUNT(*) FROM ingest_runs)                               AS pulls,
                   (SELECT COUNT(*) FROM raw_files)                                 AS files,
                   (SELECT COALESCE(SUM(rows), 0) FROM raw_files)                   AS rows,
                   (SELECT COUNT(*) FROM data_quality WHERE status = 'open')        AS open_flags,
                   (SELECT COUNT(*) FROM data_quality WHERE status = 'closed')      AS closed_flags,
                   (SELECT COUNT(*) FROM results)                                   AS results,
                   (SELECT COUNT(*) FROM decisions)                                 AS decisions,
                   (SELECT MAX(finished_at) FROM ingest_runs)                       AS last_pull_at
        """,
    },
    {
        "name": "rows_per_source",
        "title": "Rows per source",
        "grain": ["source_id"],
        "sql": """
            SELECT s.source_id, s.title, s.kind,
                   (SELECT COUNT(*) FROM raw_files f WHERE f.source_id = s.source_id)               AS files,
                   (SELECT COALESCE(SUM(f.rows), 0) FROM raw_files f WHERE f.source_id = s.source_id) AS rows,
                   s.key_kind,
                   CASE WHEN s.key_kind = 'respondent' THEN
                   (SELECT COUNT(DISTINCT v.record_key) FROM respondent_records v
                     WHERE v.source_id = s.source_id) END                                           AS respondents,
                   CASE WHEN s.key_kind = 'respondent' THEN
                   (SELECT COUNT(DISTINCT e.record_key) FROM excluded_records e
                     WHERE e.source_id = s.source_id) END                                           AS respondents_excluded,
                   (SELECT COUNT(*) FROM data_quality q
                     WHERE q.source_id = s.source_id AND q.status = 'open')                         AS open_flags,
                   (SELECT MAX(f.ingested_at) FROM raw_files f WHERE f.source_id = s.source_id)     AS last_pull_at
            FROM sources s
            ORDER BY s.source_id
        """,
    },
    {
        "name": "rows_per_pull",
        "title": "Rows per pull",
        "grain": ["pull", "source_id"],
        "sql": """
            SELECT f.run_id AS pull, f.source_id, MIN(f.ingested_at) AS pulled_at,
                   COUNT(*) AS files, SUM(f.rows) AS rows,
                   CASE WHEN (SELECT key_kind FROM sources s WHERE s.source_id = f.source_id) = 'respondent' THEN
                   (SELECT COUNT(DISTINCT v.record_key) FROM respondent_records v JOIN raw_files f2 ON f2.file_id = v.file_id
                     WHERE f2.run_id = f.run_id AND f2.source_id = f.source_id) END AS respondents
            FROM raw_files f
            GROUP BY f.run_id, f.source_id
            ORDER BY f.run_id, f.source_id
        """,
    },
    {
        "name": "changes_since_last_pull",
        "title": "Since the last pull",
        "grain": ["source_id"],
        "sql": """
            WITH last AS (SELECT MAX(run_id) AS run_id FROM ingest_runs)
            SELECT s.source_id,
                   (SELECT COALESCE(SUM(f.rows), 0) FROM raw_files f, last
                     WHERE f.source_id = s.source_id AND f.run_id < last.run_id)  AS rows_before,
                   (SELECT COALESCE(SUM(f.rows), 0) FROM raw_files f, last
                     WHERE f.source_id = s.source_id AND f.run_id = last.run_id)  AS rows_added,
                   (SELECT COALESCE(SUM(f.rows), 0) FROM raw_files f
                     WHERE f.source_id = s.source_id)                             AS rows_now,
                   (SELECT COUNT(*) FROM data_quality q
                     WHERE q.source_id = s.source_id
                       AND q.raised_at >= COALESCE((SELECT started_at FROM ingest_runs, last
                                                     WHERE ingest_runs.run_id = last.run_id), '')) AS flags_raised,
                   (SELECT finished_at FROM ingest_runs, last WHERE ingest_runs.run_id = last.run_id) AS last_pull_at
            FROM sources s
            ORDER BY s.source_id
        """,
    },
    {
        "name": "results",
        "title": "Results with bases",
        "grain": ["result_id"],
        "sql": """
            SELECT r.result_id, r.label, r.numerator, r.base, r.pct, r.base_id, b.definition AS base_definition,
                   r.filter_id, r.source_id, r.computed_by, r.computed_at
            FROM results r JOIN bases b ON b.base_id = r.base_id
            ORDER BY r.result_id
        """,
    },
    {
        "name": "means",
        "title": "Averages with n",
        "grain": ["mean_id"],
        "sql": """
            SELECT m.mean_id, m.label, m.mean, m.n, m.blanks_excluded, m.base, m.base_id,
                   b.definition AS base_definition, m.scale_min, m.scale_max, m.filter_id, m.source_id,
                   m.computed_by, m.computed_at
            FROM means m JOIN bases b ON b.base_id = m.base_id
            ORDER BY m.mean_id
        """,
    },
    {
        "name": "filters",
        "title": "Filters applied",
        "grain": ["filter_id"],
        "sql": """
            SELECT filter_id, description, applies_to, rows_before, rows_after,
                   rows_before - rows_after AS removed, no_change_ok, decision_id, applied_at
            FROM filters
            ORDER BY applied_at, filter_id
        """,
    },
    {
        "name": "data_quality",
        "title": "Data-quality flags",
        "grain": ["flag_id"],
        "sql": """
            SELECT flag_id, source_id, kind, severity, status, description, raised_by, raised_at,
                   resolution, decision_id, closed_at
            FROM data_quality
            ORDER BY CAST(substr(flag_id, 4) AS INTEGER)
        """,
    },
    {
        "name": "flags_by_kind",
        "title": "Flags by kind",
        "grain": ["source_id", "kind", "status"],
        "sql": """
            SELECT source_id, kind, status, COUNT(*) AS flags, SUM(excludes) AS flags_leaving_someone_out
            FROM data_quality
            GROUP BY source_id, kind, status
            ORDER BY source_id, kind, status
        """,
    },
    {
        "name": "code_counts",
        "title": "Themes by respondent",
        "grain": ["code", "source_id"],
        "sql": """
            SELECT code, source_id, respondents, mentions, base,
                   ROUND(100.0 * respondents / base, 1) AS pct
            FROM code_counts
            ORDER BY source_id, respondents DESC, code
        """,
    },
    {
        "name": "code_counts_by_key",
        "title": "Themes by file or row",
        "grain": ["code", "source_id"],
        "sql": """
            SELECT code, source_id, counted_by, units, mentions, base,
                   ROUND(100.0 * units / base, 1) AS pct
            FROM code_counts_by_key
            ORDER BY source_id, units DESC, code
        """,
    },
]


class Refusal(Exception):
    def __init__(self, problems):
        super().__init__("; ".join(p for p, _ in problems))
        self.problems = problems  # list of (what broke, fix)


# ---------------------------------------------------------------- guards

ALLOWED_KEY_USES = [
    re.compile(r"COUNT\s*\(\s*DISTINCT\s+(?:\w+\.)?record_key\s*\)", re.I),
    re.compile(r"(?:\w+\.)?record_key\s*<>\s*''", re.I),
]
FORBIDDEN_IN_SQL = re.compile(r"\b(?:\w+\.)?(record_key|record_id|excerpt|detail)\b|\b\w+\.value\b|\bvalue\s+AS\b|SELECT\s+value\b", re.I)
ROW_NUMBER = re.compile(r"\b(?:rows?|lines?)\s+#?\d+", re.I)
IDENTIFIER_COLUMN = re.compile(
    r"^(respondent|participant|person|people|user|patient|subject|member|customer|interviewee)(_?id|_?name)?$"
    r"|email|phone|e_?mail|first_?name|last_?name|full_?name|^name$|record_id|excerpt|verbatim|quote", re.I)
PCT_COLUMN = re.compile(r"^(pct|percent|percentage|share|rate)$|_pct$|_percent$|^pct_", re.I)
MEAN_COLUMN = re.compile(r"^(mean|avg|average)$|_(mean|avg|average)$|^(mean|avg|average)_", re.I)
N_COLUMN = re.compile(r"^n$|_n$", re.I)
AVG_IN_SQL = re.compile(r"\bAVG\s*\(", re.I)


def sql_problems(spec):
    """Rule 1: the SQL reads people only through counts."""
    sql = spec["sql"]
    if AVG_IN_SQL.search(sql):
        return [(f"export '{spec['name']}' averages with AVG, which counts a blank cast to a number as 0 and keeps no n",
                 "compute the average in an analysis script with pipeline/means.py (record_mean), then export it "
                 "from the means table, n beside it")]
    for pattern in ALLOWED_KEY_USES:
        sql = pattern.sub(" ", sql)
    m = FORBIDDEN_IN_SQL.search(sql)
    if m:
        return [(f"export '{spec['name']}' reads '{m.group(0).strip()}', which is row-level data",
                 "rewrite it to count or summarize (COUNT(DISTINCT r.record_key), GROUP BY a category)")]
    return []


def shape_problems(name, columns, rows, respondent_ids):
    problems = []
    for c in columns:  # rule 2
        if IDENTIFIER_COLUMN.search(c):
            problems.append((f"export '{name}' has a column '{c}', named like a person's identifier or their words",
                             "drop or rename the column; the export holds totals and summaries only"))
    pct_cols = [c for c in columns if PCT_COLUMN.search(c)]
    if pct_cols and not any(re.search(r"(^|_)base$|^n$", c, re.I) for c in columns):  # rule 4
        problems.append((f"export '{name}' has a percentage ({', '.join(pct_cols)}) with no base column beside it",
                         "add the base (the count the percentage is out of) as a column named 'base'"))
    mean_cols = [c for c in columns if MEAN_COLUMN.search(c)]
    if mean_cols and not any(N_COLUMN.search(c) for c in columns):  # rule 4
        problems.append((f"export '{name}' has an average ({', '.join(mean_cols)}) with no n beside it",
                         "add n (how many values were averaged) as a column named 'n', from the means table"))
    for row in rows:  # rule 3: a row number in text
        hit = next((c for c, v in zip(columns, row) if isinstance(v, str) and ROW_NUMBER.search(v)), None)
        if hit:
            problems.append((f"export '{name}', column '{hit}', names a row number",
                             "keep which rows in the flag's detail (never exported); describe the problem in plain words"))
            break
    lettered = {i for i in respondent_ids if re.search(r"[A-Za-z]", i) and len(i) >= 2}
    if lettered:  # rule 3
        token = re.compile(r"(?<![A-Za-z0-9_-])(" + "|".join(re.escape(i) for i in sorted(lettered, key=len, reverse=True)) + r")(?![A-Za-z0-9_-])")
        for row in rows:
            for c, v in zip(columns, row):
                if isinstance(v, str) and token.search(v):
                    problems.append((f"export '{name}', column '{c}', carries a respondent id",
                                     "reword that text without the id (say 'one respondent'), then export again"))
                    break
            else:
                continue
            break
    return problems


def integrity_problems(con):
    problems = []
    bad = con.execute("SELECT COUNT(*) FROM excerpts_not_verbatim").fetchone()[0]
    if bad:  # rule 5
        problems.append((f"{bad} coded excerpt(s) don't appear word for word in their record",
                         "SELECT * FROM excerpts_not_verbatim; correct each excerpt to the exact words"))
    rows = con.execute("SELECT flag_id FROM data_quality WHERE kind = 'repeated-key' AND status = 'open'"
                       " ORDER BY CAST(substr(flag_id, 4) AS INTEGER)").fetchall()
    if rows:  # rule 7
        ids = ", ".join(r[0] for r in rows)
        problems.append((f"repeated key(s) still open ({ids}): which row counts hasn't been decided",
                         "record a decision on which row counts, then python3 pipeline/flag.py resolve DQ-n "
                         "--resolution \"...\" --decision D-n (the earliest row counts), adding --keep-row N to "
                         "count row N instead; python3 pipeline/flag.py list --detail shows the rows"))
    rows = con.execute("SELECT filter_id FROM filters_that_changed_nothing").fetchall()
    if rows:  # rule 6
        ids = ", ".join(r[0] for r in rows)
        problems.append((f"filter(s) {ids} changed nothing (same count before and after)",
                         "fix the filter; if no change is right, record a decision saying why, then set no_change_ok = 1 and decision_id to it"))
    return problems


# ---------------------------------------------------------------- building

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    return sha256_bytes(path.read_bytes())


def to_csv(columns, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(columns)
    for row in rows:
        w.writerow(["" if v is None else v for v in row])
    return buf.getvalue().encode("utf-8")


def build(db_path, exports=None):
    """Run every export in memory. Returns {name: (bytes, rows, columns, title)} or raises Refusal."""
    exports = EXPORTS if exports is None else exports
    if not Path(db_path).exists():
        raise Refusal([(f"{Path(db_path).name} doesn't exist", "python3 pipeline/ingest.py --init")])
    con = manifest.connect_ro(db_path)
    try:
        problems = integrity_problems(con)
        # Only respondent keys are personal; a row key (a week, a region) is an ordinary label.
        respondent_ids = [r[0] for r in con.execute(
            "SELECT DISTINCT r.record_key FROM records r JOIN sources s ON s.source_id = r.source_id"
            " WHERE s.key_kind = 'respondent' AND r.record_key <> ''")]
        out = {}
        for spec in exports:
            p = sql_problems(spec)
            if p:
                problems += p
                continue
            cur = con.execute(spec["sql"])
            columns = [d[0] for d in cur.description]
            rows = cur.fetchall()
            problems += shape_problems(spec["name"], columns, rows, respondent_ids)
            out[spec["name"]] = (to_csv(columns, rows), len(rows), columns, spec["title"])
    finally:
        con.close()
    if problems:
        raise Refusal(problems)
    return out


def write(db_path, out_dir, exports=None):
    built = build(db_path, exports)
    out_dir = Path(out_dir)
    out_dir.mkdir(exist_ok=True)
    meta = {
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "db_sha256": sha256_file(Path(db_path)),
        "note": "Totals and summaries only. Anyone who opens a dashboard can read these files.",
        "files": {},
    }
    for name, (data, n, columns, title) in built.items():
        (out_dir / f"{name}.csv").write_bytes(data)
        meta["files"][f"{name}.csv"] = {"title": title, "rows": n, "columns": columns, "sha256": sha256_bytes(data)}
    (out_dir / META).write_text(json.dumps(meta, indent=2) + "\n")
    return built, meta


def check(db_path, out_dir, exports=None):
    """Return a list of (problem, fix). Empty means the export is fresh and matches the database."""
    out_dir = Path(out_dir)
    fix = "python3 pipeline/export.py --write"
    # A stale export is refreshed only once every change since the last run is known to have come through
    # the scripts: a value changed in the database by hand would otherwise be exported as if it were data.
    stale_fix = ("find out what changed since the last script run before re-exporting: python3 pipeline/manifest.py "
                 "--check. Only when it passes, python3 pipeline/export.py --write")
    meta_path = out_dir / META
    if not meta_path.exists():
        return [("there is no export yet", fix)]
    try:
        meta = json.loads(meta_path.read_text())
    except ValueError:
        return [(f"{META} isn't valid JSON", fix)]
    try:
        built = build(db_path, exports)
    except Refusal as r:
        return r.problems
    problems = []
    if meta.get("db_sha256") != sha256_file(Path(db_path)):
        problems.append((f"the database changed after the last export ({meta.get('generated_at', 'unknown time')})", stale_fix))
    expected = {f"{n}.csv" for n in built}
    for name, (data, *_rest) in built.items():
        f = out_dir / f"{name}.csv"
        if not f.exists():
            problems.append((f"exports/{name}.csv is missing", fix))
        elif f.read_bytes() != data:
            problems.append((f"exports/{name}.csv differs from what the database gives now (stale or edited by hand)", stale_fix))
    for f in sorted(out_dir.glob("*.csv")):
        if f.name not in expected:
            problems.append((f"exports/{f.name} isn't one of the defined exports; a dashboard may still read it",
                             f"delete exports/{f.name} or add it to EXPORTS in pipeline/export.py"))
    return problems


# ---------------------------------------------------------------- self-test

def self_test():
    """Build a scratch database, then prove each refusal and each --check failure fires."""
    here = Path(__file__).resolve().parent
    schema = (here.parent / "schema.sql").read_text()
    results = []

    def expect(label, ok):
        results.append((label, ok))
        print(f"  {'ok  ' if ok else 'FAIL'}  {label}")

    tmp = Path(tempfile.mkdtemp(prefix="export-self-test-"))
    # A project folder named the way people name them: '#', a space and (where the system allows it) '?'.
    odd = "Survey #2 Q3?" if os.name != "nt" else "Survey #2 Q3"
    try:
        (tmp / odd).mkdir()
        db = tmp / odd / "research.db"
        out = tmp / odd / "exports"
        con = sqlite3.connect(db)
        con.executescript(schema)
        t = "2026-01-05T10:00:00+00:00"
        con.executescript(f"""
            INSERT INTO sources (source_id, title, kind, format, key_kind, key_columns, added_at) VALUES
              ('survey', 'Test survey', 'survey', 'csv', 'respondent', 'rid', '{t}'),
              ('usage', 'Weekly usage', 'usage', 'csv', 'row', 'week,region', '{t}');
            INSERT INTO ingest_runs (run_id, started_at, finished_at, files_added, rows_added) VALUES (1, '{t}', '{t}', 2, 5);
            INSERT INTO raw_files (file_id, source_id, run_id, path, sha256, bytes, rows, ingested_at) VALUES
              (1, 'survey', 1, 'raw/survey/w1.csv', 'x', 10, 3, '{t}'),
              (2, 'usage', 1, 'raw/usage/w1.csv', 'y', 10, 2, '{t}');
            INSERT INTO records (file_id, source_id, row_number, record_key, field, value) VALUES
              (1, 'survey', 1, 'r001', 'q1', 'The app saved me time'),
              (1, 'survey', 2, 'r002', 'q1', 'Too many steps'),
              (1, 'survey', 3, 'r003', 'q1', 'Saved time every morning'),
              (1, 'survey', 4, 'test9', 'q1', 'test'),
              (2, 'usage', 1, 'W1 | north', 'sessions', '40'),
              (2, 'usage', 2, 'W1 | south', 'sessions', '35');
            INSERT INTO decisions VALUES ('D-1', '{t}', 'test', 'Base is everyone who answered q1', NULL, NULL);
            INSERT INTO bases VALUES ('answered-q1', 3, 'Everyone who answered q1', 'D-1', '{t}');
            INSERT INTO filters VALUES ('drop-blank', 'Drop blank answers', 'survey', 4, 3, 0, 'D-1', '{t}');
            INSERT INTO results (result_id, label, numerator, base_id, base, source_id, filter_id, computed_by, computed_at)
              VALUES ('q1-saved-time', 'Said it saved time', 2, 'answered-q1', 3, 'survey', 'drop-blank', 'self-test', '{t}');
            INSERT INTO codes (code_id, name, definition, added_at) VALUES (1, 'saves time', 'Says the product saves time', '{t}');
            INSERT INTO coded_segments (record_id, code_id, excerpt, coded_by, coded_at) VALUES
              (1, 1, 'saved me time', 'claude', '{t}'), (3, 1, 'Saved time', 'claude', '{t}'),
              (5, 1, '40', 'claude', '{t}');
            INSERT INTO means (mean_id, label, total, n, blanks_excluded, base_id, base, scale_min, scale_max,
                               computed_by, computed_at)
              VALUES ('q2-mean', 'Average q2 rating, 1 to 7', 15, 3, 0, 'answered-q1', 3, 1, 7, 'self-test', '{t}');
            INSERT INTO data_quality (flag_id, source_id, description, raised_by, raised_at) VALUES
              ('DQ-1', 'survey', 'One respondent answered twice', 'test', '{t}');
            INSERT INTO data_quality (flag_id, source_id, kind, severity, description, detail, record_key,
                                      excludes, raised_by, raised_at) VALUES
              ('DQ-3', 'survey', 'test-row', 'low', 'A row looks like a test entry', 'row 4', 'test9', 1,
               'test', '{t}');
        """)
        con.commit()

        # A clean database writes, and --check passes.
        try:
            write(db, out)
            expect("clean data writes an export, in a folder named with '#'", True)
        except Refusal as r:
            expect(f"clean data writes an export (refused: {r})", False)
        except sqlite3.Error as e:  # the database path cut off at '#': a crash, not a refusal
            expect(f"clean data writes an export, in a folder named with '#' (crashed: {e})", False)
        expect("and leaves nothing outside the project folder", os.listdir(tmp) == [odd])
        expect("--check passes right after --write", check(db, out) == [])
        counts = (out / "code_counts.csv").read_text()
        expect("themes are counted by respondent (2 of 3, not mentions)", "saves time,survey,2,2,3,66.7" in counts)
        per_source = (out / "rows_per_source.csv").read_text()
        expect("respondents are counted for a respondent-keyed source only, test rows left out",
               ",respondent,3,1," in per_source and ",row,,," in per_source)
        expect("an average is exported with its n and the blanks left out beside it",
               "q2-mean,\"Average q2 rating, 1 to 7\",5.0,3,0,3," in (out / "means.csv").read_text())
        expect("themes in a source with no person key are counted by row, never as people",
               "saves time,usage,row,1,1,2,50.0" in (out / "code_counts_by_key.csv").read_text()
               and ",usage," not in counts)
        flags = (out / "data_quality.csv").read_text()
        expect("the flag export leaves out the row-level detail", "row 4" not in flags and "test9" not in flags)
        expect("flags are also exported as counts by kind", "survey,test-row,open,1,1" in (out / "flags_by_kind.csv").read_text())
        # A flag whose key has no rows (its file superseded, say) must not count as a person left out.
        con.execute("INSERT INTO data_quality (flag_id, source_id, kind, description, record_key, excludes, raised_by,"
                    " raised_at) VALUES ('DQ-4', 'survey', 'test-row', 'Another test entry', 'gone9', 1, 'test', '{t}')"
                    .replace("{t}", t))
        con.commit()
        write(db, out)
        expect("respondents_excluded counts excluded records, not flags",
               ",respondent,3,1," in (out / "rows_per_source.csv").read_text())
        con.execute("DELETE FROM data_quality WHERE flag_id = 'DQ-4'")
        con.commit()

        def refused(label, exports=None):
            try:
                build(db, exports)
                expect(label, False)
            except Refusal:
                expect(label, True)

        # Rule 1: row-level SQL.
        refused("refuses an export that lists respondents",
                EXPORTS + [{"name": "people", "title": "x", "grain": [], "sql": "SELECT record_key, field FROM records"}])
        refused("refuses an export that reads answers row by row",
                EXPORTS + [{"name": "answers", "title": "x", "grain": [], "sql": "SELECT r.value FROM records r"}])
        # Rule 2: identifier-named column, even from an innocent-looking query.
        refused("refuses a column named like an identifier",
                EXPORTS + [{"name": "named", "title": "x", "grain": [], "sql": "SELECT title AS email FROM sources"}])
        # Rule 4: percentage without its base.
        refused("refuses a percentage with no base",
                EXPORTS + [{"name": "bare", "title": "x", "grain": [], "sql": "SELECT result_id, pct FROM results"}])
        refused("refuses an average with no n beside it",
                EXPORTS + [{"name": "bare_mean", "title": "x", "grain": [], "sql": "SELECT mean_id, mean FROM means"}])
        refused("refuses an export that averages with AVG (a blank cast to a number counts as 0)",
                EXPORTS + [{"name": "avg", "title": "x", "grain": [], "sql":
                            "SELECT AVG(numerator) AS avg_numerator, COUNT(*) AS n FROM results"}])
        # Rule 3: a respondent id in free text.
        con.execute("UPDATE data_quality SET description = 'r002 answered twice' WHERE flag_id = 'DQ-1'")
        con.commit()
        refused("refuses text that carries a respondent id")
        con.execute("UPDATE data_quality SET description = 'One respondent answered twice' WHERE flag_id = 'DQ-1'")
        # Rule 3: a row number in text (how ingest used to word a repeated id).
        con.execute("UPDATE data_quality SET description = 'raw/survey/w1.csv: row 3 repeats the respondent id of row 2'"
                    " WHERE flag_id = 'DQ-1'")
        con.commit()
        refused("refuses text that names a row number")
        refused("refuses an export that reads a flag's row-level detail",
                EXPORTS + [{"name": "details", "title": "x", "grain": [], "sql": "SELECT q.detail FROM data_quality q"}])
        con.execute("UPDATE data_quality SET description = 'One respondent answered twice' WHERE flag_id = 'DQ-1'")
        # A row key is a label, not a person: naming a region in text is fine.
        con.execute("UPDATE data_quality SET description = 'Rows W1 | north and W1 | south look low' WHERE flag_id = 'DQ-1'")
        con.commit()
        try:
            build(db)
            expect("lets text name a row-keyed source's labels (a week, a region)", True)
        except Refusal as r:
            expect(f"lets text name a row-keyed source's labels (refused: {r})", False)
        con.execute("UPDATE data_quality SET description = 'One respondent answered twice' WHERE flag_id = 'DQ-1'")
        # Rule 5: an excerpt that isn't verbatim.
        con.execute("UPDATE coded_segments SET excerpt = 'saves me time' WHERE segment_id = 1")
        con.commit()
        refused("refuses an excerpt that isn't word for word")
        con.execute("UPDATE coded_segments SET excerpt = 'saved me time' WHERE segment_id = 1")
        # Rule 6: a filter that changed nothing.
        con.execute("UPDATE filters SET rows_before = 3 WHERE filter_id = 'drop-blank'")
        con.commit()
        refused("refuses a filter that changed nothing")
        con.execute("UPDATE filters SET no_change_ok = 1, decision_id = NULL WHERE filter_id = 'drop-blank'")
        con.commit()
        refused("refuses a filter marked as expected to change nothing, with no decision saying why")
        con.execute("UPDATE filters SET decision_id = 'D-1' WHERE filter_id = 'drop-blank'")
        con.commit()
        try:
            build(db)
            expect("accepts a filter that changed nothing when a decision says why", True)
        except Refusal as r:
            expect(f"accepts a filter that changed nothing when a decision says why (refused: {r})", False)
        con.execute("UPDATE filters SET rows_before = 4, no_change_ok = 0 WHERE filter_id = 'drop-blank'")
        # Rule 7: a repeated key nobody has decided on.
        con.execute("INSERT INTO data_quality (flag_id, source_id, kind, description, record_key, file_id, raised_by,"
                    " raised_at) VALUES ('DQ-5', 'survey', 'repeated-key', 'Two rows share one respondent id', 'r002', 1,"
                    " 'test', 'x')")
        con.commit()
        refused("refuses while a repeated key is open, with no decision on which row counts")
        con.execute("UPDATE data_quality SET status = 'closed', resolution = 'Earliest counts', decision_id = 'D-1',"
                    " closed_at = 'x' WHERE flag_id = 'DQ-5'")
        con.commit()

        # --check: rewrite clean, then plant each staleness fault.
        write(db, out)
        expect("--check passes after the faults are removed", check(db, out) == [])
        con.execute("INSERT INTO data_quality (flag_id, source_id, description, raised_by, raised_at) "
                    "VALUES ('DQ-2', 'survey', 'Late file', 'test', '2026-01-06T00:00:00+00:00')")
        con.commit()
        expect("--check fails when the database changed after the export", check(db, out) != [])
        write(db, out)
        p = out / "totals.csv"
        p.write_text(p.read_text().replace(",2,", ",9,", 1))
        expect("--check fails when an export file was edited by hand", check(db, out) != [])
        write(db, out)
        (out / "rows_per_source.csv").unlink()
        expect("--check fails when an export file is missing", check(db, out) != [])
        write(db, out)
        (out / "old_export.csv").write_text("a\n1\n")
        expect("--check fails on a leftover export file", check(db, out) != [])
        (out / "old_export.csv").unlink()
        expect("--check passes again once clean", check(db, out) == [])
        con.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    failed = [label for label, ok in results if not ok]
    if failed:
        print(f"REFUSING: self-test failed {len(failed)} of {len(results)}")
        return 1
    print(f"self-test passed: {len(results)} of {len(results)}")
    return 0


# ---------------------------------------------------------------- command line

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true", help="write the export")
    g.add_argument("--check", action="store_true", help="fail if the export is stale or differs")
    g.add_argument("--self-test", action="store_true", help="prove the refusals and checks fire")
    a = ap.parse_args(argv)

    if a.self_test:
        return self_test()
    if a.check:
        problems = check(DB, OUT)
        if problems:
            print(f"REFUSING: export check found {len(problems)} problem(s)")
            for what, fix in problems:
                print(f"  - {what}\n    Fix: {fix}")
            return 1
        print(f"export check passed: {len(EXPORTS)} file(s) match the database")
        return 0
    try:
        if a.write:
            built, meta = write(DB, OUT)
            print(f"export: wrote {len(built)} file(s) to exports/ ({meta['generated_at']})")
            for name, (_, n, _c, _t) in built.items():
                print(f"  {name}.csv: {n} row(s)")
            return 0
        built = build(DB)
    except Refusal as r:
        print(f"REFUSING: export found {len(r.problems)} problem(s); nothing written")
        for what, fix in r.problems:
            print(f"  - {what}\n    Fix: {fix}")
        return 1
    stale = check(DB, OUT)
    print(f"export (dry run): {len(built)} file(s) would be written. Nothing written.")
    for name, (data, n, columns, _t) in built.items():
        on_disk = OUT / f"{name}.csv"
        state = "unchanged" if on_disk.exists() and on_disk.read_bytes() == data else "would change"
        print(f"  {name}.csv: {n} row(s), {len(columns)} column(s), {state}")
    print("The export on disk is " + ("current." if not stale else "stale. Run python3 pipeline/manifest.py --check "
                                      "first; when it passes, --write refreshes it."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
