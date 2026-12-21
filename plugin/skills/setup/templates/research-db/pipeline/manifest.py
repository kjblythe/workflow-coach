#!/usr/bin/env python3
"""Checksums of every raw file and row counts of every table, kept in MANIFEST.json.

    python3 pipeline/manifest.py              show the manifest as it would be written now; change nothing
    python3 pipeline/manifest.py --write      write MANIFEST.json (ingest.py --write does this for you)
    python3 pipeline/manifest.py --check      fail if raw files or the database moved away from MANIFEST.json
    python3 pipeline/manifest.py --self-test  prove the check's failures fire, in a scratch copy

Raw files are every file in raw/ and in each source's own folder (a source registered with --path, such
as a pulls/ folder the project already had). The walk follows linked folders (symlinks) into what they
point to, and ingest.py uses this same walk, so the manifest sees exactly the files ingest loads.

--check fails (exit 1) when:
  * a raw file changed, vanished, or arrived without being loaded (run ingest);
  * a file the database loaded no longer matches its checksum, or the walk can't see it at all (a folder
    the walk doesn't enter would otherwise pass with nothing checked);
  * the walk sees no files, or the manifest lists none, while the database has loaded files;
  * the loaded tables (sources, raw_files, records, ingest_runs) hold a different number of rows
    than when the manifest was written: someone changed them outside ingest.py;
  * a loaded file's data in the database changed outside the scripts: a hash of its records (key, field,
    value, sorted), recomputed now, differs from the one ingest.py stored when it loaded the file. A value
    changed by hand (9 to 10, say) fails here, naming the file. Neither manifest.py --write nor
    export.py --write clears it, since the stored hash comes from ingest, not from the database as it is.
Curated tables (codes, results, flags, decisions...) are counted for the record but never fail the
check; they are meant to change between ingests.

Python 3 standard library only.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LOADED_TABLES = ("sources", "raw_files", "records", "ingest_runs")
# The fix for a raw file that changed or vanished. backups/ holds copies of the database, never raw
# files, so the original comes from where it came from, or from the user. MANIFEST.json (and raw_files)
# hold its checksum, so the copy put back can be confirmed as the original.
REFETCH = ("put the original {path} back: fetch it again from where it came from (the export or email), "
           "or ask the user for it; backups/ holds database copies only")
# The fix for loaded data changed in the database by hand. Neither manifest.py --write nor export.py
# --write clears it: the hash it is checked against was stored by ingest.py, from the raw file.
CHANGED_IN_DB = ("loaded data changes only through ingest.py. Find out what changed it (compare with the "
                 "latest copy in backups/); to undo it, put back the backup from before the change, or rebuild "
                 "the database from raw/ with ingest.py. A correction is a new raw file, loaded with --supersede")
CURATED_TABLES = ("supersedes", "set_aside", "cumulative_sources", "key_repeat_ok", "column_map", "kept_rows", "codes",
                  "coded_segments", "bases", "results", "means", "filters", "data_quality", "decisions", "definitions")


def paths(root=None):
    root = Path(root or ROOT)
    return root, root / "research.db", root / "raw", root / "MANIFEST.json"


def connect_ro(db):
    """Open the database read-only. The path goes in as a file: URI, escaped, so a folder named with '#', '?'
    or a space ("Survey #2 Q3") opens the right file instead of a cut-off path beside it. abspath, not
    resolve: on Windows resolve turns a mapped drive (Z:) into a \\\\server path, a URI SQLite won't open."""
    return sqlite3.connect(Path(os.path.abspath(str(db))).as_uri() + "?mode=ro", uri=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(path, root=None):
    """A path relative to the research folder, as stored in raw_files ('raw/survey/w1.csv', '../pulls/x.csv')."""
    return Path(os.path.relpath(os.path.normpath(str(path)), str(root or ROOT))).as_posix()


def skip_name(name):
    """Hidden files, files or folders starting with "_", and READMEs are never data."""
    return name.startswith(".") or name.startswith("_") or name.lower().startswith("readme")


def walk(folder):
    """Every data file under folder, following linked folders, never the same real folder twice.

    Returns paths as reached (through the link, not resolved), sorted. ingest.py and manifest.py both
    use this, so they always see the same files.
    """
    folder = Path(folder)
    if not folder.is_dir():
        return []
    out, seen = [], set()
    for here, dirs, files in os.walk(folder, followlinks=True):
        real = os.path.realpath(here)
        if real in seen:
            dirs[:] = []
            continue
        seen.add(real)
        dirs[:] = sorted(d for d in dirs if not skip_name(d))
        for f in sorted(files):
            p = Path(here) / f
            if not skip_name(f) and p.is_file():
                out.append(p)
    return sorted(out)


def source_folders(con, root=None):
    """[(source_id, folder)] for every registered source: its --path, or raw/<source_id>/."""
    root, _db, raw, _m = paths(root)
    cols = {r[1] for r in con.execute("PRAGMA table_info(sources)")}
    sql = "SELECT source_id, path FROM sources" if "path" in cols else "SELECT source_id, NULL FROM sources"
    return [(sid, Path(os.path.normpath(str(root / p))) if p else raw / sid)
            for sid, p in con.execute(sql + " ORDER BY source_id")]


def raw_files(con, root=None):
    """{relative path: {sha256, bytes}} for every file in raw/ and in every source's folder."""
    root, _db, raw, _m = paths(root)
    folders = [raw] + [f for _sid, f in source_folders(con, root)]
    out = {}
    for folder in folders:
        for p in walk(folder):
            out.setdefault(rel(p, root), {"sha256": sha256(p), "bytes": p.stat().st_size})
    return out


def run_notes(con):
    """{path: note} for files loaded in a run that carries a note (why a file was fetched again, say)."""
    try:
        return {p: n for p, n in con.execute(
            "SELECT f.path, i.note FROM raw_files f JOIN ingest_runs i ON i.run_id = f.run_id"
            " WHERE i.note IS NOT NULL AND i.note <> ''")}
    except sqlite3.Error:
        return {}


def supersede_pairs(con):
    """[(old_path, new_path, decision_id)] from the supersedes table, or [] before it exists."""
    try:
        return list(con.execute("SELECT old_path, new_path, decision_id FROM supersedes ORDER BY old_path"))
    except sqlite3.Error:
        return []


def set_aside_paths(con):
    """[(path, decision_id)] from the set_aside table (copies of an earlier pull), or [] before it exists."""
    try:
        return list(con.execute("SELECT path, decision_id FROM set_aside ORDER BY path"))
    except sqlite3.Error:
        return []


EMPTY_CONTENT = hashlib.sha256(b"").hexdigest()  # a file that loaded no records (kept, or superseded)


def content_hashes(con, file_ids=None):
    """{file_id: hash of the file's records}: sha256 over its (record_key, field, value) rows, sorted.

    ingest.py stores this in raw_files.content_sha256 when it loads a file; --check recomputes it from
    records, so a value changed in the database outside the scripts shows, naming the file.
    """
    ids = [r[0] for r in con.execute("SELECT file_id FROM raw_files")] if file_ids is None else list(file_ids)
    hashes = {i: hashlib.sha256() for i in ids}
    if ids:
        marks = ",".join("?" * len(ids))
        for fid, key, field, value in con.execute(
                f"SELECT file_id, record_key, field, value FROM records WHERE file_id IN ({marks})"
                " ORDER BY file_id, record_key, field, value", ids):
            hashes[fid].update((json.dumps([key, field, value]) + "\n").encode("utf-8"))
    return {i: h.hexdigest() for i, h in hashes.items()}


def source_fingerprint(con, source_id):
    """One hash of everything a source has loaded: each counted file's path and content hash, in order.

    An analysis stores it with its results (results.data_seen); its --check compares it with the data now,
    so a pull loaded after the analysis ran fails the check whatever the clock says.
    """
    h = hashlib.sha256()
    for path, content in con.execute("SELECT path, content_sha256 FROM raw_files WHERE source_id = ? ORDER BY path",
                                     (source_id,)):
        h.update(f"{path}\t{content}\n".encode("utf-8"))
    return h.hexdigest()


def has_content_column(con):
    return "content_sha256" in {r[1] for r in con.execute("PRAGMA table_info(raw_files)")}


def table_counts(con):
    counts = {}
    for t in LOADED_TABLES + CURATED_TABLES:
        try:
            counts[t] = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        except sqlite3.Error:
            counts[t] = None
    return counts


def build(root=None):
    root, db, _raw, _m = paths(root)
    if not db.exists():
        return None
    con = connect_ro(db)
    try:
        counts = table_counts(con)
        files = raw_files(con, root)
        for path, note in run_notes(con).items():
            if path in files:
                files[path]["note"] = note
        for old, new, decision in supersede_pairs(con):
            if old in files:
                files[old]["superseded_by"] = f"{new} ({decision})"
            if new in files:
                files[new]["supersedes"] = f"{old} ({decision})"
        for path, decision in set_aside_paths(con):
            if path in files:
                files[path]["set_aside"] = f"a copy of an earlier pull; doesn't count ({decision})"
        loaded = [r[0] for r in con.execute("SELECT path FROM raw_files")]
        if has_content_column(con):  # copied as ingest stored it, never recomputed here
            for path, content in con.execute("SELECT path, content_sha256 FROM raw_files"):
                if path in files and content:
                    files[path]["content_sha256"] = content
    finally:
        con.close()
    return {
        "written_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "raw": files,
        "tables": counts,
        "_unseen": sorted(set(loaded) - set(files)),
    }


def write_manifest(quiet=False, root=None):
    root, _db, _raw, manifest = paths(root)
    m = build(root)
    if m is None:
        print("REFUSING: research.db doesn't exist\n  Fix: python3 pipeline/ingest.py --init")
        return 1
    unseen = m.pop("_unseen")
    if unseen:  # never write a manifest that can't see what the database loaded
        print(f"REFUSING: the walk can't see {len(unseen)} file(s) the database loaded, first {unseen[0]}; "
              "MANIFEST.json not written\n  Fix: put the file back where it was loaded from, or fix the "
              "source's folder (a broken link, a moved --path)")
        return 1
    manifest.write_text(json.dumps(m, indent=2, sort_keys=True) + "\n")
    if not quiet:
        print(f"manifest: wrote MANIFEST.json ({len(m['raw'])} raw file(s), {m['tables'].get('records')} record(s))")
    return 0


def check(root=None):
    root, db, _raw, manifest = paths(root)
    problems = []  # (what broke, fix)
    if not db.exists():
        problems.append(("research.db doesn't exist", "python3 pipeline/ingest.py --init"))
    if not manifest.exists():
        problems.append(("MANIFEST.json doesn't exist", "python3 pipeline/manifest.py --write"))
    if problems:
        return report(problems)
    try:
        saved = json.loads(manifest.read_text())
    except ValueError:
        return report([("MANIFEST.json isn't valid JSON", "python3 pipeline/manifest.py --write")])

    con = connect_ro(db)
    try:
        now_raw = raw_files(con, root)
        loaded = list(con.execute("SELECT path, sha256 FROM raw_files ORDER BY path"))
        counts = table_counts(con)
        content = None  # [(path, stored at ingest, recomputed now)]
        if has_content_column(con):
            now_content = content_hashes(con)
            content = [(p, stored, now_content[fid]) for fid, p, stored in
                       con.execute("SELECT file_id, path, content_sha256 FROM raw_files ORDER BY path")]
    finally:
        con.close()
    then_raw = saved.get("raw", {})

    # A check that sees nothing proves nothing: zero files where the database loaded some is a failure.
    if loaded and not now_raw:
        problems.append((f"the walk sees 0 raw files, but the database loaded {len(loaded)}; nothing could be checked",
                         "find where the files went (a broken link, a moved or renamed source folder) and put them back"))
    if loaded and not then_raw:
        problems.append((f"MANIFEST.json lists 0 raw files, but the database loaded {len(loaded)}; it was written blind",
                         "fix what hides the files, then python3 pipeline/manifest.py --write"))

    for path, meta in sorted(then_raw.items()):
        if path not in now_raw:
            problems.append((f"{path} vanished from the inbox", f"{REFETCH.format(path=path)}; raw files are never removed"))
        elif now_raw[path]["sha256"] != meta["sha256"]:
            problems.append((f"{path} changed since the manifest was written",
                             f"{REFETCH.format(path=path)}; a new version goes in as a new file next to it"))
    for path in sorted(set(now_raw) - set(then_raw)):
        problems.append((f"{path} arrived but isn't loaded", "python3 pipeline/ingest.py --write"))

    for path, digest in loaded:
        if path not in now_raw:
            if path in then_raw:
                continue  # already reported as vanished
            problems.append((f"{path} was loaded, but the walk can't see it (missing, or in a folder it doesn't enter)",
                             REFETCH.format(path=path)))
        elif now_raw[path]["sha256"] != digest:
            problems.append((f"{path} no longer matches the copy the database loaded", REFETCH.format(path=path)))
    # The loaded data itself: what each file put in the database, against the hash ingest stored.
    if content is None:
        problems.append(("the database records no content hash for loaded files (it was made from an older "
                         "schema.sql), so data changed in it outside the scripts can't be seen",
                         "rebuild it with the current schema.sql: move research.db to backups/, then "
                         "python3 pipeline/ingest.py --init, register the sources again and --write"))
    else:
        for path, stored, now in content:
            kept = then_raw.get(path, {}).get("content_sha256")
            if stored is None:
                problems.append((f"{path} has no content hash in the database, so a change to its data can't be seen",
                                 CHANGED_IN_DB))
            elif now != stored or (kept and kept != stored):
                problems.append((f"{path}: its data in the database changed outside the scripts (the records it loaded no "
                                 "longer match what ingest stored when it loaded them)", CHANGED_IN_DB))
    for t in LOADED_TABLES:
        was, now = saved.get("tables", {}).get(t), counts.get(t)
        if was != now:
            problems.append((f"table {t} has {now} row(s); the manifest says {was}. Loaded data changed outside ingest.py",
                             "find out what changed it; if the change is right, python3 pipeline/manifest.py --write"))
    if problems:
        return report(problems)
    print(f"manifest check passed: {len(now_raw)} raw file(s) unchanged, {len(loaded)} loaded file(s) seen, loaded tables match")
    return 0


def report(problems):
    print(f"REFUSING: manifest check found {len(problems)} problem(s)")
    for what, fix in problems:
        print(f"  - {what}\n    Fix: {fix}")
    return 1


# ---------------------------------------------------------------- self-test

def self_test():
    """Copy the pipeline to a scratch folder, load invented files, and prove each failure fires."""
    here = Path(__file__).resolve().parent
    results = []

    def expect(label, ok):
        results.append((label, ok))
        print(f"  {'ok  ' if ok else 'FAIL'}  {label}")

    tmp = Path(tempfile.mkdtemp(prefix="manifest-self-test-"))
    # A project folder named the way people name them: '#', a space and (where the system allows it) '?'.
    odd = "Survey #2 Q3?" if os.name != "nt" else "Survey #2 Q3"
    try:
        proj = tmp / odd
        res = proj / "research"
        (res / "pipeline").mkdir(parents=True)
        shutil.copy2(here.parent / "schema.sql", res / "schema.sql")
        for f in here.glob("*.py"):
            shutil.copy2(f, res / "pipeline" / f.name)
        pulls = proj / "pulls"            # a folder where data already arrives, outside raw/
        linked = tmp / "elsewhere"        # a folder raw/linked/ points to
        pulls.mkdir()
        linked.mkdir()
        (pulls / "pull_2026-04-06.csv").write_text("week,region,sessions\nW14,north,40\nW14,south,35\n")
        (linked / "w1.csv").write_text("rid,q1\nr001,5\nr002,6\n")

        def run(*args):
            p = subprocess.run([sys.executable, *args], cwd=res, capture_output=True, text=True)
            return p.returncode, p.stdout + p.stderr

        def checks():
            return run("pipeline/manifest.py", "--check")[0]

        run("pipeline/ingest.py", "--init")
        run("pipeline/ingest.py", "--add-source", "pulls", "--title", "Weekly pulls", "--kind", "usage",
            "--format", "csv", "--key-kind", "row", "--key-columns", "week,region", "--path", "../pulls")
        expect("--init and a source registered with --path make no raw/ folder", not (res / "raw").exists())
        run("pipeline/ingest.py", "--add-source", "linked", "--title", "Linked survey", "--kind", "survey",
            "--format", "csv", "--key-columns", "rid")
        (res / "raw" / "linked").rmdir()
        (res / "raw" / "linked").symlink_to(linked, target_is_directory=True)
        code, out = run("pipeline/ingest.py", "--write")
        expect("ingest loads a --path folder and a linked folder", code == 0 and "loaded 2 file(s)" in out)
        saved = json.loads((res / "MANIFEST.json").read_text())
        expect("the manifest lists both files, through the link and the --path",
               sorted(saved["raw"]) == ["../pulls/pull_2026-04-06.csv", "raw/linked/w1.csv"])
        expect("--check passes on the clean load", checks() == 0)

        original = (linked / "w1.csv").read_text()
        (linked / "w1.csv").write_text(original.replace("r002,6", "r002,7"))
        expect("--check fails when a file in a linked folder is edited", checks() == 1)
        (linked / "w1.csv").write_text(original)
        (linked / "w2.csv").write_text("rid,q1\nr003,4\n")
        expect("--check fails when a file arrives in a linked folder unloaded", checks() == 1)
        (linked / "w2.csv").unlink()
        p = pulls / "pull_2026-04-06.csv"
        before = p.read_text()
        p.write_text(before.replace(",40", ",41"))
        expect("--check fails when a file in a --path folder is edited", checks() == 1)
        p.write_text(before)
        expect("--check passes again once the files are back", checks() == 0)

        # The walk sees nothing while the database has loaded files: the link replaced by an empty folder.
        (res / "raw" / "linked").unlink()
        (res / "raw" / "linked").mkdir()
        hidden = pulls.rename(proj / "_pulls_moved")
        code, out = run("pipeline/manifest.py", "--check")
        expect("--check fails when it sees 0 files and the database has loaded files",
               code == 1 and "sees 0 raw files" in out)
        # A manifest written blind (0 files) must not pass either.
        m = json.loads((res / "MANIFEST.json").read_text())
        m["raw"] = {}
        (res / "MANIFEST.json").write_text(json.dumps(m))
        code, out = run("pipeline/manifest.py", "--check")
        expect("--check fails on a manifest that lists 0 files while the database has loaded files",
               code == 1 and "written blind" in out)
        code, _ = run("pipeline/manifest.py", "--write")
        expect("--write refuses to write a manifest that can't see what the database loaded", code == 1)
        hidden.rename(pulls)
        (res / "raw" / "linked").rmdir()
        (res / "raw" / "linked").symlink_to(linked, target_is_directory=True)
        run("pipeline/manifest.py", "--write")
        expect("--check passes once the folders are back", checks() == 0)

        # Loaded data changed in the database by hand (one value, 40 to 41): row counts stay the same.
        def db(sql):
            con = sqlite3.connect(res / "research.db")
            with con:
                con.execute(sql)
            con.close()
        db("UPDATE records SET value = '41' WHERE field = 'sessions' AND value = '40'")
        code, out = run("pipeline/manifest.py", "--check")
        expect("--check fails on a value changed in the database, naming the file and saying it changed outside "
               "the scripts", code == 1 and "../pulls/pull_2026-04-06.csv" in out and "outside the scripts" in out)
        run("pipeline/manifest.py", "--write")
        expect("manifest.py --write doesn't clear it", checks() == 1)
        (pulls / "pull_2026-04-13.csv").write_text("week,region,sessions\nW15,north,38\n")
        run("pipeline/ingest.py", "--write")
        expect("a later ingest doesn't clear it either", checks() == 1)
        db("UPDATE records SET value = '40' WHERE field = 'sessions' AND value = '41'")
        expect("--check passes once the value is put back, and the later pull loaded normally", checks() == 0)
        (pulls / "pull_2026-04-20.csv").write_text("week,region,sessions\nW16,north,36\n")
        code, _ = run("pipeline/ingest.py", "--write")
        expect("a normal ingest of a new pull leaves --check passing", code == 0 and checks() == 0)
        expect("in a project folder named with '#', every step left nothing outside it (no stray empty file)",
               sorted(os.listdir(tmp)) == sorted([odd, "elsewhere"]))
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
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true", help="write MANIFEST.json")
    g.add_argument("--check", action="store_true", help="fail if raw files or the loaded tables moved away from MANIFEST.json")
    g.add_argument("--self-test", action="store_true", help="prove the check's failures fire, in a scratch copy")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.check:
        return check()
    if a.write:
        return write_manifest()
    m = build()
    if m is None:
        print("REFUSING: research.db doesn't exist\n  Fix: python3 pipeline/ingest.py --init")
        return 1
    unseen = m.pop("_unseen")
    print(f"manifest (dry run): {len(m['raw'])} raw file(s)" + (f"; {len(unseen)} loaded file(s) not seen" if unseen else ""))
    for t, n in m["tables"].items():
        print(f"  {t}: {n}")
    print("Run with --write to save it as MANIFEST.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
