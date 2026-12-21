#!/usr/bin/env python3
"""Load new raw files into the research database. Python 3 standard library only.

    python3 pipeline/ingest.py --init                 create research.db from schema.sql (refuses if it exists);
                                                      raw/ is made when a source is registered without --path
    python3 pipeline/ingest.py --add-source ID --title "..." --kind survey --format csv --key-columns COL
                                                      register a source; its files go in raw/ID/ (the inbox),
                                                      made here (or in --path, where nothing is made)
        --key-kind respondent (the default for csv): one row per person; --key-columns names the one id column.
        --key-kind row: rows keyed by labels, not people (--key-columns week,region).
        --format text must say how it finds people, or it is refused:
            --person-marker REGEX   several people per file (weekly interview notes): each entry starts on a
                                    line REGEX matches, and its one group is the person's id ('^## (r\\d+)')
            --one-person-per-file   each file is one person, named by their id (r014.txt)
            --key-kind row          the files hold no people (documents); each file is its own key
        --format files: material that isn't data (a questionnaire, a brief); kept and checksummed, not loaded.
        --path FOLDER: the project already has a folder where this data arrives (../pulls, say); read it
                       there instead of raw/ID/. Nothing is moved or linked.
    python3 pipeline/ingest.py --map-column ID OLD NEW [--decision D-n]
                                                      load column OLD of source ID as NEW from now on
                                                      (OLD = NEW accepts a new column on purpose)
    python3 pipeline/ingest.py --supersede OLD_PATH NEW_PATH --decision D-n
                                                      NEW_PATH counts and OLD_PATH doesn't (a file fetched
                                                      again); the next --write loads only NEW_PATH
    python3 pipeline/ingest.py --set-aside PATH --decision D-n
                                                      PATH doesn't count and replaces nothing (a copy of an
                                                      earlier pull saved under another name); kept, not loaded
    python3 pipeline/ingest.py --people ID            how many people source ID holds (test entries out,
                                                      repeats once); refuses for a source with no person key
    python3 pipeline/ingest.py --repeat-keys-ok ID --decision D-n
                                                      source ID's keys rightly recur across files (waves)
    python3 pipeline/ingest.py --cumulative ID --decision D-n
                                                      source ID is exported cumulatively: each new pull
                                                      supersedes the previous one on its own
    python3 pipeline/ingest.py                        dry run: say what would be loaded, change nothing
    python3 pipeline/ingest.py --write [--note "..."] load it (backs up the database first); the note says
                                                      why, when it matters, and MANIFEST.json shows it
    python3 pipeline/ingest.py --self-test            prove the loading rules, in a scratch copy

How it reads raw files:
  * raw/<source_id>/ holds one source's files, or the folder its --path names. Linked folders (symlinks)
    are followed, with the same walk manifest.py uses. A folder in raw/ with no registered source is refused.
  * format csv:   each .csv file is one pull; one record per row per column, keyed by the key columns.
                  Column names pass through the source's column map first.
  * format text:  each .txt or .md file. With a person marker, each entry (from a line the marker matches
                  to the next) is one passage keyed by the person's id, so one file holds many people and
                  a person in several files is one person; text before the first entry isn't anyone's and
                  isn't loaded. One person per file: the whole file, keyed by its name (r01.txt; name files
                  by id, never by a person). No people (--key-kind row): the whole file, keyed by its path.
  * format files: any file; checksummed and listed in raw_files, never loaded into records.
  * Files starting with "." or "_" and README files are ignored.

What makes it refuse (exit 1, nothing written):
  * research.db is missing (run --init), or schema.sql is missing.
  * a csv or text file isn't saved as UTF-8 (Excel's plain "CSV" on Windows, or Unicode text), holds NUL
    bytes, or the csv reader can't parse it, such as a quote mark that opens a cell and never closes (every
    row after it would vanish into that cell). Nothing is guessed at: the fix is a good copy in its place.
  * a CSV separates its columns with semicolons or tabs (it would load as one column).
  * --decision names a decision that isn't in the decisions table (the refusal names it).
  * a file it already loaded has changed or vanished. Raw files are never edited: add a new file instead.
  * a CSV has no data rows, a duplicate header (after the column map), or lacks one of its key columns.
  * a CSV has a column that earlier files of its source didn't have and the column map doesn't name:
    a renamed column would otherwise load as a second measure. Map it (--map-column), then load again.
  * a CSV shares keys with another file of its source (a .v2 fetched again beside the original): the
    same rows would count twice. Record which file counts (--supersede, citing a decision), or, when the
    keys rightly recur (the same people in every wave), --repeat-keys-ok. For a cumulative source
    (--cumulative), each new pull supersedes the previous one by file name order, recorded with the
    source's decision; a pull that sorts before the latest loaded one is refused. A superseded file stays in the
    inbox and in the manifest, checksummed, with no records loaded; if it was loaded, they are taken out.
  * a csv or text file holds the same rows as an earlier pull of its source under a different name (the
    same file, or the same content in other bytes): a copy saved under the wrong name, not a newer version.
    The refusal names both files. The fix is not --supersede (the earlier pull is right): set the copy aside
    with a decision (--set-aside), and fetch the real pull again, as a new file beside it.
  * a text file with a person marker has no entry the marker finds: it would load no one.

What it flags (a DQ-n row in data_quality, loaded anyway): a repeated or blank key, a row with the wrong
number of cells, a column earlier files had that this one lacks, and, for a respondent-keyed source:
  * a test entry, marked by its id (test01, qa_dummy, qaTest01; an email id only when the part before @
    is test or dummy, as in test2@x.com): left out of respondent counts until flag.py resolve DQ-n
    --include. Only the id leaves someone out.
  * a column with cells that read like a test entry (an A/B arm "test", "Test User", "TEST - please
    ignore", test@example.com): one flag per file and column, for review, its detail naming the ids;
    those people stay counted. A real test entry is left out by hand (flag.py add --kind test-row
    --key ID --exclude).
  * ids that are plain numbers (1001, no letter): once per source, since the export's leak check can't tell
    them from counts, so someone must read an export's text for ids before it is shared.
A flag's description names no row and no respondent id; which rows is kept in its detail, never exported.
A repeated key counts once (view counted_records keeps the earliest row), and export.py refuses until a
decision says which row counts: flag.py resolve DQ-n --decision D-n [--keep-row N].

Idempotent: a second --write with nothing new changes nothing, writes no backup and records no run.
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
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import manifest  # noqa: E402  (same folder: the one walk both scripts use)

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "research.db"
SCHEMA = ROOT / "schema.sql"
RAW = ROOT / "raw"
BACKUPS = ROOT / "backups"

CSV_SUFFIXES = {".csv"}
TEXT_SUFFIXES = {".txt", ".md"}
KINDS = ("survey", "interviews", "usage", "desk", "other")
FORMATS = ("csv", "text", "files")
KEY_KINDS = ("respondent", "row")
# How the problems ingest flags name a key, by key kind.
KEY_LABEL = {"respondent": "respondent id", "row": "key"}
# A test entry is marked by its id: a key with test or dummy in it, not inside a longer word (test01,
# qa_test, qaTest01; not greatest). An email id is one only when the part before @ is test or dummy, with
# digits or a +tag at most (test2@x.com, test+qa@x.com; not maria.testa@, attest@ or a@testo.de).
TEST_KEY = re.compile(r"(?<![A-Za-z])(?i:test|dummy)|(?<=[a-z])(?:Test|TEST|Dummy|DUMMY)")
TEST_EMAIL_ID = re.compile(r"(?:test|dummy)\d*(?:\+[^@]*)?@", re.I)
# Only the id leaves a row out: an answer or an A/B arm that says "test" is a real person's. A cell that
# reads like a test entry (Test User, TEST - please ignore, test@example.com, qa+test@company.com) is
# flagged for review instead, once per file and column, with everyone still counted.
TEST_VALUE = re.compile(r"(?:test(?:ing)?|dummy)\b.{0,20}|[^@\s]*(?:test|dummy)[^@\s]*@\S+", re.I | re.S)
# A respondent id the export's leak check can spot has a letter in it and is two or more characters
# long (r014); a number (1014) can't be told apart from a count, so ids like that are flagged at load.
CHECKABLE_ID = re.compile(r"(?=.*[A-Za-z]).{2,}", re.S)
# A long open-text answer is data, not a fault: lift the csv module's 128 KB cell limit (2**31-1 fits a C
# long on every platform), so the refusal for an unreadable CSV never sends someone to re-export forever.
csv.field_size_limit(2 ** 31 - 1)
# Flags about a whole file or column, printed before per-row ones so a long list never hides them.
FILE_LEVEL_KINDS = ("plain-ids", "test-value", "missing-column")


class Refusal(Exception):
    """Something is wrong enough that nothing should be written."""

    def __init__(self, problem, fix):
        super().__init__(problem)
        self.problem = problem
        self.fix = fix


def now():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def sha256(path):
    return manifest.sha256(path)


def rel(path):
    return manifest.rel(path, ROOT)


def connect():
    if not DB.exists():
        raise Refusal(f"{rel(DB)} doesn't exist", "python3 pipeline/ingest.py --init")
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    return con


def backup(con):
    """Copy the whole database to backups/ before any change. Returns the backup's path."""
    BACKUPS.mkdir(exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    dest = BACKUPS / f"research-{stamp}.db"
    out = sqlite3.connect(dest)
    with out:
        con.backup(out)
    out.close()
    return dest


def flag(kind, description, detail=None, key=None, excludes=0, severity="medium"):
    """One data-quality problem. description is exported: no row number, no respondent id."""
    return {"kind": kind, "description": description, "detail": detail, "record_key": key,
            "excludes": excludes, "severity": severity}


# ---------------------------------------------------------------- reading raw files

def is_test_key(key):
    """Whether a respondent id marks a test entry (left out of respondent counts)."""
    return bool(TEST_EMAIL_ID.match(key)) if "@" in key else bool(TEST_KEY.search(key))


def decode(path, what):
    """The file's text, read as UTF-8 (a byte-order mark is dropped). Anything else is refused, never
    guessed: Excel's plain "CSV" on Windows saves Windows-1252, on a Mac often Mac Roman, and a guess between
    them turns letters into other letters without a sign. The fix is a UTF-8 copy, added as a new file."""
    data = path.read_bytes()
    if b"\x00" in data and not data.startswith((b"\xff\xfe", b"\xfe\xff")):
        # NUL bytes: UTF-16 with no byte-order mark, or not a text file. Python before 3.11 can't read them
        # as CSV and later versions load them as text, so they are refused the same way on every version.
        raise Refusal(f"{rel(path)} holds NUL bytes, so it isn't UTF-8 text (it may be saved as UTF-16 with no "
                      "byte-order mark, or not be a text file at all)",
                      f"take {rel(path)} out of {rel(path.parent)}/ (it was never loaded); save it again as "
                      + ('"CSV UTF-8 (Comma delimited) (.csv)"' if what == "csv" else "UTF-8 text")
                      + f", put that copy in {rel(path.parent)}/, and load again")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as e:
        folder = rel(path.parent)
        at = e.start + 1 + (3 if data.startswith(b"\xef\xbb\xbf") else 0)  # utf-8-sig counts after the mark
        how = ("it was saved as Unicode text (UTF-16)" if data[:2] in (b"\xff\xfe", b"\xfe\xff")
               else f"byte {at} isn't UTF-8; Excel's plain \"CSV\" format saves files this way")
        resave = ('in Excel, File > Save As > "CSV UTF-8 (Comma delimited) (.csv)"' if what == "csv"
                  else "open it in a text editor and save it with the encoding UTF-8")
        raise Refusal(
            f"{rel(path)} isn't saved as UTF-8 text ({how}), so its letters can't be read reliably",
            f"take {rel(path)} out of {folder}/ (it was never loaded); {resave}, put that copy in {folder}/, "
            "and load again")


def missing_decision(con, decision):
    """A refusal naming the decision when --decision D-n isn't in the decisions table, else None."""
    if decision and not con.execute("SELECT 1 FROM decisions WHERE decision_id = ?", (decision,)).fetchone():
        return Refusal(
            f"decision {decision} isn't in the decisions table; record it before anything cites it",
            "sqlite3 research.db \"INSERT INTO decisions (decision_id, decided_at, decided_by, decision) VALUES "
            f"('{decision}', '<date>', 'proposed by Claude, approved by <initials>', '<what was decided>')\", "
            "then run this again")
    return None


def read_csv(path, key_columns, key_kind, colmap=None, known=None):
    """Return (rows, problems, columns). rows is a list of (row_number, record_key, {field: value}).

    key_columns is a list of canonical names. colmap maps a file's column name to its canonical name.
    known is the set of canonical columns earlier files of the source had; empty for the first file.
    A respondent key is one column, left out of the fields. A row key may be several columns, joined
    by ' | ', and its columns stay in the fields so analyses can group by them.
    """
    colmap, known = colmap or {}, known or set()
    text = decode(path, "csv")
    folder = rel(path.parent)
    # strict: a quote mark that opens a cell and never closes would otherwise read every row after it into
    # that one cell, and those people would vanish without a flag. Refused, never guessed at.
    parser = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        table = list(parser)
    except csv.Error as e:
        why = ("a quote mark opens a cell and never closes, so every row after it would be read into that one cell"
               if "end of data" in str(e) else str(e))
        raise Refusal(f"{rel(path)} can't be read as CSV (near line {parser.line_num}: {why})",
                      f"take {rel(path)} out of {folder}/ (it was never loaded). If it was edited by hand, look at "
                      "that line in the original; otherwise export it again from where it came from, as CSV UTF-8, "
                      "and add that as a new file")
    reader = iter(table)
    try:
        header = next(reader)
    except StopIteration:
        raise Refusal(f"{rel(path)} is empty", f"take {rel(path)} out of {folder}/ (it was never loaded) or replace it with a file that has data")
    header = [h.strip() for h in header]
    if len(header) == 1 and (";" in header[0] or "\t" in header[0]):
        sep = "semicolons (;)" if ";" in header[0] else "tabs"
        raise Refusal(
            f"{rel(path)} separates its columns with {sep}, not commas, so it would load as one column",
            f"take {rel(path)} out of {folder}/ (it was never loaded) and save it again with commas between columns. "
            "Excel uses semicolons when the computer writes decimals with a comma, so saving again there gives the "
            "same file: export it from the survey tool as CSV, or open it in Google Sheets and download it as .csv "
            "(Numbers: Export To > CSV). Put that copy in its place and load again")
    if known:
        new = [h for h in header if h not in colmap and h not in known]
        if new:
            sid_hint = "<source>"
            gone = sorted(known - {colmap.get(h, h) for h in header})
            lacks = f"; it lacks {', '.join(repr(c) for c in gone)}, which they had" if gone else ""
            old = gone[0] if len(new) == 1 and len(gone) == 1 else "<old name>"
            raise Refusal(
                f"{rel(path)} has column(s) {', '.join(repr(c) for c in new)} that earlier files of this source "
                f"didn't have, and the column map doesn't name them{lacks} (a renamed column would load as a second measure)",
                f"if a column was renamed: python3 pipeline/ingest.py --map-column {sid_hint} '{new[0]}' '{old}'; "
                f"if it is genuinely new: --map-column {sid_hint} '{new[0]}' '{new[0]}'. Then load again")
    mapped = [colmap.get(h, h) for h in header]
    dupes = sorted({h for h in mapped if mapped.count(h) > 1})
    if dupes:
        raise Refusal(f"{rel(path)} repeats column(s) {', '.join(dupes)} (after the column map)",
                      "check the column map for two names mapped to one; never edit the original file")
    missing = [c for c in key_columns if c not in mapped]
    if missing:
        raise Refusal(
            f"{rel(path)} has no {', '.join(repr(c) for c in missing)} column (the source's key)",
            f"if the key column was renamed, map it with --map-column; otherwise take the file out of {folder}/ "
            f"(it was never loaded) and get a copy with {', '.join(repr(c) for c in missing)}, or register a "
            "separate source for this layout")
    problems = [flag("missing-column", f"{rel(path)}: lacks column '{c}', which earlier files of this source had")
                for c in sorted(known - set(mapped))]
    idx = [mapped.index(c) for c in key_columns]
    label = KEY_LABEL[key_kind]
    rows = []
    seen = {}
    says_test = {}  # column: [ids] of rows whose cell reads like a test entry
    for n, raw_row in enumerate(reader, start=1):
        if not any(cell.strip() for cell in raw_row):
            continue  # a blank line is not a row
        if len(raw_row) != len(mapped):
            problems.append(flag("ragged-row", f"{rel(path)}: a row has a different number of cells from the header",
                                 f"row {n} has {len(raw_row)} cells; the header has {len(mapped)}"))
            raw_row = (raw_row + [""] * len(mapped))[: len(mapped)]
        parts = [raw_row[i].strip() for i in idx]
        key = " | ".join(parts) if all(parts) else ""
        if not key:
            problems.append(flag("blank-key", f"{rel(path)}: a row has no {label}" if len(idx) == 1
                                 else f"{rel(path)}: a row has a blank in its {label}", f"row {n}"))
        elif key in seen:
            problems.append(flag("repeated-key", f"{rel(path)}: two rows share one {label}",
                                 f"row {n} repeats the {label} of row {seen[key]}", key))
        else:
            seen[key] = n
        if key and key_kind == "respondent":
            if is_test_key(key):
                problems.append(flag("test-row", f"{rel(path)}: a row looks like a test entry; left out of respondent counts",
                                     f"row {n}: its id says test or dummy", key, excludes=1, severity="low"))
            for i, h in enumerate(mapped):
                if i not in idx and TEST_VALUE.fullmatch(raw_row[i].strip()):
                    says_test.setdefault(h, []).append(key)
        keep = set() if key_kind == "row" else set(idx)
        fields = {h: raw_row[i] for i, h in enumerate(mapped) if i not in keep}
        rows.append((n, key, fields))
    if not rows:
        raise Refusal(f"{rel(path)} has a header but no data rows", f"take {rel(path)} out of {folder}/ or replace it with a file that has data")
    for h, ids in says_test.items():  # an answer or an A/B arm, until someone says it marks a test entry
        # The detail names ids, not row numbers: a data row number is one off from Excel's (the header is
        # Excel's row 1), so "row 4" would point at a different, real person.
        shown = ", ".join(ids[:20]) + (f" and {len(ids) - 20} more" if len(ids) > 20 else "")
        problems.append(flag(
            "test-value", f"{rel(path)}: column '{h}' reads like a test entry in {len(ids)} row(s); they are counted, "
            "since only the id marks a test entry. To leave one out: python3 pipeline/flag.py add --source <source> "
            "--severity low --kind test-row --description \"A test entry\" --key <its id> --exclude",
            f"ids {shown}", severity="low"))
    return rows, problems, set(mapped)


def read_text(path, key_kind="respondent", marker=None, folder=None):
    """Return (rows, problems, columns), as read_csv does.

    No marker: the whole file is one passage, keyed by the file's name (one person per file, r014.txt)
    or, for key_kind 'row' (no people), by its path inside the source's folder.
    A marker (a regular expression with one group, the person's id): several people per file. Each entry
    runs from a line the marker matches to the next; its key is the id, so people are counted by id, never
    as files. Text before the first entry (a heading, a note on the week) is nobody's and isn't loaded.
    """
    value = decode(path, "text")
    if not value.strip():
        raise Refusal(f"{rel(path)} is empty", f"take {rel(path)} out or replace it with the full transcript")
    if not marker:
        key = path.stem
        if key_kind == "row" and folder is not None:
            key = Path(os.path.relpath(str(path), str(folder))).with_suffix("").as_posix()
        return [(1, key, {"text": value})], [], set()
    pattern = re.compile(marker)
    lines = value.splitlines(keepends=True)
    starts = [(i, m) for i, line in enumerate(lines) for m in [pattern.match(line)] if m]
    if not starts:
        raise Refusal(
            f"{rel(path)} has no entry the source's person marker finds ('{marker}'), so it would load no one",
            f"compare the marker with how {rel(path)} marks each person (the ids may be typed another way in this "
            "file). If this file's layout differs, take it out of the source's folder (it was never loaded) and "
            "register a source for that layout with its own --person-marker; if it holds no people, a source "
            "registered with --key-kind row")
    rows, problems, seen = [], [], {}
    for n, (i, m) in enumerate(starts, start=1):
        end = starts[n][0] if n < len(starts) else len(lines)
        key = (m.group(1) or "").strip()
        if not key:
            problems.append(flag("blank-key", f"{rel(path)}: an entry has no person id", f"entry {n}"))
        elif key in seen:
            problems.append(flag("repeated-key", f"{rel(path)}: two entries share one person id",
                                 f"entry {n} repeats the person id of entry {seen[key]}", key))
        else:
            seen[key] = n
        if key and is_test_key(key):
            problems.append(flag("test-row", f"{rel(path)}: an entry looks like a test entry; left out of respondent counts",
                                 f"entry {n}: its id says test or dummy", key, excludes=1, severity="low"))
        rows.append((n, key, {"text": "".join(lines[i:end])}))
    return rows, problems, set()


def rows_hash(rows):
    """What a file would put in the database, as manifest.content_hashes computes it once loaded."""
    h = hashlib.sha256()
    for t in sorted((key, field, value) for _n, key, fields in rows for field, value in fields.items()):
        h.update((json.dumps(list(t)) + "\n").encode("utf-8"))
    return h.hexdigest()


# ---------------------------------------------------------------- planning

def load_sources(con):
    """{source_id: (source_id, title, kind, format, key_columns, key_kind, path, person_marker)}."""
    cols = {r[1] for r in con.execute("PRAGMA table_info(sources)")}
    path_col = "path" if "path" in cols else "NULL"
    marker_col = "person_marker" if "person_marker" in cols else "NULL"
    return {row[0]: row for row in con.execute(
        f"SELECT source_id, title, kind, format, key_columns, key_kind, {path_col}, {marker_col} FROM sources")}


def plan(con):
    """Compare the raw folders with what the database already holds. Returns a list of new files to load.

    Raises Refusal when a raw file no longer matches what was loaded.
    """
    sources = load_sources(con)
    loaded = {row[0]: row[1] for row in con.execute("SELECT path, sha256 FROM raw_files")}

    # Files already loaded must still be there, byte for byte.
    for path, digest in sorted(loaded.items()):
        p = ROOT / path
        if not p.exists():
            raise Refusal(f"{path} was loaded earlier and is now missing",
                          f"put {path} back, fetched again from where it came from (the export or email), or ask "
                          "the user for it; backups/ holds database copies only, never raw files")
        if sha256(p) != digest:
            raise Refusal(f"{path} changed after it was loaded",
                          f"put the original {path} back, fetched again from where it came from or asked of the user "
                          "(backups/ holds database copies only), and add the new version as a new file next to it")

    folders = dict(manifest.source_folders(con, ROOT))
    if RAW.exists():
        claimed = {os.path.normpath(str(f)) for f in folders.values()}
        for p in sorted(RAW.iterdir()):
            if p.is_dir() and not manifest.skip_name(p.name) and os.path.normpath(str(p)) not in claimed:
                raise Refusal(f"raw/{p.name}/ has no registered source",
                              f'python3 pipeline/ingest.py --add-source {p.name} --title "..." --kind survey --format csv --key-columns <column>')
        stray = sorted(p for p in RAW.iterdir() if p.is_file() and not manifest.skip_name(p.name))
        if stray:
            raise Refusal(f"{rel(stray[0])} sits loose in raw/; every file belongs in a source's folder",
                          "move it into raw/<source_id>/")
    new = []
    for sid, folder in sorted(folders.items()):
        fmt = sources[sid][3]
        allowed = CSV_SUFFIXES if fmt == "csv" else TEXT_SUFFIXES
        for f in manifest.walk(folder):
            if rel(f) in loaded:
                continue
            if fmt != "files" and f.suffix.lower() not in allowed:
                raise Refusal(f"{rel(f)} isn't a {fmt} file ({', '.join(sorted(allowed))})",
                              f"move {rel(f)} out of {rel(folder)}/, or register a separate source for it")
            new.append((sid, sources[sid], f))
    return new


def column_maps(con):
    maps = {}
    for sid, raw_name, canonical in con.execute("SELECT source_id, raw_name, canonical_name FROM column_map"):
        maps.setdefault(sid, {})[raw_name] = canonical
    return maps


def known_columns(con, sid, src):
    """The canonical columns earlier files of a csv source had (its key columns included)."""
    fields = {r[0] for r in con.execute("SELECT DISTINCT field FROM records WHERE source_id = ?", (sid,))}
    if not fields:
        return set()
    return fields | {c.strip() for c in (src[4] or "").split(",") if c.strip()}


def superseded(con):
    """{old_path: (new_path, decision_id)} for every file that doesn't count: superseded by new_path, or
    set aside (a copy of an earlier pull), where new_path is None."""
    out = {old: (new, d) for old, new, d in manifest.supersede_pairs(con)}
    out.update({p: (None, d) for p, d in manifest.set_aside_paths(con)})
    return out


def not_counted(path, sup):
    """How a file that doesn't count is described: superseded by another, or set aside."""
    new, d = sup[path]
    return f"set aside ({d}): a copy of an earlier pull" if new is None else f"superseded by {new} ({d})"


def earlier_pulls(con, sid, skip):
    """({sha256: path}, {content hash: path}) for the files of a source that loaded rows and still count."""
    by_bytes, by_content = {}, {}
    for path, digest, content in con.execute(
            "SELECT path, sha256, content_sha256 FROM raw_files WHERE source_id = ? AND rows > 0 ORDER BY path", (sid,)):
        if path not in skip:
            by_bytes.setdefault(digest, path)
            if content:
                by_content.setdefault(content, path)
    return by_bytes, by_content


def repeat_ok(con):
    try:
        return {r[0] for r in con.execute("SELECT source_id FROM key_repeat_ok")}
    except sqlite3.Error:
        return set()


def cumulative(con):
    try:
        return dict(con.execute("SELECT source_id, decision_id FROM cumulative_sources"))
    except sqlite3.Error:
        return {}


def cumulative_pairs(con, new, sup):
    """Supersedes rows a cumulative source needs for this pull: [(old, new, decision)].

    Each new file, in file name order, supersedes the latest file of its source that still counts.
    """
    pairs = []
    for sid, decision in sorted(cumulative(con).items()):
        active = sorted(r[0] for r in con.execute("SELECT path FROM raw_files WHERE source_id = ?", (sid,))
                        if r[0] not in sup)
        latest = active[-1] if active else None
        for f in sorted(rel(f) for s, _src, f in new if s == sid and rel(f) not in sup):
            if latest and f < latest:
                raise Refusal(f"{f} sorts before {latest}, the latest pull of cumulative source '{sid}'",
                              f"name which counts: python3 pipeline/ingest.py --supersede <old> <new> --decision D-n")
            if latest:
                pairs.append((latest, f, decision))
            latest = f
    return pairs


def existing_keys(con, sid, skip):
    """{key: path} for keys already loaded for a source, leaving out superseded files."""
    out = {}
    for key, path in con.execute(
            "SELECT DISTINCT r.record_key, f.path FROM records r JOIN raw_files f ON f.file_id = r.file_id"
            " WHERE r.source_id = ? AND r.record_key <> '' ORDER BY f.path", (sid,)):
        if path not in skip:
            out.setdefault(key, path)
    return out


def parse(new, con, sup=None):
    """Read every new file. Returns a list of (sid, path, digest, size, rows, problems).

    A superseded or set-aside file is kept (checksummed, rows = 0). A csv or text file that holds the same
    rows as an earlier pull of its source, under another name, is refused as a copy. A csv file that shares
    keys with another file of its source is refused unless a supersedes row names which counts or the
    source allows repeats.
    """
    parsed = []
    maps = column_maps(con)
    sup = superseded(con) if sup is None else sup
    repeats = repeat_ok(con)
    known, keys_by_source, pulls = {}, {}, {}
    unchecked_done = set()  # sources flagged for plain-number ids in this pull (once per source)
    for sid, src, path in new:
        fmt, key_columns, key_kind = src[3], src[4], src[5]
        digest = sha256(path)
        if rel(path) in sup:
            parsed.append((sid, path, digest, path.stat().st_size, [], []))
            continue
        if fmt == "files":
            parsed.append((sid, path, digest, path.stat().st_size, [], []))  # kept and checksummed, never loaded
            continue
        if fmt == "csv":
            if sid not in known:
                known[sid] = known_columns(con, sid, src)
            try:
                rows, problems, cols = read_csv(path, [c.strip() for c in key_columns.split(",")], key_kind,
                                                maps.get(sid, {}), known[sid])
            except Refusal as r:
                raise Refusal(r.problem, r.fix.replace("<source>", sid))
            for p in problems:  # a flag's fix names the source, which read_csv doesn't know
                p["description"] = p["description"].replace("<source>", sid)
        else:
            folder = dict(manifest.source_folders(con, ROOT)).get(sid)
            rows, problems, cols = read_text(path, key_kind, src[7] if len(src) > 7 else None, folder)
        # A copy of an earlier pull under another name: the same bytes, or the same rows in other bytes.
        if sid not in pulls:
            pulls[sid] = earlier_pulls(con, sid, set(sup))
        by_bytes, by_content = pulls[sid]
        content = rows_hash(rows)
        other = by_bytes.get(digest) or by_content.get(content)
        if other and other != rel(path):
            how = "the same file" if by_bytes.get(digest) else "the same rows in a different file"
            raise Refusal(
                f"{rel(path)} holds the same rows as {other}, an earlier pull of source '{sid}' ({how}): it looks "
                f"like a copy of {other} saved under another name, not a newer version of it",
                f"don't supersede: {other} is right as it is, and {rel(path)} doesn't hold its own pull. Record a "
                f"decision that {rel(path)} is a copy and doesn't count, then python3 pipeline/ingest.py --set-aside "
                f"{rel(path)} --decision D-n. Then fetch the pull that should have been in {rel(path)} again, from "
                "where it came from (the export or email) or from the user, and add it beside the copy as a new "
                "file (the copy stays as it is); load again")
        by_bytes.setdefault(digest, rel(path))
        by_content.setdefault(content, rel(path))
        if fmt == "csv":
            known[sid] |= cols   # a later file in the same pull is held to this one's columns
            if sid not in keys_by_source:
                keys_by_source[sid] = existing_keys(con, sid, set(sup))
            keys = {k for _n, k, _f in rows if k}
            shared = sorted(keys & set(keys_by_source[sid])) if sid not in repeats else []
            if shared:
                other = keys_by_source[sid][shared[0]]
                raise Refusal(
                    f"{rel(path)} shares {len(shared)} key(s) with {other}, another file of source '{sid}'; "
                    "loading both would count those rows twice",
                    f"if {rel(path)} replaces it (fetched again): record a decision, then python3 pipeline/ingest.py "
                    f"--supersede {other} {rel(path)} --decision D-n. If it is a copy of {other} saved under another "
                    f"name rather than a newer version: --set-aside {rel(path)} --decision D-n, and fetch the real "
                    "pull again as a new file. If the same keys rightly recur across files (the same people in every "
                    f"wave): --repeat-keys-ok {sid} --decision D-n. Then load again")
            for k in keys:
                keys_by_source[sid].setdefault(k, rel(path))
        if key_kind == "respondent" and sid not in unchecked_done:
            keys = sorted({k for _n, k, _f in rows if k})
            plain = [k for k in keys if not CHECKABLE_ID.fullmatch(k)]
            if plain and not con.execute("SELECT 1 FROM data_quality WHERE source_id = ? AND kind = 'plain-ids'",
                                         (sid,)).fetchone():
                unchecked_done.add(sid)
                problems = problems + [flag(
                    "plain-ids", f"{rel(path)}: {len(plain)} of {len(keys)} respondent id(s) are plain numbers or a "
                    "single character, so the export's check can't tell them from counts and won't catch one in shared "
                    "text. Before sharing an export, read its text for ids; ask for ids like r014 in later pulls",
                    severity="medium")]
        parsed.append((sid, path, digest, path.stat().st_size, rows, problems))
    return parsed


# ---------------------------------------------------------------- writing

def next_flag_number(con):
    numbers = [int(r[0][3:]) for r in con.execute("SELECT flag_id FROM data_quality") if r[0][3:].isdigit()]
    return max(numbers, default=0) + 1


def to_retire(con, sup=None):
    """Files that don't count (superseded or set aside) but were loaded and still have records:
    [(old_path, new_path or None, decision)]."""
    out = []
    for old, (new, d) in sorted((superseded(con) if sup is None else sup).items()):
        row = con.execute("SELECT rows FROM raw_files WHERE path = ?", (old,)).fetchone()
        if row and row[0] > 0:
            out.append((old, new, d))
    return out


def write(con, parsed, note=None, retire=(), new_pairs=()):
    started = now()
    total_rows = 0
    with con:  # one transaction: all or nothing
        cur = con.execute("INSERT INTO ingest_runs (started_at, note) VALUES (?, ?)", (started, note))
        run_id = cur.lastrowid
        con.executemany("INSERT INTO supersedes (old_path, new_path, decision_id, added_at) VALUES (?,?,?,?)",
                        [(o, n, d, now()) for o, n, d in new_pairs])
        for old, new, d in retire:  # a file that doesn't count: keep it listed, take its records out
            try:
                con.execute("DELETE FROM records WHERE file_id = (SELECT file_id FROM raw_files WHERE path = ?)", (old,))
            except sqlite3.IntegrityError:
                if new is None:
                    raise Refusal(f"{old} is set aside ({d}), but passages from it are coded",
                                  "take those codes out first (they came from a copy), recode the real pull once "
                                  "it is loaded, then load again")
                raise Refusal(f"{old} is superseded by {new} ({d}), but passages from it are coded",
                              f"move those codes to the same passages in {new} first, then load again")
            con.execute("UPDATE raw_files SET rows = 0, content_sha256 = ? WHERE path = ?", (manifest.EMPTY_CONTENT, old))
        flag_n = next_flag_number(con)
        for sid, path, digest, size, rows, problems in parsed:
            cur = con.execute(
                "INSERT INTO raw_files (source_id, run_id, path, sha256, bytes, rows, ingested_at) VALUES (?,?,?,?,?,?,?)",
                (sid, run_id, rel(path), digest, size, len(rows), now()))
            file_id = cur.lastrowid
            for row_number, rid, fields in rows:
                con.executemany(
                    "INSERT INTO records (file_id, source_id, row_number, record_key, field, value) VALUES (?,?,?,?,?,?)",
                    [(file_id, sid, row_number, rid, field, value) for field, value in fields.items()])
            # What this file put in the database; manifest.py --check recomputes it to catch a hand edit.
            con.execute("UPDATE raw_files SET content_sha256 = ? WHERE file_id = ?",
                        (manifest.content_hashes(con, [file_id])[file_id], file_id))
            for p in problems:
                con.execute(
                    "INSERT INTO data_quality (flag_id, source_id, kind, severity, description, detail, record_key,"
                    " file_id, excludes, raised_by, raised_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (f"DQ-{flag_n}", sid, p["kind"], p["severity"], p["description"], p["detail"],
                     p["record_key"], file_id, p["excludes"], "ingest", now()))
                flag_n += 1
            total_rows += len(rows)
        con.execute("UPDATE ingest_runs SET finished_at = ?, files_added = ?, rows_added = ? WHERE run_id = ?",
                    (now(), len(parsed), total_rows, run_id))
    return run_id, total_rows


