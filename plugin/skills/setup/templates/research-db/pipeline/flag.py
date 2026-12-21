#!/usr/bin/env python3
"""Log a data-quality flag found outside loading, list flags, and resolve them. Standard library only.

    python3 pipeline/flag.py add --source ID --severity high|medium|low --description "..."
                                 [--kind KIND] [--detail "which rows"] [--key KEY [--exclude]] [--file PATH]
                                 [--by INITIALS]
    python3 pipeline/flag.py amend DQ-n [--detail "..."] [--description "..."]
    python3 pipeline/flag.py list [--all] [--detail]
    python3 pipeline/flag.py resolve DQ-n --resolution "..." [--decision D-n] [--include] [--keep-row N]
    python3 pipeline/flag.py known DQ-n      for a check: pass while the flag covers the problem (below)
    python3 pipeline/flag.py known --file PATH [--key KEY] [--kind KIND]
                                             the same, for the flag logged on that file (and key); a case no
                                             flag logs is new, and fails
    python3 pipeline/flag.py --self-test     prove the refusals and the excluded count, in a scratch copy

ingest.py raises flags at load; this is for anything found later (in analysis, a review, a note). Every
change backs up the database first. A flag is never deleted: it is closed with a resolution.

The description is exported to the dashboard, so add refuses one that names a row number or a respondent
id; put which rows in --detail, and the key in --key (both stay in the database). --exclude leaves that
respondent out of respondent counts (a test entry found late); resolve --include puts them back.
A --key must be a key loaded for that source: a typo would otherwise exclude nobody while the flag says
someone was left out. --file ties the flag to one raw file (as raw_files lists it); flags ingest raises
already are. amend replaces a flag's detail or description; a new description faces the same refusals.

A check that finds a problem already logged passes by printing that flag (`known`):
  - while the flag is open: "known: DQ-n <description>";
  - once it is closed with a decision (--decision D-n), for good: "known: DQ-n resolved by D-n: <description>",
    as long as the flag's file is unchanged (a flag with no file relies on manifest.py --check for that);
    a changed or missing file makes the problem count again;
  - a flag closed without a decision was meant to be fixed, so the problem counts again.
`known --file PATH [--key KEY] [--kind KIND]` finds the flag for one case, so a check that loops over its
cases passes the ones already logged and fails only on a new one. checks/check.sh re-confirms every known:
line a check prints this way, so a check can't pass on a flag that no longer covers the problem.

A repeated key (the same respondent id twice in one file) counts once, from one row: the earliest, unless
a decision names another. Resolving its flag therefore needs --decision; --keep-row N counts row N of the
file (the row numbers are in list --detail) instead of the earliest. export.py refuses while one is open.
"""
import argparse
import csv
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ingest  # noqa: E402  (same folder: connect, backup, Refusal, next flag number)

SEVERITIES = ("high", "medium", "low")
ROW_NUMBER = re.compile(r"\b(?:rows?|lines?)\s+#?\d+", re.I)


def respondent_ids(con):
    return {r[0] for r in con.execute(
        "SELECT DISTINCT r.record_key FROM records r JOIN sources s ON s.source_id = r.source_id"
        " WHERE s.key_kind = 'respondent' AND r.record_key <> ''")}


def plain_text_problem(con, text):
    if ROW_NUMBER.search(text):
        return "names a row number"
    for rid in respondent_ids(con):
        if re.search(r"[A-Za-z]", rid) and re.search(r"(?<![A-Za-z0-9_-])" + re.escape(rid) + r"(?![A-Za-z0-9_-])", text):
            return "carries a respondent id"
    return None


def raw_file(con, given):
    """(file_id, path, sha256, source_id) for a raw file named as raw_files lists it, or as a path from here."""
    candidates = [given]
    p = Path(given)
    if p.is_absolute() or p.exists():
        candidates.append(ingest.rel(p.resolve()))
    candidates.append(ingest.target_path(given))
    for c in candidates:
        row = con.execute("SELECT file_id, path, sha256, source_id FROM raw_files WHERE path = ?", (c,)).fetchone()
        if row:
            return row
    return None


