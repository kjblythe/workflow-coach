-- Research database schema (SQLite).
--
-- One database is the single source of truth. Two layers live in it:
--
--   Derived  (rebuilt from raw/ by pipeline/ingest.py; never edited by hand)
--            sources' file list, raw_files, ingest_runs, records
--   Curated  (written by analysis scripts and by Claude on the user's say-so; backed up before change)
--            sources, column_map, kept_rows, set_aside, codes, coded_segments, bases, results, means,
--            filters, data_quality, decisions, definitions
--
-- Rules the schema enforces where SQLite can:
--   * a key counts once in each file: a repeated key keeps one row (view counted_records);
--   * every percentage is stored with its base (results.pct is computed from numerator and base);
--   * every average is stored with its n and the blanks left out (means.mean is computed from total and n);
--   * qualitative themes are counted by person, not by mention (view code_counts), and only in a source
--     with a person key; a source without one is counted by file or row, never as people (code_counts_by_key);
--   * a filter records the row count before and after, so a filter that changed nothing shows.
--
-- Apply with:  python3 pipeline/ingest.py --init

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------- derived layer

-- One row per source of data: a survey, a set of interviews, a usage log, a desk-research tracker.
-- A source's files live in raw/<source_id>/ (the inbox), or, when the project already has a folder where
-- this data arrives (a pulls/ folder, say), in that folder: path names it, relative to the research
-- folder ('../pulls'), and NULL means raw/<source_id>/. Register one with:
--   python3 pipeline/ingest.py --add-source
--
-- The record key says what one row of a source is, and is set per source:
--   key_kind 'respondent'  one row per person (a survey, interviews). key_columns names the one column
--                          that says who answered. Keys are personal: the export never shows them, and
--                          a repeated key is flagged as a repeated respondent id.
--   key_kind 'row'         rows keyed by something that isn't a person: a week, a region, a channel, a
--                          brand, or several of these together (key_columns 'week,region'). Keys are
--                          ordinary labels, and a repeated key is flagged as a repeated row.
-- format 'text' finds its people in one of two ways, chosen when the source is registered:
--   person_marker set   several people per file (weekly interview notes): each entry starts on a line the
--                       marker matches, and the marker's id is the person's key, so people are counted by id
--                       across files, never as files;
--   person_marker NULL  one person per file, the file named by their id (r014.txt), for key_kind 'respondent';
--                       for key_kind 'row' the files hold no people (documents), and each file is its own key.
-- format 'files' keeps material that isn't data (a questionnaire, a brief): checksummed in raw_files, never
-- loaded into records.
CREATE TABLE IF NOT EXISTS sources (
    source_id         TEXT PRIMARY KEY CHECK (source_id GLOB '[a-z0-9]*' AND source_id NOT GLOB '*[^a-z0-9_-]*'),
    title             TEXT NOT NULL,
    kind              TEXT NOT NULL CHECK (kind IN ('survey', 'interviews', 'usage', 'desk', 'other')),
    format            TEXT NOT NULL CHECK (format IN ('csv', 'text', 'files')),
    key_kind          TEXT DEFAULT 'respondent' CHECK (key_kind IN ('respondent', 'row')),  -- NULL for 'files'
    key_columns       TEXT,          -- csv only: the key column, or for key_kind 'row' a comma-separated list
    person_marker     TEXT,          -- text only: a regular expression with one group, the person's id
    description       TEXT,
    path              TEXT,          -- where its files live, relative to the research folder; NULL = raw/<source_id>
    added_at          TEXT NOT NULL,
    CHECK (format <> 'csv' OR key_columns IS NOT NULL),
    CHECK ((format = 'files') = (key_kind IS NULL)),
    CHECK (key_kind = 'row' OR key_columns IS NULL OR instr(key_columns, ',') = 0),
    CHECK (person_marker IS NULL OR (format = 'text' AND key_kind = 'respondent'))
);

-- Each time ingest.py --write runs and finds something new, it records one run.
-- A "pull" in the dashboard is one run: everything that arrived together. note says why, when it matters
-- (ingest.py --write --note "...", e.g. a file fetched again under a new name, citing its decision);
-- MANIFEST.json shows it beside each file of the run.
CREATE TABLE IF NOT EXISTS ingest_runs (
    run_id       INTEGER PRIMARY KEY,
    started_at   TEXT NOT NULL,
    finished_at  TEXT,
    files_added  INTEGER NOT NULL DEFAULT 0,
    rows_added   INTEGER NOT NULL DEFAULT 0,
    note         TEXT
);

-- The manifest of raw files. raw/ is never edited: a file whose checksum changes after ingest
-- makes ingest.py and manifest.py --check refuse. content_sha256 is a hash of what the file put in the
-- database (its records' key, field and value, sorted), taken by ingest.py when it loads the file;
-- manifest.py --check recomputes it from records, so a value changed in the database by hand fails
-- the check, naming the file. Only ingest.py writes it; manifest.py --write copies it, never recomputes.
CREATE TABLE IF NOT EXISTS raw_files (
    file_id      INTEGER PRIMARY KEY,
    source_id    TEXT NOT NULL REFERENCES sources(source_id),
    run_id       INTEGER NOT NULL REFERENCES ingest_runs(run_id),
    path         TEXT NOT NULL UNIQUE,     -- relative to the research folder, e.g. raw/survey/wave1.csv
    sha256       TEXT NOT NULL,
    bytes        INTEGER NOT NULL,
    rows         INTEGER NOT NULL CHECK (rows >= 0),   -- 0 only for a 'files' source (kept, not loaded)
    ingested_at  TEXT NOT NULL,
    content_sha256 TEXT                    -- what it loaded, as above; NULL only in a database made before it
);

-- Every answer or passage, one per row, in long form: which row (its key), which field, what it says.
-- Survey: one record per respondent per question. Interview transcript: one record per file, or, with a
-- person marker, one per entry (row_number is the entry's place in the file, record_key the person's id).
-- Weekly usage by region: one record per week-and-region row per column.
CREATE TABLE IF NOT EXISTS records (
    record_id     INTEGER PRIMARY KEY,
    file_id       INTEGER NOT NULL REFERENCES raw_files(file_id),
    source_id     TEXT NOT NULL REFERENCES sources(source_id),
    row_number    INTEGER NOT NULL,        -- 1-based data row in the raw file
    record_key    TEXT NOT NULL,           -- the source's key: a respondent id ('r014'), or for key_kind 'row'
                                           -- the key columns' values joined by ' | ' ('2026-W14 | north');
                                           -- '' when the raw row had none (ingest raises a data-quality flag)
    field         TEXT NOT NULL,           -- for key_kind 'row', the key columns are also kept as fields
    value         TEXT,
    UNIQUE (file_id, row_number, field)
);
CREATE INDEX IF NOT EXISTS records_by_key ON records (source_id, record_key);
CREATE INDEX IF NOT EXISTS records_by_field ON records (source_id, field);
CREATE INDEX IF NOT EXISTS records_by_file_key ON records (file_id, record_key, row_number);

-- ---------------------------------------------------------------- curated layer

-- Which file counts when two files of one source share keys (a file fetched again as .v2 beside the
-- original). ingest.py refuses a file whose keys repeat another file's until a row here names which
-- counts: old_path is kept and checksummed but its records are not loaded (or are taken out, if it
-- was loaded), new_path loads. The decision says why; MANIFEST.json shows the pair.
-- Add one with: python3 pipeline/ingest.py --supersede OLD_PATH NEW_PATH --decision D-n
CREATE TABLE IF NOT EXISTS supersedes (
    old_path     TEXT PRIMARY KEY,         -- as in raw_files.path, e.g. raw/weekly/pull_2026-04-06.csv
    new_path     TEXT NOT NULL,
    decision_id  TEXT NOT NULL REFERENCES decisions(decision_id),
    added_at     TEXT NOT NULL,
    CHECK (old_path <> new_path)
);

-- Files that don't count and replace nothing: a pull that is a copy of an earlier, different-named pull
-- (the same rows saved under the wrong week's name). ingest.py refuses such a copy and names both files;
-- the decision says it is a copy, and the real pull, fetched again, goes in beside it as a new file. The
-- copy stays in the inbox and the manifest, checksummed, with no records loaded (taken out, if it was).
-- Add one with: python3 pipeline/ingest.py --set-aside PATH --decision D-n
CREATE TABLE IF NOT EXISTS set_aside (
    path         TEXT PRIMARY KEY,         -- as in raw_files.path
    decision_id  TEXT NOT NULL REFERENCES decisions(decision_id),
    added_at     TEXT NOT NULL
);

-- Which row counts when a key repeats within one file (a respondent who sent the form twice, a week and
-- region listed twice). The view counted_records keeps one row per key in each file: the row named here,
-- else the earliest. Either way a decision says which: export.py refuses while a repeated-key flag is
-- open, and flag.py resolve closes one only with --decision (adding --keep-row N writes the row here).
CREATE TABLE IF NOT EXISTS kept_rows (
    file_id      INTEGER NOT NULL REFERENCES raw_files(file_id),
    record_key   TEXT NOT NULL,
    row_number   INTEGER NOT NULL,         -- the 1-based data row that counts, as in records.row_number
    decision_id  TEXT NOT NULL REFERENCES decisions(decision_id),
    added_at     TEXT NOT NULL,
    PRIMARY KEY (file_id, record_key)
);

-- Sources exported cumulatively: each pull repeats every earlier row. For these, ingest.py makes each
-- new pull supersede the previous one (by file name order) on its own, writing the supersedes row with
-- this decision, so only the latest pull counts. Set once with:
--   python3 pipeline/ingest.py --cumulative SOURCE --decision D-n
CREATE TABLE IF NOT EXISTS cumulative_sources (
    source_id    TEXT PRIMARY KEY REFERENCES sources(source_id),
    decision_id  TEXT NOT NULL REFERENCES decisions(decision_id),
    added_at     TEXT NOT NULL
);

-- Sources whose keys rightly recur across files (the same person answering every wave). For these,
-- ingest.py loads a repeated key from another file instead of refusing it; the decision says why.
-- Add one with: python3 pipeline/ingest.py --repeat-keys-ok SOURCE --decision D-n
CREATE TABLE IF NOT EXISTS key_repeat_ok (
    source_id    TEXT PRIMARY KEY REFERENCES sources(source_id),
    decision_id  TEXT NOT NULL REFERENCES decisions(decision_id),
    added_at     TEXT NOT NULL
);

-- Renamed columns, per source: a file's column raw_name is loaded as canonical_name. A column that maps
-- to itself is a new column accepted on purpose. ingest.py refuses a file with a column that earlier files
-- of its source didn't have and that has no row here, so a rename never silently splits one measure
-- into two fields. Add one with: python3 pipeline/ingest.py --map-column SOURCE RAW_NAME CANONICAL_NAME
CREATE TABLE IF NOT EXISTS column_map (
    source_id       TEXT NOT NULL REFERENCES sources(source_id),
    raw_name        TEXT NOT NULL,
    canonical_name  TEXT NOT NULL,
    decision_id     TEXT REFERENCES decisions(decision_id),
    added_at        TEXT NOT NULL,
    PRIMARY KEY (source_id, raw_name)
);

-- The codebook for qualitative data.
CREATE TABLE IF NOT EXISTS codes (
    code_id      INTEGER PRIMARY KEY,
    name         TEXT NOT NULL UNIQUE,
    definition   TEXT NOT NULL,            -- when to apply it, in one or two sentences
    parent_id    INTEGER REFERENCES codes(code_id),
    added_at     TEXT NOT NULL,
    decision_id  TEXT REFERENCES decisions(decision_id)
);

-- A code applied to a passage. The excerpt must appear word for word in the record's value;
-- export.py refuses to write while any excerpt doesn't (the verbatim check).
CREATE TABLE IF NOT EXISTS coded_segments (
    segment_id   INTEGER PRIMARY KEY,
    record_id    INTEGER NOT NULL REFERENCES records(record_id),
    code_id      INTEGER NOT NULL REFERENCES codes(code_id),
    excerpt      TEXT NOT NULL CHECK (length(excerpt) > 0),
    coded_by     TEXT NOT NULL,            -- 'claude' or the person's initials
    coded_at     TEXT NOT NULL,
    note         TEXT
);

-- The groups or totals percentages are taken out of. Name each one, say who or what is in it, and never
-- mix two. For a respondent-keyed source a base is a group of people; for row-keyed data it is the rows or
-- units a share is computed over (all mentions that week, across every brand).
CREATE TABLE IF NOT EXISTS bases (
    base_id      TEXT PRIMARY KEY,         -- e.g. 'all-completes', 'answered-q7'
    n            INTEGER NOT NULL CHECK (n > 0),
    definition   TEXT NOT NULL,            -- who is in it, in plain words
    decision_id  TEXT REFERENCES decisions(decision_id),
    computed_at  TEXT NOT NULL
);

-- Every reported number. A percentage is never stored alone: pct is computed from numerator and base.
CREATE TABLE IF NOT EXISTS results (
    result_id    TEXT PRIMARY KEY,         -- stable name, e.g. 'q7-top-two-box'
    label        TEXT NOT NULL,            -- what it means, in plain words
    numerator    INTEGER NOT NULL CHECK (numerator >= 0),
    base_id      TEXT NOT NULL REFERENCES bases(base_id),
    base         INTEGER NOT NULL CHECK (base > 0),
    pct          REAL GENERATED ALWAYS AS (ROUND(100.0 * numerator / base, 1)) STORED,
    source_id    TEXT REFERENCES sources(source_id),
    filter_id    TEXT REFERENCES filters(filter_id),
    computed_by  TEXT NOT NULL,            -- the script that wrote it, e.g. pipeline/analyze_q7.py
    computed_at  TEXT NOT NULL,
    data_seen    TEXT,                     -- the source's data as the script read it: manifest.source_fingerprint;
                                           -- an analysis --check compares it with the data now (README)
    CHECK (numerator <= base)
);

-- Every reported average (a mean rating, say). Like a percentage it is never stored alone: mean is
-- computed from total (the sum of the values averaged) and n (how many values), and blanks_excluded says
-- how many in the base gave no value. Blanks are left out, never counted as zero: n + blanks_excluded is
-- the base. Write rows with pipeline/means.py (record_mean), which refuses a blank typed as zero on a scale
-- that has none, and an average from a source that gives no n. blanks_excluded is NULL only when the
-- source itself gave averages with their counts (a dashboard export), so its blanks can't be seen; then n
-- is the base. Never compute an average with SQL AVG over records: CAST('' AS REAL) is 0.
CREATE TABLE IF NOT EXISTS means (
    mean_id          TEXT PRIMARY KEY,     -- stable name, e.g. 'q4-ease-mean'
    label            TEXT NOT NULL,        -- what it means, in plain words
    total            REAL NOT NULL,
    n                INTEGER NOT NULL CHECK (n > 0),
    mean             REAL GENERATED ALWAYS AS (ROUND(total / n, 2)) STORED,
    blanks_excluded  INTEGER CHECK (blanks_excluded >= 0),
    base_id          TEXT NOT NULL REFERENCES bases(base_id),
    base             INTEGER NOT NULL CHECK (base > 0),
    scale_min        REAL,                 -- the scale's lowest and highest points (1 and 7), when it has them
    scale_max        REAL,
    source_id        TEXT REFERENCES sources(source_id),
    filter_id        TEXT REFERENCES filters(filter_id),
    computed_by      TEXT NOT NULL,
    computed_at      TEXT NOT NULL,
    data_seen        TEXT,                 -- as in results
    CHECK (blanks_excluded IS NULL OR n + blanks_excluded = base),
    CHECK (blanks_excluded IS NOT NULL OR n = base),
    CHECK (scale_min IS NULL OR total >= scale_min * n),
    CHECK (scale_max IS NULL OR total <= scale_max * n)
);

-- Every filter or exclusion applied, with the count before and after.
-- A filter whose counts match changed nothing: export.py refuses unless no_change_ok = 1
-- and decision_id names the decision that says why (an acknowledgement without one still refuses).
CREATE TABLE IF NOT EXISTS filters (
    filter_id     TEXT PRIMARY KEY,        -- e.g. 'exclude-speeders'
    description   TEXT NOT NULL,           -- the rule, in plain words
    applies_to    TEXT NOT NULL,           -- source_id or base_id it narrows
    rows_before   INTEGER NOT NULL CHECK (rows_before >= 0),
    rows_after    INTEGER NOT NULL CHECK (rows_after >= 0),
    no_change_ok  INTEGER NOT NULL DEFAULT 0 CHECK (no_change_ok IN (0, 1)),
    decision_id   TEXT REFERENCES decisions(decision_id),
    applied_at    TEXT NOT NULL,
    CHECK (rows_after <= rows_before)
);

-- Data-quality flags: anything odd in the data, numbered DQ-1, DQ-2, ... Never deleted; closed with a resolution.
-- Raised by ingest.py at load, or by pipeline/flag.py for anything found later.
-- description is exported: it names no respondent id and no row number (the export refuses either).
-- detail and record_key hold the row-level evidence (which rows, which key) and are never exported.
-- excludes = 1 leaves record_key out of respondent counts (view respondent_records): ingest sets it for
-- a test row; flag.py resolve --include clears it. file_id is the file ingest found the problem in.
-- An open repeated-key flag makes export.py refuse until a decision says which row counts.
CREATE TABLE IF NOT EXISTS data_quality (
    flag_id      TEXT PRIMARY KEY CHECK (flag_id GLOB 'DQ-[0-9]*'),
    source_id    TEXT REFERENCES sources(source_id),
    record_id    INTEGER REFERENCES records(record_id),
    kind         TEXT NOT NULL DEFAULT 'other',  -- repeated-key, blank-key, test-row, test-value, plain-ids, ragged-row, missing-column, other
    severity     TEXT NOT NULL DEFAULT 'medium' CHECK (severity IN ('high', 'medium', 'low')),
    description  TEXT NOT NULL,
    detail       TEXT,                     -- row-level evidence; never exported
    record_key   TEXT,                     -- the key the flag is about; never exported
    file_id      INTEGER REFERENCES raw_files(file_id),  -- the file it was found in; NULL for one raised by hand
    excludes     INTEGER NOT NULL DEFAULT 0 CHECK (excludes IN (0, 1)),
    raised_by    TEXT NOT NULL,            -- 'ingest', 'claude' or the person's initials
    raised_at    TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'closed')),
    resolution   TEXT,
    decision_id  TEXT REFERENCES decisions(decision_id),
    closed_at    TEXT,
    CHECK (status = 'open' OR (resolution IS NOT NULL AND closed_at IS NOT NULL)),
    CHECK (excludes = 0 OR record_key IS NOT NULL)
);

-- Decisions about the data: who is in a base, what a filter removes, how a code is applied.
-- Numbered D-1, D-2, ... Never edited after the fact: a later decision supersedes an earlier one.
CREATE TABLE IF NOT EXISTS decisions (
    decision_id  TEXT PRIMARY KEY CHECK (decision_id GLOB 'D-[0-9]*'),
    decided_at   TEXT NOT NULL,
    decided_by   TEXT NOT NULL,            -- who decided; 'proposed by Claude, approved by <initials>' when so
    decision     TEXT NOT NULL,
    reason       TEXT,
    supersedes   TEXT REFERENCES decisions(decision_id)
);

-- What each term means in this project, so a number is always read the same way.
CREATE TABLE IF NOT EXISTS definitions (
    term         TEXT PRIMARY KEY,
    definition   TEXT NOT NULL,
    decision_id  TEXT REFERENCES decisions(decision_id),
    added_at     TEXT NOT NULL
);

-- ---------------------------------------------------------------- views

-- The records that count: one row per key in each file, so a repeated key (someone who sent the form
-- twice) is counted once, with its answers from one row only. The row kept is the one kept_rows names
-- (a decision), else the earliest. Rows with a blank key are left out (ingest flags them). Keys that
-- rightly recur across files (waves, --repeat-keys-ok) keep a row in each file. Analyses of row-keyed
-- sources read this view, never records.
CREATE VIEW IF NOT EXISTS counted_records AS
SELECT r.record_id, r.source_id, r.file_id, r.row_number, r.record_key, r.field, r.value
FROM records r
WHERE r.record_key <> ''
  AND r.row_number = COALESCE(
        (SELECT k.row_number FROM kept_rows k WHERE k.file_id = r.file_id AND k.record_key = r.record_key),
        (SELECT MIN(e.row_number) FROM records e WHERE e.file_id = r.file_id AND e.record_key = r.record_key));

-- The records of respondent-keyed sources that count as people: counted_records (one row per person in
-- each file), with no flag that excludes the key (a test row). Respondent counts in the export and every
-- respondent analysis read this view, so neither a test row nor a second submission is ever counted.
CREATE VIEW IF NOT EXISTS respondent_records AS
SELECT c.source_id, c.file_id, c.record_key, c.record_id, c.row_number, c.field, c.value
FROM counted_records c
JOIN sources s ON s.source_id = c.source_id
WHERE s.key_kind = 'respondent'
  AND NOT EXISTS (SELECT 1 FROM data_quality q
                  WHERE q.excludes = 1 AND q.source_id = c.source_id AND q.record_key = c.record_key);

-- The loaded keys a flag leaves out of respondent counts. Counted from records, not from flags, so two
-- flags on one person, or a flag whose key no longer has rows, never inflate the count.
CREATE VIEW IF NOT EXISTS excluded_records AS
SELECT DISTINCT r.source_id, r.record_key
FROM records r
JOIN data_quality q ON q.source_id = r.source_id AND q.record_key = r.record_key AND q.excludes = 1
WHERE r.record_key <> '';

-- Themes counted by respondent (each person once per code, however many entries or files mention it),
-- with mentions beside them for context. The base is everyone in that source who counts as a person
-- (respondent_records: a flagged test row is left out of both). Only sources with a person key: a csv
-- keyed by respondent, or text with a person marker or one person per file.
CREATE VIEW IF NOT EXISTS code_counts AS
SELECT c.name                               AS code,
       r.source_id                          AS source_id,
       COUNT(DISTINCT r.record_key)         AS respondents,
       COUNT(*)                             AS mentions,
       (SELECT COUNT(DISTINCT v.record_key) FROM respondent_records v
         WHERE v.source_id = r.source_id)   AS base
FROM coded_segments s
JOIN records r ON r.record_id = s.record_id
JOIN codes   c ON c.code_id   = s.code_id
JOIN sources src ON src.source_id = r.source_id
WHERE r.record_key <> '' AND src.key_kind = 'respondent'
  AND NOT EXISTS (SELECT 1 FROM data_quality q
                  WHERE q.excludes = 1 AND q.source_id = r.source_id AND q.record_key = r.record_key)
GROUP BY c.name, r.source_id;

-- Themes in a source with no person key (documents, rows keyed by week or region): counted by file (text)
-- or by row (csv), never as people, since its keys are files or labels. The base is the files or rows of
-- that source that count.
CREATE VIEW IF NOT EXISTS code_counts_by_key AS
SELECT c.name                               AS code,
       r.source_id                          AS source_id,
       CASE src.format WHEN 'text' THEN 'file' ELSE 'row' END AS counted_by,
       COUNT(DISTINCT r.record_key)         AS units,
       COUNT(*)                             AS mentions,
       (SELECT COUNT(DISTINCT v.record_key) FROM counted_records v
         WHERE v.source_id = r.source_id)   AS base
FROM coded_segments s
JOIN records r ON r.record_id = s.record_id
JOIN codes   c ON c.code_id   = s.code_id
JOIN sources src ON src.source_id = r.source_id
WHERE r.record_key <> '' AND src.key_kind = 'row'
GROUP BY c.name, r.source_id;

-- Excerpts that don't appear word for word in their record. Must be empty before any export.
CREATE VIEW IF NOT EXISTS excerpts_not_verbatim AS
SELECT s.segment_id, s.record_id, c.name AS code
FROM coded_segments s
JOIN records r ON r.record_id = s.record_id
JOIN codes   c ON c.code_id   = s.code_id
WHERE instr(COALESCE(r.value, ''), s.excerpt) = 0;

-- Filters that changed nothing and weren't marked as expected to, with a decision saying why.
-- Must be empty before any export.
CREATE VIEW IF NOT EXISTS filters_that_changed_nothing AS
SELECT filter_id, applies_to, rows_before, rows_after
FROM filters
WHERE rows_before = rows_after AND (no_change_ok = 0 OR decision_id IS NULL);