def summarize(parsed, done=False, sup=None, retire=()):
    lines = []
    sup = sup or {}
    for old, new, d in retire:
        lines.append(f"  {old}: {not_counted(old, {old: (new, d)})}; its rows "
                     + ("were" if done else "would be") + " taken out")
    for sid, path, digest, size, rows, problems in parsed:
        verb = "raised" if done else "to raise"
        note = f"; {len(problems)} data-quality flag(s) {verb}" if problems else ""
        what = f"{len(rows)} row(s)" if rows else (
            f"{not_counted(rel(path), sup)}; kept, not loaded" if rel(path) in sup else "kept, not loaded")
        lines.append(f"  {rel(path)}: {what} into '{sid}'{note}")
        problems = sorted(problems, key=lambda p: p["kind"] not in FILE_LEVEL_KINDS)  # stable: else in order
        for p in problems[:5]:
            lines.append(f"      - {p['description']}")
        if len(problems) > 5:
            lines.append(f"      - and {len(problems) - 5} more")
    if any(p for *_x, p in parsed) and done:
        lines.append("  Which rows: python3 pipeline/flag.py list --detail")
    return lines


def refresh_manifest():
    """Keep MANIFEST.json in step with every change ingest.py makes."""
    return manifest.write_manifest(quiet=False, root=ROOT)