def cmd_add(a):
    con = ingest.connect()
    try:
        if not con.execute("SELECT 1 FROM sources WHERE source_id = ?", (a.source,)).fetchone():
            raise ingest.Refusal(f"source '{a.source}' isn't registered", "name a registered source (see the sources table)")
        why = plain_text_problem(con, a.description)
        if why:
            raise ingest.Refusal(f"the description {why}; it is exported to the dashboard",
                                 "describe the problem in plain words; put which rows in --detail and the id in --key")
        if a.exclude and not a.key:
            raise ingest.Refusal("--exclude needs --key (the respondent to leave out of counts)", "add --key")
        if a.key and not con.execute("SELECT 1 FROM records WHERE source_id = ? AND record_key = ? LIMIT 1",
                                     (a.source, a.key)).fetchone():
            raise ingest.Refusal(f"no rows of source '{a.source}' have the key given with --key",
                                 "check the key against the loaded data (it may be typed differently, or in another source)")
        file_id = None
        if a.file:
            found = raw_file(con, a.file)
            if not found or found[3] != a.source:
                raise ingest.Refusal(f"{a.file} isn't a file of source '{a.source}' in raw_files",
                                     "give the path as python3 pipeline/manifest.py --check or the raw_files table lists it")
            file_id = found[0]
        b = ingest.backup(con)
        n = ingest.next_flag_number(con)
        with con:
            con.execute(
                "INSERT INTO data_quality (flag_id, source_id, kind, severity, description, detail, record_key,"
                " file_id, excludes, raised_by, raised_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (f"DQ-{n}", a.source, a.kind, a.severity, a.description, a.detail, a.key, file_id,
                 1 if a.exclude else 0, a.by, ingest.now()))
    finally:
        con.close()
    print(f"flag: raised DQ-{n} ({a.severity}) on '{a.source}' (backup: {ingest.rel(b)})")
    return 0


def cmd_list(a):
    con = ingest.connect()
    try:
        where = "" if a.all else "WHERE status = 'open'"
        rows = con.execute(
            "SELECT flag_id, source_id, kind, severity, status, description, detail, excludes, resolution,"
            f" decision_id FROM data_quality {where} ORDER BY CAST(substr(flag_id, 4) AS INTEGER)").fetchall()
    finally:
        con.close()
    if not rows:
        print("flags: none" + ("" if a.all else " open"))
        return 0
    print(f"flags: {len(rows)}" + ("" if a.all else " open"))
    for fid, sid, kind, sev, status, desc, detail, excl, res, dec in rows:
        print(f"  {fid}  {status:<6} {sev:<6} {sid} · {kind}: {desc}")
        if a.detail and detail:
            print(f"        detail: {detail}")
        if excl:
            print("        left out of respondent counts")
        if status == "closed":
            print(f"        resolved: {res}" + (f" ({dec})" if dec else ""))
    return 0


def cmd_amend(a):
    """Replace a flag's detail (row-level, never exported) or its description (exported, so guarded)."""
    if a.detail is None and a.description is None:
        raise ingest.Refusal("nothing to amend", "give --detail, --description or both")
    con = ingest.connect()
    try:
        if not con.execute("SELECT 1 FROM data_quality WHERE flag_id = ?", (a.flag_id,)).fetchone():
            raise ingest.Refusal(f"{a.flag_id} doesn't exist", "python3 pipeline/flag.py list --all")
        if a.description is not None:
            why = plain_text_problem(con, a.description)
            if why:
                raise ingest.Refusal(f"the description {why}; it is exported to the dashboard",
                                     "describe the problem in plain words; put which rows in --detail")
        b = ingest.backup(con)
        with con:
            if a.detail is not None:
                con.execute("UPDATE data_quality SET detail = ? WHERE flag_id = ?", (a.detail, a.flag_id))
            if a.description is not None:
                con.execute("UPDATE data_quality SET description = ? WHERE flag_id = ?", (a.description, a.flag_id))
    finally:
        con.close()
    changed = " and ".join(x for x, v in (("detail", a.detail), ("description", a.description)) if v is not None)
    print(f"flag: amended the {changed} of {a.flag_id} (backup, with the old text: {ingest.rel(b)})")
    return 0