# ---------------------------------------------------------------- commands

def cmd_init():
    if DB.exists():
        raise Refusal(f"{rel(DB)} already exists; --init never overwrites a database",
                      "nothing to do. To start over, move research.db to backups/ yourself first")
    if not SCHEMA.exists():
        raise Refusal("schema.sql is missing", "put schema.sql back next to the pipeline/ folder (from version control, or the setup skill's research-db template)")
    # raw/ is made by --add-source, for a source that reads raw/<id>/; a source registered with --path reads
    # its own folder, so a project whose data already arrives elsewhere never gets an empty raw/.
    con = sqlite3.connect(DB)
    try:
        con.executescript(SCHEMA.read_text())
        con.commit()
    except sqlite3.Error:
        con.close()
        DB.unlink()  # don't leave a half-made database behind
        raise
    con.close()
    print(f"created {rel(DB)} from schema.sql; register each source next (--add-source), which makes its inbox folder raw/<id>/ "
          "(or in --path, where nothing is made)")


def cmd_add_source(a):
    key_columns = [c.strip() for c in (a.key_columns or "").split(",") if c.strip()]
    if a.format == "csv" and not key_columns:
        raise Refusal("a csv source needs --key-columns (the column that says who answered, or what one row is)",
                      "add --key-columns <column>, or for rows keyed by labels --key-kind row --key-columns week,region")
    if a.format != "csv" and key_columns:
        how = ("finds its people with --person-marker or --one-person-per-file" if a.format == "text"
               else "is kept, never loaded, so it has no key")
        raise Refusal(f"--key-columns applies to csv sources only; a {a.format} source {how}",
                      "drop --key-columns")
    if (a.person_marker or a.one_person_per_file) and a.format != "text":
        raise Refusal("--person-marker and --one-person-per-file apply to text sources only",
                      "drop them; a csv source names its id column with --key-columns")
    marker = None
    if a.format == "text":
        # A text source's people must be stated: with nothing said, the file name would be the key, and a
        # file holding several people (weekly interview notes) would count as one person.
        if a.person_marker and a.one_person_per_file:
            raise Refusal("--person-marker and --one-person-per-file contradict each other",
                          "keep --person-marker when one file holds several people, --one-person-per-file when it holds one")
        if a.key_kind == "row" and (a.person_marker or a.one_person_per_file):
            raise Refusal("--key-kind row says the files hold no people, so they can't have a person key",
                          "drop --key-kind row, or drop the person key")
        if a.key_kind != "row" and not (a.person_marker or a.one_person_per_file):
            raise Refusal(
                "a text source must say how to find its people: without that, each file's name would be its key, so "
                "a file holding several people (weekly interview notes) would count as one person, and its themes "
                "would be counted by file",
                "several people per file: --person-marker 'REGEX', whose one group is the person's id (for entries "
                "headed '## r07': --person-marker '^## (r\\d+)'); one person per file, named by their id (r014.txt): "
                "--one-person-per-file; files that hold no people (documents, articles): --key-kind row")
        if a.person_marker:
            try:
                groups = re.compile(a.person_marker).groups
            except re.error as e:
                raise Refusal(f"--person-marker isn't a regular expression Python can read ({e})",
                              "fix the pattern; test it on one entry's first line")
            if groups != 1:
                raise Refusal(f"--person-marker has {groups} groups; it needs exactly one, the person's id",
                              "put the id in one ( ) group and make any other group non-capturing, (?: )")
            marker = a.person_marker
    a.key_kind = a.key_kind or "respondent"
    if a.key_kind == "respondent" and len(key_columns) > 1:
        raise Refusal("a respondent key is one column (the id that says who answered)",
                      "name one column, or use --key-kind row for rows keyed by several labels")
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", a.add_source):
        raise Refusal(f"'{a.add_source}' can't be a source id",
                      "use lowercase letters, digits, '-' or '_', starting with a letter or digit")
    path = None
    if a.path:
        target = Path(a.path) if Path(a.path).is_absolute() else ROOT / a.path
        if not target.is_dir():
            raise Refusal(f"--path {a.path} isn't a folder (paths are relative to {ROOT.name}/)",
                          "name the folder where this data already arrives, e.g. --path ../pulls")
        path = rel(target)
    con = connect()
    try:
        if con.execute("SELECT 1 FROM sources WHERE source_id = ?", (a.add_source,)).fetchone():
            raise Refusal(f"source '{a.add_source}' is already registered", "pick another id, or leave it as it is")
        b = backup(con)
        try:
            with con:
                con.execute(
                    "INSERT INTO sources (source_id, title, kind, format, key_kind, key_columns, person_marker,"
                    " description, path, added_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (a.add_source, a.title, a.kind, a.format, None if a.format == "files" else a.key_kind,
                     ",".join(key_columns) or None, marker, a.description, path, now()))
        except sqlite3.IntegrityError as e:
            raise Refusal(f"source '{a.add_source}' was refused by the database ({e})",
                          "use lowercase letters, digits, '-' or '_', starting with a letter or digit")
    finally:
        con.close()
    where = f"{path}/ (its own folder; nothing moved)" if path else f"raw/{a.add_source}/"
    if not path:
        (RAW / a.add_source).mkdir(parents=True, exist_ok=True)
    if a.format == "files":
        keyed = "nothing; kept, not loaded"
    elif marker:
        keyed = f"person, several per file: each entry's id from the marker '{marker}'"
    elif a.format == "text":
        keyed = "person, one per file (the file's name)" if a.key_kind == "respondent" else "file (no people)"
    else:
        keyed = a.key_kind
    print(f"registered source '{a.add_source}' ({a.format}, keyed by {keyed}); "
          f"its files are read from {where} (backup: {rel(b)})")
    refresh_manifest()