FLAG_COLUMNS = ("SELECT q.flag_id, q.status, q.description, q.resolution, q.decision_id, f.path, f.sha256"
                " FROM data_quality q LEFT JOIN raw_files f ON f.file_id = q.file_id")


def covers(row):
    """Whether a flag still covers the problem a check finds: (True, known line) or (False, why)."""
    flag_id, status, description, resolution, decision, path, digest = row
    if status == "open":
        return True, f"known: {flag_id} {description}"
    if not decision:
        return False, (f"{flag_id} was closed without a decision ({resolution}): the problem was meant to be fixed, "
                       "so finding it again counts")
    if path:
        f = ingest.ROOT / path
        if not f.is_file() or ingest.sha256(f) != digest:
            return False, (f"{flag_id} was resolved by {decision} for {path} as it was, and that file has changed or "
                           "gone since, so the problem counts again")
    return True, f"known: {flag_id} resolved by {decision}: {description}"


def cmd_known(a):
    """A check found a problem: pass (exit 0) while a flag covers it, fail when none does."""
    if not a.flag_id and not a.file:
        raise ingest.Refusal("known needs a flag id or --file", "python3 pipeline/flag.py known DQ-n, or known --file PATH")
    con = ingest.connect()
    try:
        if a.flag_id:
            rows = con.execute(FLAG_COLUMNS + " WHERE q.flag_id = ?", (a.flag_id,)).fetchall()
            if not rows:
                raise ingest.Refusal(f"{a.flag_id} doesn't exist, so the problem the check found isn't a logged one",
                                     "fix the problem, or log it: python3 pipeline/flag.py add ...")
        else:
            found = raw_file(con, a.file)
            sql, args = FLAG_COLUMNS + " WHERE f.path = ?", [found[1] if found else a.file]
            if a.key:
                sql, args = sql + " AND q.record_key = ?", args + [a.key]
            if a.kind:
                sql, args = sql + " AND q.kind = ?", args + [a.kind]
            rows = con.execute(sql + " ORDER BY q.status = 'open' DESC, CAST(substr(q.flag_id, 4) AS INTEGER) DESC",
                               args).fetchall()
            if not rows:
                what = " ".join(x for x in (a.kind, "in " + a.file, a.key and "for the key given") if x)
                raise ingest.Refusal(f"new case: no flag logs this problem ({what})",
                                     "fix it, or log it with python3 pipeline/flag.py add --source ... --file "
                                     f"{found[1] if found else a.file} ... (and --key), then run the check again")
    finally:
        con.close()
    reasons = []
    for row in rows:
        ok, text = covers(row)
        if ok:
            print(text)
            return 0
        reasons.append(text)
    raise ingest.Refusal("; ".join(reasons), "fix the problem the check names, or, if it is accepted again, "
                         "raise a new flag (and record the decision that accepts it)")


def cmd_resolve(a):
    con = ingest.connect()
    try:
        row = con.execute("SELECT status, kind, file_id, record_key FROM data_quality WHERE flag_id = ?",
                          (a.flag_id,)).fetchone()
        if not row:
            raise ingest.Refusal(f"{a.flag_id} doesn't exist", "python3 pipeline/flag.py list --all")
        status, kind, file_id, key = row
        if status == "closed":
            raise ingest.Refusal(f"{a.flag_id} is already closed", "raise a new flag if the problem came back")
        if kind == "repeated-key" and not a.decision:
            raise ingest.Refusal(f"{a.flag_id} is a repeated key: which row counts is a decision",
                                 "record it in the decisions table, then add --decision D-n (the earliest row counts), "
                                 "and --keep-row N to count row N instead")
        if a.keep_row is not None:
            if kind != "repeated-key" or file_id is None or not key:
                raise ingest.Refusal(f"--keep-row applies to a repeated-key flag raised at load; {a.flag_id} isn't one",
                                     "drop --keep-row")
            if not con.execute("SELECT 1 FROM records WHERE file_id = ? AND record_key = ? AND row_number = ? LIMIT 1",
                               (file_id, key, a.keep_row)).fetchone():
                raise ingest.Refusal(f"row {a.keep_row} of that file isn't one of the repeated rows {a.flag_id} is about",
                                     "pick a row from python3 pipeline/flag.py list --detail")
        why = plain_text_problem(con, a.resolution)
        if why:
            raise ingest.Refusal(f"the resolution {why}; it is exported to the dashboard", "reword it in plain words")
        no_decision = ingest.missing_decision(con, a.decision)
        if no_decision:
            raise no_decision
        b = ingest.backup(con)
        try:
            with con:
                con.execute(
                    "UPDATE data_quality SET status = 'closed', resolution = ?, decision_id = COALESCE(?, decision_id),"
                    " closed_at = ?, excludes = CASE WHEN ? THEN 0 ELSE excludes END WHERE flag_id = ?",
                    (a.resolution, a.decision, ingest.now(), 1 if a.include else 0, a.flag_id))
                if a.keep_row is not None:
                    con.execute("INSERT OR REPLACE INTO kept_rows (file_id, record_key, row_number, decision_id, added_at)"
                                " VALUES (?,?,?,?,?)", (file_id, key, a.keep_row, a.decision, ingest.now()))
        except sqlite3.IntegrityError as e:
            raise ingest.Refusal(f"the database refused the resolution ({e})",
                                 "a --decision must exist in the decisions table first")
    finally:
        con.close()
    extra = "; back in respondent counts" if a.include else ""
    if kind == "repeated-key":
        extra += f"; row {a.keep_row} counts" if a.keep_row is not None else "; the earliest row counts"
    print(f"flag: closed {a.flag_id}{extra} (backup: {ingest.rel(b)})")
    return 0