def cmd_map_column(a):
    sid, old, new = a.map_column
    con = connect()
    try:
        src = con.execute("SELECT format FROM sources WHERE source_id = ?", (sid,)).fetchone()
        if not src:
            raise Refusal(f"source '{sid}' isn't registered", "python3 pipeline/ingest.py --add-source ...")
        if src[0] != "csv":
            raise Refusal(f"source '{sid}' isn't a csv source; only csv columns are mapped", "nothing to map")
        no_decision = missing_decision(con, a.decision)
        if no_decision:
            raise no_decision
        if con.execute("SELECT 1 FROM column_map WHERE source_id = ? AND raw_name = ?", (sid, old)).fetchone():
            raise Refusal(f"'{old}' in '{sid}' is already mapped",
                          "a column is mapped once; a decision that changes it needs a new decision and a rebuild")
        b = backup(con)
        try:
            with con:
                con.execute("INSERT INTO column_map (source_id, raw_name, canonical_name, decision_id, added_at)"
                            " VALUES (?,?,?,?,?)", (sid, old, new, a.decision, now()))
        except sqlite3.IntegrityError as e:
            raise Refusal(f"the map for '{old}' in '{sid}' was refused ({e})",
                          "a column is mapped once; a decision that changes it needs a new decision and a rebuild")
    finally:
        con.close()
    what = "accepted as a new column" if old == new else f"loads as '{new}'"
    print(f"column map: '{old}' in source '{sid}' {what} from now on (backup: {rel(b)})")


def cmd_ingest(do_write, note=None):
    con = connect()
    try:
        new = plan(con)
        sup = superseded(con)
        new_pairs = cumulative_pairs(con, new, sup)  # a cumulative source: each pull supersedes the last
        sup.update({o: (n, d) for o, n, d in new_pairs})
        retire = to_retire(con, sup)
        if not new and not retire:
            print("ingest: nothing new in the raw folders; the database already matches them")
            return 0
        parsed = parse(new, con, sup)
        rows = sum(len(p[4]) for p in parsed)
        if not do_write:
            print(f"ingest (dry run): {len(parsed)} new file(s), {rows} row(s). Nothing written.")
            print("\n".join(summarize(parsed, sup=sup, retire=retire)))
            print("Run with --write to load them.")
            return 0
        names = {rel(p[1]) for p in parsed} | {o for o, *_ in retire}
        auto = {o for o, *_ in new_pairs}
        why = [(f"{o} set aside ({d}): a copy of an earlier pull" if n is None else
                f"{n} supersedes {o} ({d}{', cumulative source' if o in auto else ''})")
               for o, (n, d) in sorted(sup.items()) if o in names or n in names]
        if why and not note:
            note = "; ".join(why)
        b = backup(con)
        run_id, total = write(con, parsed, note, retire, new_pairs)
    finally:
        con.close()
    print(f"ingest: loaded {len(parsed)} file(s), {total} row(s) as pull {run_id} (backup: {rel(b)})")
    print("\n".join(summarize(parsed, done=True, sup=sup, retire=retire)))
    return refresh_manifest()


def target_path(arg):
    p = Path(arg)
    return rel(p if p.is_absolute() else ROOT / p)


def cmd_supersede(a):
    old, new = (target_path(x) for x in a.supersede)
    if old == new:
        raise Refusal("a file can't supersede itself", "name the original first, then the file that replaces it")
    for x in (old, new):
        if not (ROOT / x).is_file():
            raise Refusal(f"{x} isn't a file (paths are relative to {ROOT.name}/)", "give the paths as raw_files lists them")
    con = connect()
    try:
        owner = {}
        for sid, folder in manifest.source_folders(con, ROOT):
            for x in (old, new):
                if x.startswith(rel(folder) + "/"):
                    owner[x] = sid
        if len(owner) < 2 or owner[old] != owner[new]:
            raise Refusal(f"{old} and {new} aren't files of the same source", "supersede a file only with another file of its source")
        if new in superseded(con):
            raise Refusal(f"{new} is itself {not_counted(new, superseded(con))}", "name the file that counts now")
        no_decision = missing_decision(con, a.decision)
        if no_decision:
            raise no_decision
        b = backup(con)
        try:
            with con:
                con.execute("INSERT INTO supersedes (old_path, new_path, decision_id, added_at) VALUES (?,?,?,?)",
                            (old, new, a.decision, now()))
        except sqlite3.IntegrityError as e:
            raise Refusal(f"the database refused it ({e})",
                          "record the decision first (it must exist in decisions), and supersede a file once")
    finally:
        con.close()
    print(f"supersede: {new} counts and {old} doesn't ({a.decision}); run --write to apply it (backup: {rel(b)})")
    return refresh_manifest()


def cmd_set_aside(a):
    """A file that doesn't count and replaces nothing: a copy of an earlier pull under another name."""
    path = target_path(a.set_aside)
    if not (ROOT / path).is_file():
        raise Refusal(f"{path} isn't a file (paths are relative to {ROOT.name}/)", "give the path as the refusal named it")
    con = connect()
    try:
        if not any(path.startswith(rel(folder) + "/") for _sid, folder in manifest.source_folders(con, ROOT)):
            raise Refusal(f"{path} isn't in any source's folder", "give the path of a file in the inbox")
        sup = superseded(con)
        if path in sup:
            raise Refusal(f"{path} is already {not_counted(path, sup)}", "nothing to do")
        if path in {n for n, _d in sup.values()}:
            raise Refusal(f"{path} supersedes another file, so it counts in its place",
                          "if it is a copy after all, record a new decision and rebuild from raw/ with ingest")
        no_decision = missing_decision(con, a.decision)
        if no_decision:
            raise no_decision
        b = backup(con)
        try:
            with con:
                con.execute("INSERT INTO set_aside (path, decision_id, added_at) VALUES (?,?,?)",
                            (path, a.decision, now()))
        except sqlite3.IntegrityError as e:
            raise Refusal(f"the database refused it ({e})", "record the decision first (it must exist in decisions)")
    finally:
        con.close()
    print(f"set aside: {path} doesn't count ({a.decision}); run --write to apply it, then add the real pull beside "
          f"it as a new file (backup: {rel(b)})")
    return refresh_manifest()


def cmd_people(sid):
    """How many people a source holds, or a refusal saying why its keys aren't people."""
    con = connect()
    try:
        row = con.execute("SELECT format, key_kind, key_columns, "
                          + ("person_marker" if "person_marker" in {r[1] for r in con.execute("PRAGMA table_info(sources)")}
                             else "NULL") + " FROM sources WHERE source_id = ?", (sid,)).fetchone()
        if not row:
            raise Refusal(f"source '{sid}' isn't registered", "name a registered source (see the sources table)")
        fmt, key_kind, key_columns, marker = row
        if fmt == "files":
            raise Refusal(f"source '{sid}' is kept files, never loaded, so it has no one to count", "count a loaded source")
        if key_kind != "respondent":
            what, counts = ((f"its rows are keyed by {key_columns}", "rows") if fmt == "csv"
                            else ("it was registered as holding no people, so each file is its own key", "files"))
            raise Refusal(
                f"source '{sid}' has no person key: {what}. Counting its keys would count {counts}, not people",
                "if it does hold people, register it again under a new id with a person key (csv: --key-columns "
                "<the id column>; text with several people per file: --person-marker 'REGEX'; one person per file "
                "named by id: --one-person-per-file), load it, and count from that source")
        n = con.execute("SELECT COUNT(DISTINCT record_key) FROM respondent_records WHERE source_id = ?", (sid,)).fetchone()[0]
        out = con.execute("SELECT COUNT(*) FROM excluded_records WHERE source_id = ?", (sid,)).fetchone()[0]
    finally:
        con.close()
    how = ("by the person marker's id, across all its files" if marker
           else "one person per file" if fmt == "text" else f"by '{key_columns}'")
    print(f"people in '{sid}': {n} (keyed {how}; a person in several files or entries counts once; "
          f"{out} left out as test entries)")
    return 0


def cmd_source_setting(table, sid, decision, said):
    """Mark a source once (key_repeat_ok or cumulative_sources), citing the decision behind it."""
    con = connect()
    try:
        if not con.execute("SELECT 1 FROM sources WHERE source_id = ?", (sid,)).fetchone():
            raise Refusal(f"source '{sid}' isn't registered", "python3 pipeline/ingest.py --add-source ...")
        no_decision = missing_decision(con, decision)
        if no_decision:
            raise no_decision
        b = backup(con)
        try:
            with con:
                con.execute(f"INSERT INTO {table} (source_id, decision_id, added_at) VALUES (?,?,?)",
                            (sid, decision, now()))
        except sqlite3.IntegrityError as e:
            raise Refusal(f"the database refused it ({e})", "record the decision first; a source is marked once")
    finally:
        con.close()
    print(f"source '{sid}' {said} ({decision}) (backup: {rel(b)})")
    return 0


# ---------------------------------------------------------------- self-test