def self_test():
    """Copy the pipeline to a scratch folder, load invented data, and prove the refusals and the count."""
    here = Path(__file__).resolve().parent
    results = []

    def expect(label, ok):
        results.append((label, ok))
        print(f"  {'ok  ' if ok else 'FAIL'}  {label}")

    tmp = Path(tempfile.mkdtemp(prefix="flag-self-test-"))
    try:
        res = tmp / "research"
        (res / "pipeline").mkdir(parents=True)
        shutil.copy2(here.parent / "schema.sql", res / "schema.sql")
        for f in here.glob("*.py"):
            shutil.copy2(f, res / "pipeline" / f.name)

        def run(*args):
            p = subprocess.run([sys.executable, *args], cwd=res, capture_output=True, text=True)
            return p.returncode, p.stdout + p.stderr

        def excluded():
            run("pipeline/export.py", "--write")
            rows = list(csv.DictReader(open(res / "exports/rows_per_source.csv")))
            return next(r["respondents_excluded"] for r in rows if r["source_id"] == "survey")

        run("pipeline/ingest.py", "--init")
        run("pipeline/ingest.py", "--add-source", "survey", "--title", "Survey", "--kind", "survey",
            "--format", "csv", "--key-columns", "rid")
        (res / "raw/survey/w1.csv").write_text("rid,q1\nr001,5\nr002,6\ntest01,7\nr003,4\n")
        run("pipeline/ingest.py", "--write")
        expect("one test row is left out of counts", excluded() == "1")
        code, out = run("pipeline/flag.py", "add", "--source", "survey", "--severity", "low", "--kind", "test-row",
                        "--description", "A staff entry", "--key", "r999", "--exclude")
        expect("add refuses a --key that no row of the source has", code == 1 and "no rows" in out)
        code, _ = run("pipeline/flag.py", "add", "--source", "survey", "--severity", "low", "--kind", "test-row",
                      "--description", "A staff entry", "--key", "r002", "--exclude")
        expect("add accepts a key the source has", code == 0)
        run("pipeline/flag.py", "add", "--source", "survey", "--severity", "low", "--description",
            "The same staff entry, noticed again", "--key", "r002", "--exclude")
        expect("two flags on one person count as one person left out", excluded() == "2")
        con = sqlite3.connect(res / "research.db")
        with con:  # a flag whose key has no rows (its file superseded, or written by hand)
            con.execute("INSERT INTO data_quality (flag_id, source_id, description, record_key, excludes, raised_by,"
                        " raised_at) VALUES ('DQ-90', 'survey', 'An entry no longer loaded', 'gone9', 1, 'test', 'x')")
        con.close()
        expect("a flag whose key has no rows doesn't count as a person left out", excluded() == "2")
        code, out = run("pipeline/flag.py", "add", "--source", "survey", "--severity", "high", "--description",
                        "row 3 looks pasted")
        expect("add refuses a description that names a row", code == 1)
        code, out = run("pipeline/flag.py", "add", "--source", "survey", "--severity", "low", "--description",
                        "Looks pasted", "--file", "raw/survey/nope.csv")
        expect("add refuses a --file that isn't a loaded file of the source", code == 1 and "isn't a file" in out)
        code, out = run("pipeline/flag.py", "amend", "DQ-2", "--description", "Noticed again in row 4")
        expect("amend refuses a description that names a row", code == 1 and "row number" in out)
        code, out = run("pipeline/flag.py", "amend", "DQ-2", "--description", "Noticed again by r002")
        expect("amend refuses a description that carries a respondent id", code == 1 and "respondent id" in out)
        code, out = run("pipeline/flag.py", "amend", "DQ-2")
        expect("amend refuses when there is nothing to change", code == 1)
        code, out = run("pipeline/flag.py", "amend", "DQ-2", "--detail", "rows 2 and 4 of w1.csv")
        con = sqlite3.connect(res / "research.db")
        detail = con.execute("SELECT detail FROM data_quality WHERE flag_id = 'DQ-2'").fetchone()[0]
        con.close()
        expect("amend --detail keeps row numbers in the detail, which is never exported",
               code == 0 and detail == "rows 2 and 4 of w1.csv")
        code, _ = run("pipeline/flag.py", "resolve", "DQ-1", "--resolution", "A real customer after all", "--include")
        expect("resolve --include puts the person back", code == 0 and excluded() == "1")
        run("pipeline/flag.py", "resolve", "DQ-2", "--resolution", "Staff entry", "--include")
        expect("a person stays out while another flag still excludes them", excluded() == "1")
        code, out = run("pipeline/flag.py", "known", "DQ-2")
        expect("known fails on a flag closed without a decision (it was meant to be fixed)",
               code == 1 and "without a decision" in out)

        # A respondent who sent the form twice, the second time with a different answer.
        (res / "raw/survey/w2.csv").write_text("rid,q1\nr010,5\nr011,6\nr011,Sorry if this sent twice\n")
        run("pipeline/ingest.py", "--write")
        con = sqlite3.connect(res / "research.db")

        def answers(key):
            return [v for (v,) in con.execute("SELECT value FROM respondent_records WHERE record_key = ? AND field = 'q1'",
                                              (key,))]
        dq = con.execute("SELECT flag_id FROM data_quality WHERE kind = 'repeated-key'").fetchone()[0]
        expect("a repeated respondent keeps one row, the earliest, in respondent_records", answers("r011") == ["6"])
        expect("so answers are counted once per person",
               con.execute("SELECT COUNT(*) FROM respondent_records WHERE field = 'q1' AND source_id = 'survey'"
                           " AND file_id = (SELECT file_id FROM raw_files WHERE path = 'raw/survey/w2.csv')").fetchone()
               == (2,))
        code, out = run("pipeline/export.py", "--write")
        expect("the export refuses while the repeated key is open", code == 1 and "repeated key" in out)
        code, out = run("pipeline/flag.py", "known", dq)
        expect("known passes while the flag is open, printing 'known: DQ-n' and its description",
               code == 0 and out.startswith(f"known: {dq} "))
        code, out = run("pipeline/flag.py", "resolve", dq, "--resolution", "Earliest counts")
        expect("resolving a repeated key without a decision is refused", code == 1 and "decision" in out)
        code, out = run("pipeline/flag.py", "resolve", dq, "--resolution", "Earliest counts", "--decision", "D-1")
        expect("resolving with a decision not yet recorded names the decision, not a FOREIGN KEY error",
               code == 1 and "decision D-1 isn't in the decisions table" in out and "FOREIGN" not in out)
        with con:
            con.execute("INSERT INTO decisions (decision_id, decided_at, decided_by, decision) VALUES"
                        " ('D-1', 'x', 'test', 'The second submission counts')")
        code, out = run("pipeline/flag.py", "resolve", dq, "--resolution", "Second submission counts", "--decision", "D-1",
                        "--keep-row", "3")
        expect("with a decision, --keep-row names the row that counts", code == 0 and answers("r011") == ["Sorry if this sent twice"])
        code, _ = run("pipeline/export.py", "--write")
        expect("and the export writes again", code == 0)
        code, out = run("pipeline/flag.py", "known", dq)
        expect("a flag resolved by a decision stays known for good: 'known: DQ-n resolved by D-n'",
               code == 0 and out.startswith(f"known: {dq} resolved by D-1"))
        code, out = run("pipeline/flag.py", "known", "--file", "raw/survey/w2.csv", "--key", "r011",
                        "--kind", "repeated-key")
        expect("known --file finds the flag for that case", code == 0 and out.startswith(f"known: {dq} resolved by D-1"))
        code, out = run("pipeline/flag.py", "known", "--file", "raw/survey/w2.csv", "--key", "r010",
                        "--kind", "repeated-key")
        expect("known --file fails on a new case no flag logs", code == 1 and "new case" in out)
        w2 = res / "raw/survey/w2.csv"
        kept = w2.read_bytes()
        w2.write_bytes(kept + b"r012,3\n")   # planted: the raw file the decision was made on changes
        code, out = run("pipeline/flag.py", "known", dq)
        expect("a decision stops covering the problem once its file changes", code == 1 and "changed" in out)
        w2.write_bytes(kept)
        code, out = run("pipeline/flag.py", "known", dq)
        expect("and covers it again once the file is back as it was", code == 0)
        con.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    failed = [label for label, ok in results if not ok]
    if failed:
        print(f"REFUSING: self-test failed {len(failed)} of {len(results)}")
        return 1
    print(f"self-test passed: {len(results)} of {len(results)}")
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--self-test"]:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add", help="raise a flag")
    p.add_argument("--source", required=True)
    p.add_argument("--severity", choices=SEVERITIES, required=True)
    p.add_argument("--description", required=True, help="plain words; exported; no row number or respondent id")
    p.add_argument("--kind", default="other", help="e.g. repeated-key, test-row, coding, other")
    p.add_argument("--detail", help="which rows or files; kept in the database, never exported")
    p.add_argument("--key", help="the record key the flag is about; never exported")
    p.add_argument("--exclude", action="store_true", help="leave --key out of respondent counts")
    p.add_argument("--file", help="the raw file it is about, as raw_files lists it; never exported")
    p.add_argument("--by", default="claude", help="who raised it: 'claude' or the person's initials")
    p = sub.add_parser("amend", help="replace a flag's detail or description")
    p.add_argument("flag_id")
    p.add_argument("--detail", help="which rows or files; kept in the database, never exported")
    p.add_argument("--description", help="plain words; exported; no row number or respondent id")
    p = sub.add_parser("list", help="list open flags")
    p.add_argument("--all", action="store_true", help="closed flags too")
    p.add_argument("--detail", action="store_true", help="show the row-level detail (for Claude, never for a page)")
    p = sub.add_parser("known", help="for a check: pass while a flag covers the problem, fail on a new case")
    p.add_argument("flag_id", nargs="?")
    p.add_argument("--file", help="find the flag logged on this raw file")
    p.add_argument("--key", help="with --file: the record key the case is about")
    p.add_argument("--kind", help="with --file: the kind of problem (repeated-key, test-row, ...)")
    p = sub.add_parser("resolve", help="close a flag with a resolution")
    p.add_argument("flag_id")
    p.add_argument("--resolution", required=True)
    p.add_argument("--decision", help="the D-n decision behind it")
    p.add_argument("--include", action="store_true", help="put an excluded respondent back in counts")
    p.add_argument("--keep-row", type=int, help="for a repeated key: count this row of the file, not the earliest")
    a = ap.parse_args(argv)
    try:
        return {"add": cmd_add, "amend": cmd_amend, "list": cmd_list, "known": cmd_known,
                "resolve": cmd_resolve}[a.cmd](a)
    except ingest.Refusal as r:
        print(f"REFUSING: {r.problem}\n  Fix: {r.fix}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