def self_test():
    """Copy the pipeline to a scratch folder, load invented data, and prove the loading rules."""
    here = Path(__file__).resolve().parent
    results = []

    def expect(label, ok):
        results.append((label, ok))
        print(f"  {'ok  ' if ok else 'FAIL'}  {label}")

    tmp = Path(tempfile.mkdtemp(prefix="ingest-self-test-"))
    # A project folder named the way people name them: '#', a space and (where the system allows it) '?'.
    odd = "Survey #2 Q3?" if os.name != "nt" else "Survey #2 Q3"
    try:
        res = tmp / odd / "research"
        (res / "pipeline").mkdir(parents=True)
        shutil.copy2(here.parent / "schema.sql", res / "schema.sql")
        for f in here.glob("*.py"):
            shutil.copy2(f, res / "pipeline" / f.name)

        def run(*args):
            p = subprocess.run([sys.executable, *args], cwd=res, capture_output=True, text=True)
            return p.returncode, p.stdout + p.stderr

        def q(sql):
            con = sqlite3.connect(res / "research.db")
            try:
                return con.execute(sql).fetchall()
            finally:
                con.close()

        run("pipeline/ingest.py", "--init")
        run("pipeline/ingest.py", "--add-source", "survey", "--title", "Survey", "--kind", "survey",
            "--format", "csv", "--key-columns", "rid")
        run("pipeline/ingest.py", "--add-source", "weekly", "--title", "Weekly", "--kind", "usage",
            "--format", "csv", "--key-kind", "row", "--key-columns", "week,region")
        (res / "raw/survey/w1.csv").write_text(
            "rid,q1\nr001,5\nr002,6\nr002,6\ntest01,7\nr003,4\n")
        (res / "raw/weekly/2026-W14.csv").write_text("week,region,sessions\nW14,north,40\nW14,south,35\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("a survey with a repeat and a test row, and a weekly file, load", code == 0)
        kinds = sorted(k for (k,) in q("SELECT kind FROM data_quality"))
        expect("the repeat and the test row are flagged", kinds == ["repeated-key", "test-row"])
        texts = " ".join(d for (d,) in q("SELECT description FROM data_quality"))
        expect("flag descriptions name no row number and no respondent id",
               not re.search(r"\brows?\s+\d+", texts) and "r002" not in texts and "test01" not in texts)
        expect("which rows is kept in the flag's detail",
               q("SELECT detail FROM data_quality WHERE kind = 'repeated-key'") == [("row 3 repeats the respondent id of row 2",)])
        expect("respondent counts leave out the test row and count the repeat once",
               q("SELECT COUNT(DISTINCT record_key) FROM respondent_records WHERE source_id = 'survey'") == [(3,)])

        # A renamed column: refused until mapped, then loaded under the old name.
        (res / "raw/weekly/2026-W15.csv").write_text("week,region,session_count\nW15,north,42\nW15,south,30\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("a renamed column is refused while unmapped", code == 1 and "session_count" in out)
        expect("the refusal loads nothing", q("SELECT COUNT(*) FROM raw_files") == [(2,)])
        code, _ = run("pipeline/manifest.py", "--check")
        expect("the manifest check fails while the renamed file sits unloaded", code == 1)
        run("pipeline/ingest.py", "--map-column", "weekly", "session_count", "sessions")
        code, out = run("pipeline/ingest.py", "--write")
        expect("once mapped, the file loads", code == 0)
        expect("the renamed column loads as the old one (one measure, not two)",
               q("SELECT DISTINCT field FROM records WHERE source_id = 'weekly' ORDER BY field")
               == [("region",), ("sessions",), ("week",)])
        expect("the map is recorded in the database",
               q("SELECT raw_name, canonical_name FROM column_map") == [("session_count", "sessions")])
        (res / "raw/weekly/2026-W16.csv").write_text("week,region\nW16,north\n")
        code, _ = run("pipeline/ingest.py", "--write")
        expect("a file that lacks an earlier column loads with a flag",
               code == 0 and q("SELECT COUNT(*) FROM data_quality WHERE kind = 'missing-column'") == [(1,)])
        code, out = run("pipeline/ingest.py", "--write")
        expect("a second --write with nothing new changes nothing", code == 0 and "nothing new" in out)

        # A file fetched again (.v2) beside the original, sharing keys: refused until a decision names one.
        (res / "raw/survey/w1.v2.csv").write_text("rid,q1\nr001,5\nr003,4\nr005,6\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("a .v2 that shares keys with the original is refused, with no decision", code == 1 and "shares" in out)
        expect("the refusal loads nothing", q("SELECT COUNT(*) FROM raw_files WHERE path LIKE '%v2%'") == [(0,)])
        code, _ = run("pipeline/ingest.py", "--supersede", "raw/survey/w1.csv", "raw/survey/w1.v2.csv")
        expect("--supersede without a decision is refused", code == 1)
        con = sqlite3.connect(res / "research.db")
        with con:
            con.execute("INSERT INTO decisions (decision_id, decided_at, decided_by, decision, reason) VALUES"
                        " ('D-1', '2026-01-05', 'test', 'w1.v2 counts; w1 was cut off', 'The first export stopped early')")
        con.close()
        code, _ = run("pipeline/ingest.py", "--supersede", "raw/survey/w1.csv", "raw/survey/w1.v2.csv", "--decision", "D-1")
        code2, out = run("pipeline/ingest.py", "--write")
        expect("with the decision, the .v2 loads", code == 0 and code2 == 0)
        expect("and only the .v2 counts: the original's rows are taken out",
               q("SELECT f.path, COUNT(r.record_id) FROM raw_files f LEFT JOIN records r ON r.file_id = f.file_id"
                 " WHERE f.source_id = 'survey' GROUP BY f.path ORDER BY f.path")
               == [("raw/survey/w1.csv", 0), ("raw/survey/w1.v2.csv", 3)])
        expect("respondents come from the .v2 alone",
               q("SELECT COUNT(DISTINCT record_key) FROM respondent_records WHERE source_id = 'survey'") == [(3,)])
        expect("the pull records why", "supersedes" in (q("SELECT note FROM ingest_runs ORDER BY run_id DESC LIMIT 1")[0][0] or ""))
        m = (res / "MANIFEST.json").read_text()
        expect("the manifest shows which file supersedes which", '"superseded_by"' in m and "D-1" in m)

        # Original and .v2 arriving together: refused, then only the named one loads.
        (res / "raw/weekly/2026-W20.csv").write_text("week,region,sessions\nW20,north,40\n")
        (res / "raw/weekly/2026-W20.v2.csv").write_text("week,region,sessions\nW20,north,44\n")
        code, _ = run("pipeline/ingest.py", "--write")
        expect("two new files sharing keys in one pull are refused", code == 1)
        run("pipeline/ingest.py", "--supersede", "raw/weekly/2026-W20.csv", "raw/weekly/2026-W20.v2.csv", "--decision", "D-1")
        code, _ = run("pipeline/ingest.py", "--write")
        expect("with the decision, only the named file loads; the other is kept, not loaded",
               code == 0 and q("SELECT path, rows FROM raw_files WHERE path LIKE '%W20%' ORDER BY path")
               == [("raw/weekly/2026-W20.csv", 0), ("raw/weekly/2026-W20.v2.csv", 1)])

        # Keys that rightly recur (a second wave of the same people).
        (res / "raw/survey/w2.csv").write_text("rid,q1\nr001,6\nr005,7\n")
        code, _ = run("pipeline/ingest.py", "--write")
        expect("a second wave of the same people is refused until a decision allows it", code == 1)
        run("pipeline/ingest.py", "--repeat-keys-ok", "survey", "--decision", "D-1")
        code, _ = run("pipeline/ingest.py", "--write")
        expect("with --repeat-keys-ok, the wave loads", code == 0)

        # Cumulative exports: each pull repeats every earlier row.
        for sid in ("cum", "nocum"):
            run("pipeline/ingest.py", "--add-source", sid, "--title", sid, "--kind", "usage", "--format", "csv",
                "--key-kind", "row", "--key-columns", "week")
            (res / f"raw/{sid}/pull_01.csv").write_text("week,orders\nW1,10\n")
        run("pipeline/ingest.py", "--write")
        run("pipeline/ingest.py", "--cumulative", "cum", "--decision", "D-1")
        for sid in ("cum", "nocum"):
            (res / f"raw/{sid}/pull_02.csv").write_text("week,orders\nW1,10\nW2,12\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("a non-cumulative source with overlapping pulls is still refused", code == 1 and "nocum" in out)
        (res / "raw/nocum/pull_02.csv").unlink()
        code, _ = run("pipeline/ingest.py", "--write")

        def counted(sid):
            return q("SELECT f.path, COUNT(r.record_id) FROM raw_files f LEFT JOIN records r ON r.file_id = f.file_id"
                     f" WHERE f.source_id = '{sid}' GROUP BY f.path ORDER BY f.path")
        expect("a cumulative source's new pull supersedes the last on its own; only the latest counts",
               code == 0 and counted("cum") == [("raw/cum/pull_01.csv", 0), ("raw/cum/pull_02.csv", 4)])
        (res / "raw/cum/pull_03.csv").write_text("week,orders\nW1,10\nW2,12\nW3,9\n")
        (res / "raw/cum/pull_04.csv").write_text("week,orders\nW1,10\nW2,12\nW3,9\nW4,11\n")
        code, _ = run("pipeline/ingest.py", "--write")
        expect("two pulls at once: only the later one loads",
               code == 0 and [c for _p, c in counted("cum")] == [0, 0, 0, 8])
        expect("the supersedes rows cite the source's decision",
               q("SELECT COUNT(*) FROM supersedes WHERE old_path LIKE 'raw/cum/%' AND decision_id = 'D-1'") == [(3,)])
        expect("the pull note says it was cumulative",
               "cumulative source" in (q("SELECT note FROM ingest_runs ORDER BY run_id DESC LIMIT 1")[0][0] or ""))
        expect("the manifest shows the chain",
               '"superseded_by": "raw/cum/pull_03.csv (D-1)"' in (res / "MANIFEST.json").read_text())
        (res / "raw/cum/pull_00.csv").write_text("week,orders\nW0,1\n")
        code, _ = run("pipeline/ingest.py", "--write")
        expect("a cumulative pull that sorts before the latest is refused", code == 1)
        (res / "raw/cum/pull_00.csv").unlink()

        # A copy of an earlier pull saved under another name: refused, naming both, with set-aside as the fix.
        w16 = (res / "raw/weekly/2026-W16.csv").read_bytes()
        (res / "raw/weekly/2026-W21.csv").write_bytes(w16)
        code, out = run("pipeline/ingest.py", "--write")
        expect("a pull identical to an earlier one under another name is refused as a copy",
               code == 1 and "copy" in out and "2026-W21.csv" in out and "2026-W16.csv" in out)
        expect("its fix is to set the copy aside and fetch the real pull, not to supersede",
               "--set-aside raw/weekly/2026-W21.csv" in out and "--supersede" not in out and "fetch" in out)
        (res / "raw/weekly/2026-W21.csv").unlink()
        w15 = (res / "raw/weekly/2026-W15.csv").read_bytes()   # its line endings flipped, whatever the system wrote
        (res / "raw/weekly/2026-W22.csv").write_bytes(
            w15.replace(b"\r\n", b"\n") if b"\r\n" in w15 else w15.replace(b"\n", b"\r\n"))
        code, out = run("pipeline/ingest.py", "--write")
        expect("the same rows in different bytes (other line endings) are refused as a copy too",
               code == 1 and "the same rows in a different file" in out and "2026-W15.csv" in out)
        (res / "raw/weekly/2026-W22.csv").unlink()
        (res / "raw/weekly/2026-W23.csv").write_text("week,region,sessions\nW23,north,50\n")
        (res / "raw/weekly/2026-W24.csv").write_text("week,region,sessions\nW23,north,50\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("two new files with the same rows in one pull are refused, naming both",
               code == 1 and "2026-W24.csv" in out and "2026-W23.csv" in out and "--set-aside" in out)
        code, _ = run("pipeline/ingest.py", "--set-aside", "raw/weekly/2026-W24.csv")
        expect("--set-aside without a decision is refused", code == 1)
        run("pipeline/ingest.py", "--set-aside", "raw/weekly/2026-W24.csv", "--decision", "D-1")
        code, out = run("pipeline/ingest.py", "--write")
        expect("once the copy is set aside, the pull loads and the copy is kept, not loaded",
               code == 0 and q("SELECT path, rows FROM raw_files WHERE path LIKE '%W2_.csv' AND path NOT LIKE '%W20%'"
                               " ORDER BY path") == [("raw/weekly/2026-W23.csv", 1), ("raw/weekly/2026-W24.csv", 0)])
        expect("the manifest shows the copy as set aside", '"set_aside"' in (res / "MANIFEST.json").read_text())
        (res / "raw/weekly/2026-W24.v2.csv").write_text("week,region,sessions\nW24,north,47\n")
        code, _ = run("pipeline/ingest.py", "--write")
        expect("the real pull, fetched again beside the copy, loads", code == 0)
        run("pipeline/ingest.py", "--set-aside", "raw/weekly/2026-W14.csv", "--decision", "D-1")
        code, out = run("pipeline/ingest.py", "--write")
        expect("setting aside a file already loaded takes its rows out",
               code == 0 and q("SELECT rows FROM raw_files WHERE path = 'raw/weekly/2026-W14.csv'") == [(0,)]
               and "set aside" in out)

        # Text sources must say how they find people.
        code, out = run("pipeline/ingest.py", "--add-source", "notes", "--title", "Notes", "--kind", "interviews",
                        "--format", "text")
        expect("a text source with no person key is refused, saying why",
               code == 1 and "count as one person" in out and "--person-marker" in out)
        code, out = run("pipeline/ingest.py", "--add-source", "notes", "--title", "Notes", "--kind", "interviews",
                        "--format", "text", "--person-marker", "^## r\\d+")
        expect("a person marker with no group for the id is refused", code == 1 and "exactly one" in out)
        run("pipeline/ingest.py", "--add-source", "notes", "--title", "Notes", "--kind", "interviews",
            "--format", "text", "--person-marker", "^## (r\\d+|test\\d+)")
        (res / "raw/notes/week-1").mkdir()
        (res / "raw/notes/week-2").mkdir()
        (res / "raw/notes/week-1/notes.md").write_text(
            "# Week one\nA note on the week, nobody's words.\n## r01\nLikes the early slot.\n## r02\nWants a reminder.\n"
            "## test01\nTrying the form.\n")
        (res / "raw/notes/week-2/notes.md").write_text(
            "# Week two\n## r01\nCame back; still likes it.\n## r04\nWants a reminder too.\n## r04\nSame person, later.\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("weekly notes with several people per file load, one record per entry",
               code == 0 and q("SELECT COUNT(*) FROM records WHERE source_id = 'notes'") == [(6,)])
        expect("text before the first entry is nobody's and isn't loaded",
               q("SELECT COUNT(*) FROM records WHERE source_id = 'notes' AND value LIKE '%nobody%'") == [(0,)])
        expect("a person id repeated in one file is flagged",
               q("SELECT COUNT(*) FROM data_quality WHERE source_id = 'notes' AND kind = 'repeated-key'") == [(1,)])
        code, out = run("pipeline/ingest.py", "--people", "notes")
        expect("people are counted by id across files, a test entry out (3, not 2 files or 6 entries)",
               code == 0 and "people in 'notes': 3 " in out)
        code, out = run("pipeline/ingest.py", "--people", "weekly")
        expect("a person count is refused for a source with no person key, saying why",
               code == 1 and "no person key" in out and "would count rows" in out)
        con = sqlite3.connect(res / "research.db")
        with con:
            con.execute("INSERT INTO codes (code_id, name, definition, added_at) VALUES (1, 'reminder', 'Asks for a reminder', 'x')")
            for rid in [r for (r,) in con.execute("SELECT record_id FROM records WHERE source_id = 'notes'"
                                                   " AND (value LIKE '%reminder%' OR value LIKE '%later%')")]:
                con.execute("INSERT INTO coded_segments (record_id, code_id, excerpt, coded_by, coded_at)"
                            " SELECT record_id, 1, substr(value, 1, 6), 'test', 'x' FROM records WHERE record_id = ?", (rid,))
        con.close()
        expect("themes are counted by person across files, not by file or entry (2 people, 3 mentions, base 3)",
               q("SELECT respondents, mentions, base FROM code_counts WHERE source_id = 'notes'") == [(2, 3, 3)])
        (res / "raw/notes/week-3").mkdir()
        (res / "raw/notes/week-3/notes.md").write_text("# Week three\nNo entries typed up yet.\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("a notes file with no entry the marker finds is refused", code == 1 and "no entry" in out)
        (res / "raw/notes/week-3/notes.md").write_text((res / "raw/notes/week-2/notes.md").read_text())
        code, out = run("pipeline/ingest.py", "--write")
        expect("a notes file that copies an earlier week is refused as a copy, naming both",
               code == 1 and "week-3/notes.md" in out and "week-2/notes.md" in out)
        (res / "raw/notes/week-3/notes.md").unlink()
        (res / "raw/notes/week-3").rmdir()
        run("pipeline/ingest.py", "--add-source", "briefs", "--title", "Briefs", "--kind", "desk", "--format", "text",
            "--key-kind", "row")
        for sub in ("a", "b"):
            (res / f"raw/briefs/{sub}").mkdir()
            (res / f"raw/briefs/{sub}/brief.md").write_text(f"Brief {sub}: costs rise.\n")
        code, _ = run("pipeline/ingest.py", "--write")
        expect("text files that hold no people are keyed by their path, so two brief.md files stay two",
               code == 0 and q("SELECT COUNT(DISTINCT record_key) FROM records WHERE source_id = 'briefs'") == [(2,)])
        code, out = run("pipeline/ingest.py", "--people", "briefs")
        expect("and a person count of them is refused", code == 1 and "would count files" in out)
        con = sqlite3.connect(res / "research.db")
        with con:
            con.execute("INSERT INTO coded_segments (record_id, code_id, excerpt, coded_by, coded_at)"
                        " SELECT record_id, 1, 'costs rise', 'test', 'x' FROM records WHERE source_id = 'briefs'")
        con.close()
        expect("their themes are counted by file, never as people",
               q("SELECT counted_by, units, base FROM code_counts_by_key WHERE source_id = 'briefs'") == [("file", 2, 2)]
               and q("SELECT COUNT(*) FROM code_counts WHERE source_id = 'briefs'") == [(0,)])
        code, _ = run("pipeline/manifest.py", "--check")
        expect("the manifest check passes after the loads", code == 0)

        # Only the id marks a test entry: an A/B arm or an answer that says "test" is a real person's.
        run("pipeline/ingest.py", "--add-source", "ab", "--title", "A/B survey", "--kind", "survey", "--format", "csv",
            "--key-columns", "rid")
        (res / "raw/ab/wave1.csv").write_text(
            "rid,arm,comment\nr101,test,Test drive was great\nr102,control,Fine\nr103,Test,Testing the new flow\n"
            "greatest.fan@example.com,control,ok\nlatest42,control,ok\ntest02,control,\nqaTest03,control,\n")
        code, out = run("pipeline/ingest.py", "--write")
        code2, people = run("pipeline/ingest.py", "--people", "ab")
        expect("an A/B arm or a comment that says test leaves nobody out; only the test id does (5 people)",
               code == 0 and code2 == 0 and "people in 'ab': 5 " in people and "2 left out" in people)
        expect("an id with 'test' inside a longer word (latest42, greatest.fan@...) isn't a test entry; qaTest03 is",
               q("SELECT record_key FROM data_quality WHERE source_id = 'ab' AND kind = 'test-row' ORDER BY record_key")
               == [("qaTest03",), ("test02",)])
        tv = q("SELECT excludes, detail, description FROM data_quality WHERE source_id = 'ab' AND kind = 'test-value'"
               " ORDER BY description")
        expect("each column that reads like a test entry is flagged once for review, counted, ids in the detail only",
               [(e, d) for e, d, _x in tv] == [(0, "ids r101, r103"), (0, "ids r101, r103")]
               and "column 'arm' reads like a test entry" in out and "column 'comment'" in out
               and not any("r101" in x or re.search(r"\brows?\s+\d", x) for _e, _d, x in tv))
        expect("the flag's fix names the source", all("--source ab " in x for _e, _d, x in tv))
        # Cells the id rule can never catch (numbered ids): a review flag for each, nobody left out.
        run("pipeline/ingest.py", "--add-source", "qx", "--title", "Numbered export", "--kind", "survey",
            "--format", "csv", "--key-columns", "ResponseId")
        (res / "raw/qx/export.csv").write_text(
            "ResponseId,Name,Email,Note\n5001,Test User,test@example.com,\n5002,Ana,qa+test@company.com,"
            "TEST - please ignore\n5003,Bo,bo@example.com,Great\n5004,Cy,cy@example.com,Fine\n")
        code, out = run("pipeline/ingest.py", "--write")
        code2, people = run("pipeline/ingest.py", "--people", "qx")
        expect("Test User, test@example.com, qa+test@... and 'TEST - please ignore' each raise a review flag",
               code == 0 and q("SELECT detail FROM data_quality WHERE source_id = 'qx' AND kind = 'test-value'"
                               " ORDER BY description") == [("ids 5001, 5002",), ("ids 5001",), ("ids 5002",)])
        expect("and nobody is left out for them (4 people)", "people in 'qx': 4 " in people)
        # Email ids: a test entry only when the part before @ is test or dummy.
        run("pipeline/ingest.py", "--add-source", "em", "--title", "Email-keyed", "--kind", "survey",
            "--format", "csv", "--key-columns", "email")
        (res / "raw/em/list.csv").write_text(
            "email,q1\nmaria.testa@gmail.com,5\njohn.tester@outlook.com,4\nl.dummy-smith@x.com,3\nattest@x.com,2\n"
            "a@testo.de,1\ntest+qa@x.com,5\ntest2@x.com,4\n")
        run("pipeline/ingest.py", "--write")
        expect("email ids: maria.testa@, john.tester@, l.dummy-smith@, attest@, a@testo.de count; test+qa@ and test2@ don't",
               q("SELECT record_key FROM data_quality WHERE source_id = 'em' AND kind = 'test-row' ORDER BY record_key")
               == [("test+qa@x.com",), ("test2@x.com",)])

        # A CSV that isn't UTF-8 (Excel's plain CSV on Windows): refused plainly, never a traceback.
        run("pipeline/ingest.py", "--add-source", "win", "--title", "Windows export", "--kind", "survey",
            "--format", "csv", "--key-columns", "rid")
        (res / "raw/win/export.csv").write_bytes("rid,city\r\nr201,Montr\u00e9al\r\nr202,K\u00f6ln\r\n".encode("cp1252"))
        code, out = run("pipeline/ingest.py", "--write")
        expect("a cp1252 CSV is refused plainly, naming the file and the fix, with no traceback",
               code == 1 and "raw/win/export.csv isn't saved as UTF-8" in out and "CSV UTF-8" in out
               and "Traceback" not in out)
        expect("the refusal loads nothing", q("SELECT COUNT(*) FROM raw_files WHERE source_id = 'win'") == [(0,)])
        code, out = run("pipeline/manifest.py", "--check")
        expect("the manifest check names the unloaded file, sending the user to ingest (whose refusal has the fix)",
               code == 1 and "raw/win/export.csv arrived but isn't loaded" in out)
        (res / "raw/win/export.csv").unlink()
        (res / "raw/win/export-utf8.csv").write_bytes("rid,city\r\nr201,Montr\u00e9al\r\nr202,K\u00f6ln\r\n".encode("utf-8-sig"))
        code, _ = run("pipeline/ingest.py", "--write")
        code2, _ = run("pipeline/manifest.py", "--check")
        expect("following the fix (a UTF-8 copy in its place) loads it, accents intact, and the check passes: no loop",
               code == 0 and code2 == 0 and q("SELECT value FROM records WHERE record_key = 'r201'") == [("Montr\u00e9al",)])
        (res / "raw/win/export-2.csv").write_bytes("rid,city\nr203,Lyon\n".encode("utf-16"))
        code, out = run("pipeline/ingest.py", "--write")
        expect("a UTF-16 file (Excel's Unicode text) is refused plainly too",
               code == 1 and "UTF-16" in out and "Traceback" not in out)
        (res / "raw/win/export-2.csv").unlink()
        (res / "raw/win/export-3.csv").write_text("rid,city\nr204," + "x" * 200000 + "\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("a 200,000-character answer loads (over the csv module's usual limit): never a refusal no re-export fixes",
               code == 0 and q("SELECT length(value) FROM records WHERE record_key = 'r204'") == [(200000,)])
        (res / "raw/win/export-4.csv").write_text('rid,city\nr205,"Lyon\nr206,Nice\nr207,Metz\n')
        code, out = run("pipeline/ingest.py", "--write")
        expect("a quote that never closes is refused, saying where, not loaded as one person who swallowed the rest",
               code == 1 and "never closes" in out and "near line" in out and "Traceback" not in out
               and q("SELECT COUNT(*) FROM records WHERE record_key IN ('r205', 'r206', 'r207')") == [(0,)])
        (res / "raw/win/export-4.csv").unlink()
        (res / "raw/win/export-5.csv").write_bytes(b'rid,city\nr208,"He said ""hi""\nthen left"\nr209,""\n')
        code, _ = run("pipeline/ingest.py", "--write")
        expect("well-formed quoting (escaped quotes, a line break inside a cell) still loads every row",
               code == 0 and q("SELECT value FROM records WHERE record_key = 'r208'") == [('He said "hi"\nthen left',)]
               and q("SELECT COUNT(*) FROM records WHERE record_key = 'r209'") == [(1,)])
        (res / "raw/win/export-6.csv").write_text("rid;city\nr210;Lyon\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("a semicolon-separated file is refused naming the separator, not as a missing key column",
               code == 1 and "semicolons" in out and "Google Sheets" in out and "map it" not in out)
        (res / "raw/win/export-6.csv").unlink()
        (res / "raw/win/export-7.csv").write_text("rid\tcity\nr211\tNice\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("a tab-separated file is refused the same way", code == 1 and "with tabs" in out)
        (res / "raw/win/export-7.csv").unlink()
        (res / "raw/win/export-8.csv").write_bytes(b"rid,city\nr212,Ly\x00on\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("a file with NUL bytes is refused the same way on every Python version",
               code == 1 and "NUL bytes" in out and "Traceback" not in out)
        (res / "raw/win/export-8.csv").unlink()
        global ROOT
        limit, root = csv.field_size_limit(10), ROOT   # in this process only: make the reader fail on purpose
        ROOT = res   # paths are named relative to the scratch project (it may sit on another drive)
        try:
            read_csv(res / "raw/win/export-3.csv", ["rid"], "respondent")
            expect("a file the csv reader can't parse is refused plainly", False)
        except Refusal as r:
            expect("a file the csv reader can't parse is refused plainly", "can't be read as CSV" in r.problem)
        except Exception as e:
            expect(f"a file the csv reader can't parse is refused plainly (crashed: {type(e).__name__})", False)
        finally:
            csv.field_size_limit(limit)
            ROOT = root
        (res / "raw/notes/week-4").mkdir()
        (res / "raw/notes/week-4/notes.md").write_bytes("## r09\nPr\u00e9f\u00e8re le matin.\n".encode("cp1252"))
        code, out = run("pipeline/ingest.py", "--write")
        expect("a text file that isn't UTF-8 is refused plainly", code == 1 and "isn't saved as UTF-8" in out
               and "Traceback" not in out)
        (res / "raw/notes/week-4/notes.md").unlink()
        (res / "raw/notes/week-4").rmdir()

        # Plain-number ids: the export's check can't tell them from counts, so the source is flagged once.
        run("pipeline/ingest.py", "--add-source", "nums", "--title", "Numbered survey", "--kind", "survey",
            "--format", "csv", "--key-columns", "ResponseId")
        (res / "raw/nums/pull-1.csv").write_text("ResponseId,q1\n1001,5\n1002,4\n")
        code, out = run("pipeline/ingest.py", "--write")
        expect("a respondent source whose ids are plain numbers is flagged at load, naming no id",
               code == 0 and "plain numbers" in out and "1001" not in
               " ".join(d for (d,) in q("SELECT description FROM data_quality WHERE kind = 'plain-ids'")))
        (res / "raw/nums/pull-2.csv").write_text("ResponseId,q1\n1003,5\n")
        run("pipeline/ingest.py", "--write")
        expect("once per source, not once per pull",
               q("SELECT COUNT(*) FROM data_quality WHERE kind = 'plain-ids' AND source_id = 'nums'") == [(1,)])
        expect("ids with a letter in them raise no such flag",
               q("SELECT DISTINCT source_id FROM data_quality WHERE kind = 'plain-ids' ORDER BY source_id")
               == [("nums",), ("qx",)])

        # A decision that doesn't exist is named as the cause, never as a database error.
        for args in (("--map-column", "weekly", "visits", "visits", "--decision", "D-99"),
                     ("--supersede", "raw/nums/pull-1.csv", "raw/nums/pull-2.csv", "--decision", "D-99"),
                     ("--set-aside", "raw/nums/pull-2.csv", "--decision", "D-99"),
                     ("--repeat-keys-ok", "nums", "--decision", "D-99"),
                     ("--cumulative", "nums", "--decision", "D-99")):
            code, out = run("pipeline/ingest.py", *args)
            expect(f"{args[0]} citing a missing decision names it (D-99), not a FOREIGN KEY error",
                   code == 1 and "decision D-99 isn't in the decisions table" in out and "FOREIGN" not in out)
        code, out = run("pipeline/ingest.py", "--map-column", "weekly", "session_count", "visits", "--decision", "D-1")
        expect("a column mapped twice is refused, saying so", code == 1 and "already mapped" in out)
        code, _ = run("pipeline/manifest.py", "--check")
        expect("the manifest check passes after these loads too", code == 0)
        expect("nothing is left outside the project folder (no stray file beside a folder named with '#')",
               sorted(os.listdir(tmp)) == [odd] and sorted(os.listdir(tmp / odd)) == ["research"])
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
    ap.add_argument("--init", action="store_true", help="create research.db from schema.sql")
    ap.add_argument("--write", action="store_true", help="load new raw files (default is a dry run)")
    ap.add_argument("--note", help="with --write: why this pull matters (a file fetched again, say, citing its decision)")
    ap.add_argument("--self-test", action="store_true", help="prove the loading rules in a scratch copy")
    ap.add_argument("--add-source", metavar="ID",
                    help="register a source whose files go in raw/ID/, made here (or in --path, where nothing is made)")
    ap.add_argument("--title", help="with --add-source: a short name")
    ap.add_argument("--kind", choices=KINDS, help="with --add-source")
    ap.add_argument("--format", choices=FORMATS, help="with --add-source; 'files' keeps material that isn't data")
    ap.add_argument("--key-kind", choices=KEY_KINDS,
                    help="with --add-source: 'respondent' (one row per person, the default for csv) or 'row' "
                         "(rows keyed by labels; for text, files that hold no people)")
    ap.add_argument("--key-columns", help="with --add-source, csv only: the key column, or for --key-kind row a comma-separated list")
    ap.add_argument("--person-marker", metavar="REGEX",
                    help="with --add-source, text only: several people per file; each entry starts on a line REGEX "
                         "matches, and its one group is the person's id")
    ap.add_argument("--one-person-per-file", action="store_true",
                    help="with --add-source, text only: each file is one person, named by their id (r014.txt)")
    ap.add_argument("--description", help="with --add-source: one sentence on what the source is")
    ap.add_argument("--path", help="with --add-source: an existing folder where this data arrives, relative to the research folder")
    ap.add_argument("--map-column", nargs=3, metavar=("ID", "OLD", "NEW"), help="load column OLD of source ID as NEW")
    ap.add_argument("--decision", help="with --map-column, --supersede, --set-aside, --repeat-keys-ok or --cumulative: "
                                       "the D-n decision behind it")
    ap.add_argument("--supersede", nargs=2, metavar=("OLD_PATH", "NEW_PATH"),
                    help="NEW_PATH counts and OLD_PATH doesn't (paths as raw_files lists them)")
    ap.add_argument("--set-aside", metavar="PATH",
                    help="PATH doesn't count and replaces nothing: a copy of an earlier pull under another name")
    ap.add_argument("--people", metavar="ID", help="how many people source ID holds; refuses for a source with no person key")
    ap.add_argument("--repeat-keys-ok", metavar="ID", help="source ID's keys rightly recur across files")
    ap.add_argument("--cumulative", metavar="ID", help="source ID is exported cumulatively; each pull supersedes the last")
    a = ap.parse_args(argv)
    try:
        if a.self_test:
            return self_test()
        if a.init:
            cmd_init()
        elif a.add_source:
            missing = [f"--{n}" for n in ("title", "kind", "format") if not getattr(a, n)]
            if missing:
                raise Refusal(f"--add-source needs {', '.join(missing)}", "add them and run again")
            cmd_add_source(a)
        elif a.map_column:
            cmd_map_column(a)
        elif a.people:
            return cmd_people(a.people)
        elif a.supersede or a.set_aside or a.repeat_keys_ok or a.cumulative:
            if not a.decision:
                raise Refusal("this needs --decision D-n: which file counts, or why keys recur, is a decision",
                              "record the decision in the decisions table, then add --decision D-n")
            if a.supersede:
                return cmd_supersede(a)
            if a.set_aside:
                return cmd_set_aside(a)
            if a.cumulative:
                return cmd_source_setting("cumulative_sources", a.cumulative, a.decision,
                                          "is cumulative: each new pull supersedes the previous one")
            return cmd_source_setting("key_repeat_ok", a.repeat_keys_ok, a.decision,
                                      "may repeat keys across files")
        else:
            return cmd_ingest(a.write, a.note)
    except Refusal as r:
        print(f"REFUSING: {r.problem}\n  Fix: {r.fix}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
