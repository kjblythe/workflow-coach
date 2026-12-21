<!-- template: This is the README for the research/ folder (the data layer); use it there instead of
README.md.tmpl. Replace every {{placeholder}}, then delete this comment. The first part is for the user,
in plain words; the part under "For Claude" carries the mechanics. Never type a count anywhere in this
file: point to the table, flag or export that holds it. Name one row of the data in the words of each
source's record key, as the user says it ({{record_word}}: a customer, a respondent; or a week and region,
a brand), and never call rows "respondents" or "people" when the source is keyed by something else. Of
the rules under "For Claude", delete those marked for a record kind no source here has. -->
# {{research_folder_title}}

The research data for {{project_name}}, kept in one place that every number comes from. Claude does the
work and reports the results in plain words; nobody needs to open the data files by hand.

Status as of {{as_of_date, e.g. October 11, 2026}}: {{one_line_state}}.

## What's here

<!-- template: When a source reads a folder the project already had (registered with --path), name that
folder in the raw/ row as its inbox; with no source in raw/, there is no raw/ folder, so drop raw/. Keep
the dashboard/ row, and the "Dashboard page up to date" rows in both checks tables, only when the fallback
page (build_dashboard.py) is used; delete them when the Dashboard artifact is, or when no dashboard was
built. Everything else here reads correctly with or without a dashboard; with none, delete the
parenthetical "(the data-health dashboard, if there is one)" in Adding a new pull. -->
| Folder or file | What it holds |
|---|---|
| `raw/` | The inbox: files go in here exactly as they arrived, one folder per source, and are never edited |
| `research.db` | The database: one file holding all the data, every code and every result, so every number comes from the same place |
| `pipeline/` | The small scripts that load the inbox into the database, compute the numbers and export the summaries. Rerunning them gives the same numbers every time |
| `exports/` | The summaries that any page built from this data reads. Anyone who can open such a page can read them, so they hold totals only, never one row per {{record_word}} |
| `dashboard/` | The data-health page, rebuilt from the summaries after each export; never changed by hand |
| `backups/` | A copy of the database before every change. It holds the database only, not the files in the inbox |

## Adding a new pull

1. Drop every new pull in the inbox, in its source's folder (for example `raw/{{source_folder}}/`),
   exactly as you received it. Never edit, rename or delete a file there; a corrected version goes in
   as a new file next to the old one.
2. If a file lands somewhere else, Claude asks before moving it into the inbox.
3. Tell Claude: "A new pull is in the inbox; load it." Claude then runs the routine: load the pull, rerun
   the analyses, run the checks (the summaries check fails at this point, as it should, because the
   summaries haven't been refreshed yet), export the summaries, and republish anything built from them
   (the data-health dashboard, if there is one) at the same address.

{{schedule_if_any, e.g. "A new pull arrives every Monday."}}

## Claims to check

<!-- template: The claims setup's read checked, copied here once approved: what the note says ·
what the data shows · status (matches, differs, can't check yet). The note's words are quoted as they
are; a count inside a quoted claim is the note's own words, not one typed here. "What the data shows" is
plain words with no typed count, since this file never holds one: say how
the data differs ("lower: the note counts one customer twice and a test entry"). The command that gives the
number (repeated ids removed, test rows left out) goes under "For Claude" below. When the table is long,
put it in claims-to-check.md next to this file and link it here in one line. Delete the section when the
notes state no claims. -->
| What the note says | What the data shows | Status |
|---|---|---|
| {{claim_quoted_from_the_note}} | {{plain_words_finding}} | {{matches / differs / can't check yet}} |

## What the checks mean

A check is a small script that looks for one known kind of mistake and says in one line whether it found
it. None of them ever stops Claude mid-turn; a check that finds a problem says so, and what to fix.

| Check | What it catches | When it runs | How to switch it off |
|---|---|---|---|
| Loading refusals | A file in the inbox that changed after loading, an empty or broken file, a folder nobody registered, a column that was renamed without saying what it used to be called, two files covering the same entries (a corrected version beside its original) until you've said which one counts, a pull that is a copy of an earlier week saved under another name (until it is set aside and the real one fetched), or notes in which no person can be found | Every time a pull is loaded | Can't be switched off; it protects the inbox |
| Inbox unchanged | Any file in the inbox edited, missing, or not yet loaded; loaded data changed in the database by hand rather than by the scripts (it names the file); and a check that saw no files at all while the data says some were loaded | Before anything is shared | Ask Claude to switch it off |
| Loading and inbox checks still work | The two checks above still catch what they should, tested on made-up files in a scratch copy | Before anything is shared | Ask Claude to switch it off |
| Summaries up to date | The exported summaries, which any page built from this data reads, no longer match the data | Before anything is shared, and after every pull | Ask Claude to switch it off |
| Dashboard page up to date | The dashboard page is older than its summaries, or was changed by hand | Before anything is shared, and after every pull | Ask Claude to switch it off |
| Export refusals | Row-by-row data or anything that could identify a person, a percentage without what it is out of, an average without how many answers it comes from, a quote that isn't word for word, a step meant to leave some out (say, everyone who skipped a question) that left none out, unless you've agreed that's right, or an entry that appears twice before you've said which copy counts | Every time the summaries are exported | Can't be switched off; anyone who opens a page built from the summaries can read them |
| Export refusals still work | The refusals above still catch what they should, tested on a scratch copy | Before anything is shared | Ask Claude to switch it off |
| Analysis up to date | A new pull that was loaded but not yet analyzed, so the results leave it out | Before anything is shared, and after every pull | Ask Claude to switch it off |
<!-- template: Keep the Analysis up to date row, here and under "The checks, by command", only when an
analysis script has the --check described under "How Claude works in it"; delete both rows otherwise. -->

## Picking this up in a new session

Tell Claude: "Read {{research_folder}}/README.md, run the checks, and tell me where the data stands."

The checks above are this folder's own, described in plain words. The full list of the project's checks,
and the one to trust when they differ, is in the project README.

---

## For Claude

Everything below is for Claude sessions working here; you don't need to read it.

### Read first

This README, then the `decisions` and `definitions` tables.

### Layout and rules

| Path | What | Rule |
|---|---|---|
| `raw/<source>/` | The inbox: files go in here exactly as they arrived, one folder per source | Never edited, renamed or deleted. A new version arrives as a new file |
| `research.db` | The single source of truth | Changed only by the pipeline and by analysis scripts; never by hand |
| `schema.sql` | The tables and the rules they enforce | Change only with a decision logged; then rebuild |
| `pipeline/ingest.py` | Loads new raw files | Dry run by default; `--write` to load |
| `pipeline/analyze_*.py` | One script per analysis, writing results, bases and filters | Every reported number is written by one of these |
| `pipeline/export.py` | Writes the summaries any page or dashboard reads | Totals and summaries only; refuses row-level data |
| `pipeline/manifest.py` | Checksums of raw files, row counts of tables, and a hash of what each file loaded | `--check` before trusting any number, and before any re-export |
| `pipeline/flag.py` | Adds, amends, lists and resolves a data-quality flag found outside loading; tells a check whether a flag covers a problem | The only way to raise, change or close a flag by hand |
| `pipeline/means.py` | `record_mean`, which an analysis script calls to store an average with its n and the blanks left out | The only way an average is written |
| `pipeline/build_dashboard.py` | Builds `dashboard/index.html` from `exports/`, when the Dashboard artifact isn't used | The page is generated; `--check` fails when it is older than the export. Delete this row when the Dashboard artifact is used |
| `MANIFEST.json` | What `raw/` and the loaded tables held at the last ingest | Generated; never edit |
| `exports/` | The summaries pages read | Generated; never edit. Anyone who opens a page built from them can read them |
| `backups/` | A copy of the database before every change (database copies only, never raw files) | Delete old ones by hand when space matters. A changed raw file is fetched again from its original source, not from here |

### Rules

1. **`raw/` is never edited.** Ingest refuses if a loaded file changed or vanished. A corrected file is a
   new file next to the old one; the decision log says which one counts, and `--supersede` applies it.
2. **Every number comes from a script.** Results are written by `pipeline/analyze_*.py`, never typed into
   a report or the database by hand.
3. **Every percentage carries its base, and every average its n.** The `results` table stores the
   numerator and the base and computes the percentage from them; it can't hold a percentage alone. The
   `means` table does the same for an average (a mean rating): it stores the total, n and the blanks left
   out, and computes the mean; blanks are never counted as zero. For row-keyed data (weeks, regions,
   brands), the base is the rows or units the share is computed over, such as the total mentions that
   week across all brands: it goes in `bases` with a plain definition, exactly as a group of respondents
   does.
4. **Name each base and never mix two.** If two groups are counted (everyone who signed up, everyone who
   finished), each is a row in `bases` with a plain definition, and each result says which it uses.
5. **Themes are counted by respondent, not by mention or file** (qualitative data from people). Someone who
   mentions a theme five times counts once, and so does someone in three weeks of notes. The `code_counts`
   view does this, for sources with a person key; mentions sit beside it for context only. A source with
   no person key (documents, rows keyed by week) is counted by file or row in `code_counts_by_key`, never
   as people.
6. **Quotes are word for word.** A coded excerpt must appear exactly in its source; the export refuses
   while any doesn't.
7. **A filter must change the count.** Every filter records the count before and after. One that removed
   nothing is a bug until a decision says otherwise.
8. **Oddities become flags, not fixes.** Anything strange in the data gets a `DQ-n` flag in
   `data_quality` (ingest raises them at load; `pipeline/flag.py` for anything found later), and is closed
   with a resolution, never deleted. The description is exported: no respondent id, no row number. Which
   rows goes in the flag's `detail`, which stays in the database.
9. **Decisions are numbered and kept.** `D-n` in `decisions`, with the date and who decided. A later
   decision supersedes an earlier one; neither is edited.
10. **Give respondents ids with a letter in them** (r001, not 1; respondent-keyed sources). The export's leak check can only spot ids
    it can tell apart from ordinary numbers. Many survey tools number people instead; ingest then raises a
    `plain-ids` flag once for that source, and until the ids change, someone reads an export's text for ids
    before it is shared.

### The things most likely to cause a wrong answer

- **A percentage on the wrong base.** Check which base a result uses before comparing it with another.
- **Counting from `records`.** A key sent twice has two rows there. Count from `respondent_records`
  (people) or `counted_records` (row-keyed data), which keep one row per key in each file.
- **Counting mentions as people.** Use `respondents` from `code_counts`, never `mentions`.
- **Counting files as people.** A text file can hold several people (weekly interview notes): register it
  with a person marker, and count people with `python3 pipeline/ingest.py --people <source>`, which
  refuses for a source with no person key. Never count files or keys of such a source as people.
- **An average from SQL.** `AVG(CAST(value AS REAL))` counts every blank as 0 and keeps no n. Averages
  come from `pipeline/means.py`; the export refuses `AVG`. When a source already gives averages (a
  dashboard export with an average and a count per row), weight them by their counts with `means.py`;
  never average the averages.
- **A filter that silently filtered nothing.** Look at `filters`: before and after must differ.
- **Stale numbers.** If `manifest.py --check` or `export.py --check` fails, nothing downstream is current.
- **"Useful" and "used" are different questions.** What people say (survey) and what they do (usage logs)
  are separate measures; where they disagree, the disagreement is the finding.
- {{project_specific_trap}}

### Claims to check, by command

<!-- template: One line per row of "Claims to check" above: the claim and the command that gives the
data's side (repeated ids removed, test rows left out). Delete when there are no claims. -->
- {{claim}}: `{{command}}`

### The checks, by command

The same checks as "What the checks mean" above, described there for the user; here is how each runs.
The project README lists them too, and its list is the authority: switching a check off removes its row
in both.

| Check (as named above) | Command | How to switch it off |
|---|---|---|
| Loading refusals | Inside `pipeline/ingest.py`, every run | Can't be switched off |
| Inbox unchanged | `python3 pipeline/manifest.py --check`, registered in `checks/check.sh` | Remove its `register` line in `checks/check.sh`, then its row above and in the project README |
| Loading and inbox checks still work | `python3 pipeline/ingest.py --self-test`, `python3 pipeline/manifest.py --self-test` and `python3 pipeline/flag.py --self-test`, registered in `checks/check.sh` | Remove their `register` lines in `checks/check.sh`, then its row above and in the project README |
| Summaries up to date | `python3 pipeline/export.py --check`, registered in `checks/check.sh` | Remove its `register` line in `checks/check.sh`, then its row above and in the project README |
| Dashboard page up to date | `python3 pipeline/build_dashboard.py --check`, registered in `checks/check.sh` | Remove its `register` line in `checks/check.sh`, then its row above and in the project README |
| Export refusals | Inside `pipeline/export.py`, every run: no row-level data, no identifier columns, no respondent ids or row numbers in text, no percentage without a base, no average without its n and no SQL `AVG`, every excerpt verbatim, every filter changed something or carries a decision saying why, no repeated key left open without a decision on which row counts | Can't be switched off |
| Export refusals still work | `python3 pipeline/export.py --self-test` and `python3 pipeline/means.py --self-test`, registered in `checks/check.sh` | Remove its `register` line in `checks/check.sh`, then its row above and in the project README |
| Analysis up to date | `python3 pipeline/analyze_<topic>.py --check` for each analysis that has one (below), registered in `checks/check.sh` | Remove its `register` line in `checks/check.sh`, then its row above and in the project README |

### How Claude works in it

**Start a new database** (once): `python3 pipeline/ingest.py --init`

**Add a source** (a survey, a set of interviews, a usage log, desk research, reference documents):
```bash
python3 pipeline/ingest.py --add-source survey --title "Week-one survey" --kind survey --format csv --key-columns respondent_id
python3 pipeline/ingest.py --add-source usage --title "Weekly usage" --kind usage --format csv --key-kind row --key-columns week,region
python3 pipeline/ingest.py --add-source interviews --title "Interviews" --kind interviews --format text --one-person-per-file
python3 pipeline/ingest.py --add-source notes --title "Weekly interview notes" --kind interviews --format text --person-marker '^## (r\d+)'
python3 pipeline/ingest.py --add-source docs --title "Questionnaire and brief" --kind other --format files
```
Then its files go in `raw/<source>/`, for example `raw/survey/`. A text source must say how it finds
people (below, The record key); ingest refuses one that doesn't.

**A folder where data already arrives** (the project had a `pulls/` folder before setup): register it where
it is, with `--path` relative to this folder, and move nothing:
```bash
python3 pipeline/ingest.py --add-source pulls --title "Weekly pulls" --kind usage --format csv --key-kind row --key-columns week,region --path ../pulls
```
Ingest and the manifest read it there; prove it with `manifest.py --check` after the first load. No
`raw/` folder is made for it (`--init` makes none; `--add-source` makes `raw/<source>/` only for a source
without `--path`), so a project whose data all arrives elsewhere has no empty inbox beside it. Linked
folders (symlinks) in `raw/` are followed too, with the same walk in both scripts. When a file there must
be fetched again, save the new copy beside the original under a name that keeps the folder's own naming
rule (`pull_2026-04-06.v2.csv` next to `pull_2026-04-06.csv`). The original stays untouched.

**Two files sharing keys.** Ingest refuses a file whose keys repeat another file's in the same source
(a `.v2` beside its original), since those rows would count twice. Record a decision saying which counts
and why, then (a file whose rows all match an earlier pull is a copy, refused differently: see below):
```bash
python3 pipeline/ingest.py --supersede ../pulls/pull_2026-04-06.csv ../pulls/pull_2026-04-06.v2.csv --decision D-4
python3 pipeline/ingest.py --write
```
Only the new file loads; the original stays in the inbox and the manifest, checksummed, with its rows
taken out if it was loaded. The pull's note and `MANIFEST.json` show which file supersedes which. When
keys rightly recur across files (the same people answering every wave), say so once instead:
`python3 pipeline/ingest.py --repeat-keys-ok survey --decision D-5`.

**A copy of an earlier pull under another name** (last week's file saved again as this week's): ingest
refuses a file that holds the same rows as an earlier pull of its source, whether the bytes match or only
the rows do, and names both files. Don't supersede: the earlier pull is right, and the copy holds no pull
of its own. Record a decision that it is a copy, set it aside, and fetch the real pull again from where it
came from (or ask the user), adding it beside the copy as a new file:
```bash
python3 pipeline/ingest.py --set-aside raw/weekly/week-03.csv --decision D-8
python3 pipeline/ingest.py --write                       # the copy is kept and checksummed, not loaded
# then the real week, fetched again, beside it: raw/weekly/week-03.v2.csv
python3 pipeline/ingest.py --write
```
The manifest shows the copy as set aside, with its decision. Until the real pull arrives, any number for
that week is missing, not zero: say so beside it.

**A cumulative export** (each pull repeats every earlier row, plus the new ones): set it once, citing a
decision, and each new pull then supersedes the previous one on its own, by file name order, so only the
latest counts and nobody supersedes by hand each week:
```bash
python3 pipeline/ingest.py --cumulative orders --decision D-6
```
Each automatic pair is written to `supersedes` with that decision and shows in the pull's note and
`MANIFEST.json`. Name pulls so they sort by date (`pull_2026-04-06.csv`): a pull that sorts before the
latest loaded one is refused until `--supersede` names which counts.

**The record key** says what one row of a source is, and is set when the source is registered:
- **Respondent-keyed** (`--key-kind respondent`, the default for csv): one row per person, as in a survey.
  `--key-columns` names the one column that says who answered. Keys are personal, so the export never
  shows them and refuses text that carries one; a repeated key is flagged as a repeated respondent id.
- **Row-keyed** (`--key-kind row`): rows keyed by something that isn't a person, such as a week, a
  region, a channel or a brand, or several together (`--key-columns week,region`). The key is stored as
  the values joined by ` | ` (`2026-W14 | north`), the key columns stay as fields to group by, and a
  repeated key is flagged as a repeated row.
- A **text** source says how it finds people when it is registered, since a file may hold one person
  or many:
  - **Several people per file** (`--person-marker 'REGEX'`), such as weekly interview notes: each entry
    starts on a line the pattern matches, and its one group is the person's id (`'^## (r\d+)'` for
    entries headed `## r07`). Each entry is loaded as one passage keyed by that id, so people are
    counted by id across every file, and a person in three weeks of notes is one person. Text before
    the first entry (a heading, a note on the week) is nobody's and isn't loaded. An id repeated in one
    file is flagged like a repeated key; a file in which the pattern finds no entry is refused. Read the
    first lines of two files before writing the pattern, and check the load with `--people`.
  - **One person per file** (`--one-person-per-file`): one `.txt` or `.md` file per respondent, named by
    their id (`r014.txt`).
  - **No people** (`--key-kind row`): documents or articles. Each file is its own key (its path inside
    the source's folder), and nothing about it is ever counted as people.
- A **files** source (any file: a questionnaire, a brief) is checksummed and kept in `raw/` but never
  loaded; it has no key.

**How many people a source holds:** `python3 pipeline/ingest.py --people <source>`. It counts person keys
(test entries left out, a person in several files once) and refuses, saying why, for a source with no
person key (rows keyed by week, documents), where counting keys would count rows or files.

The key is stored in `records.record_key`.

**Load new files:** `python3 pipeline/ingest.py` shows what would load; `--write` loads it, backs up the
database first, raises a `DQ-n` flag for each blank or repeated key, short row, missing column and (for a
respondent-keyed source) row that looks like a test entry, and refreshes `MANIFEST.json`. Only the id
marks a test entry (`test01`, `qa_dummy`, `qaTest01`; an email id only when the part before the @ is
test or dummy, as in `test2@x.com`, never `maria.testa@...`); that row is left out of respondent counts (the
`respondent_records` view), and if it turns out to be real, put it back with
`python3 pipeline/flag.py resolve DQ-n --resolution "..." --include` (see the flag commands below). An
answer or an A/B arm that says "test" belongs to a real person: a column with cells that read like a test
entry ("test", "Test User", "TEST - please ignore", `test@example.com`) gets one `test-value` flag for
review, naming the ids in its detail, and everyone stays counted. If one of those rows is a test entry
after all, leave it out with the `flag.py add ... --exclude` command the flag gives. A respondent source whose
ids are plain numbers gets a `plain-ids` flag (rule 10). Running it again with nothing new changes nothing.

A file that isn't saved as UTF-8 is refused, never guessed at: Excel's plain "CSV" on Windows (and
"Unicode text") save other encodings, where a guess turns letters into other letters without a sign.
Take the file out of the inbox (it was never loaded), save it again as "CSV UTF-8 (Comma delimited)",
put that copy in its place and load again. A CSV with a quote mark that opens a cell and never closes is
refused the same way, naming the line: read loosely, every row after it would vanish into that one cell.
So is a file with NUL bytes, and one whose columns are separated by semicolons or tabs (Excel writes
semicolons where decimals take a comma; export from the survey tool or Google Sheets instead).

**A repeated key** (someone who sent the form twice, often with a different second answer, such as an
apology): it counts once, from one row. The views `counted_records` and `respondent_records` keep the
earliest row of each key in a file, and the export refuses until a decision says which row counts. Record
the decision, then close the flag; `--keep-row N` counts row N of the file instead
(`flag.py list --detail` shows the rows). Each decision must exist first, or resolve refuses, naming the
missing decision (so do `--map-column`, `--supersede`, `--set-aside`, `--repeat-keys-ok` and
`--cumulative`):
```bash
sqlite3 research.db "INSERT INTO decisions (decision_id, decided_at, decided_by, decision)
  VALUES ('D-6', '2026-10-11', 'proposed by Claude, approved by <initials>', 'The first submission counts')"
python3 pipeline/flag.py resolve DQ-7 --resolution "The first submission counts" --decision D-6
python3 pipeline/flag.py resolve DQ-8 --resolution "The corrected second submission counts" --decision D-7 --keep-row 12
```
Count and analyze from these views, never from `records`, which keeps both rows.

**A renamed column:** ingest refuses a file with a column earlier files of its source didn't have, so a
rename never loads as a second measure. Say what it is, then load again:
```bash
python3 pipeline/ingest.py --map-column weekly session_count sessions --decision D-3   # renamed
python3 pipeline/ingest.py --map-column weekly new_metric new_metric                  # genuinely new
```
The map is kept in `column_map`. A column earlier files had and a new one lacks loads with a flag.

**A flag found outside loading** (in analysis, a review, the user's notes):
```bash
python3 pipeline/flag.py add --source survey --severity high --description "Two answers look pasted from another survey" --detail "rows 12 and 31" --by claude
python3 pipeline/flag.py add --source survey --severity low --kind test-row --description "A staff test entry" --key r099 --exclude
python3 pipeline/flag.py add --source survey --severity medium --kind coding --description "An answer coded two ways" --key r019 --file raw/survey/wave1.csv
python3 pipeline/flag.py amend DQ-4 --detail "rows 12, 31 and 40"   # more evidence found later; --description too
python3 pipeline/flag.py list            # open flags; --all adds closed ones; --detail shows which rows
python3 pipeline/flag.py resolve DQ-4 --resolution "Left out of every base" --decision D-5
```
`add` and `amend` refuse a description that names a row or a respondent id (it is exported), and `add`
refuses a `--key` that no row of the source has. `--file` ties the flag to one raw file, as ingest's own
flags are. `respondents_excluded` in the export counts people left out, from the loaded rows, never flags.

**A check that finds a logged problem** passes, and only a new case fails. A flag covers its problem
while it is open, and for good once it is resolved by a decision (`--decision D-n`), as long as its file
is unchanged; a flag closed without a decision was meant to be fixed, so the problem counts again, and so
does a decided one whose file changed. `checks/check.sh` re-confirms every `known:` line a check prints:
```bash
# in a check script, run from the project folder as the ladder runs it
python3 {{research_folder}}/pipeline/flag.py known DQ-3; exit $?
#   "known: DQ-3 <description>" while open; "known: DQ-3 resolved by D-2: <description>" once decided
# a check with several cases asks about each; a case no flag logs fails as new
python3 {{research_folder}}/pipeline/flag.py known --file {{research_folder}}/raw/survey/wave1.csv --key r019 --kind coding
```
A `known:` line that names no flag, or a flag that no longer covers the problem, fails the check.

**Record a result** from an analysis script, `pipeline/analyze_<topic>.py`:
```python
import sqlite3, datetime, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent                  # pipeline/; works from any folder
sys.path.insert(0, str(HERE)); import manifest          # for source_fingerprint
con = sqlite3.connect(HERE.parent / "research.db"); con.execute("PRAGMA foreign_keys = ON")
now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
seen = manifest.source_fingerprint(con, "survey")       # the data this run reads; the --check below compares it
q = ("SELECT record_key, value FROM respondent_records WHERE source_id = 'survey' AND field = 'q1_ease'")
answers = dict(con.execute(q))   # one row per respondent: test rows and second submissions are already out
                                 # (a source with waves keeps a row per wave: add AND file_id = ... for one)
rated = {r: v for r, v in answers.items() if v.strip()}
with con:
    con.execute("INSERT OR REPLACE INTO filters (filter_id, description, applies_to, rows_before, rows_after,"
                " no_change_ok, decision_id, applied_at) VALUES (?,?,?,?,?,?,?,?)",
                ("rated-q1", "Respondents who left q1 blank are left out", "survey", len(answers), len(rated),
                 0, "D-1", now))
    con.execute("INSERT OR REPLACE INTO bases (base_id, n, definition, decision_id, computed_at) VALUES (?,?,?,?,?)",
                ("rated-q1", len(rated), "Respondents who rated q1", "D-1", now))
    top = sum(1 for v in rated.values() if v in ("6", "7"))
    con.execute("INSERT OR REPLACE INTO results (result_id, label, numerator, base_id, base, source_id, filter_id,"
                " computed_by, computed_at, data_seen) VALUES (?,?,?,?,?,?,?,?,?,?)",
                ("q1-top-two", "Rated ease 6 or 7", top, "rated-q1", len(rated), "survey", "rated-q1",
                 "pipeline/analyze_q1.py", now, seen))
```
The decision it cites (`D-1`) must exist first. If the filter removed nothing, the export refuses until
the filter is fixed, or a decision says why no change is right and the filter row is acknowledged with
it. `no_change_ok` alone, with no `decision_id`, still refuses:
```python
with con:
    con.execute("INSERT INTO decisions (decision_id, decided_at, decided_by, decision, reason)"
                " VALUES (?,?,?,?,?)",
                ("D-2", now, "proposed by Claude, approved by <initials>",
                 "Keep the rated-q1 filter although this pull has no blank q1", "Later pulls may have blanks"))
    con.execute("UPDATE filters SET no_change_ok = 1, decision_id = 'D-2' WHERE filter_id = 'rated-q1'")
```

**A share of row-keyed data** (a brand's part of the week's mentions): the base is the total the share
is taken out of, summed from `counted_records`, and stored in `bases` like any other (`con`, `now` and
`manifest` as in the script above):
```python
week = "2026-W14"
seen = manifest.source_fingerprint(con, "mentions")
rows = con.execute("SELECT c.record_key, c.field, c.value FROM counted_records c"
                   " WHERE c.source_id = 'mentions' AND c.field IN ('week', 'brand', 'mentions')").fetchall()
by_row = {}
for key, field, value in rows:
    by_row.setdefault(key, {})[field] = value
this_week = [r for r in by_row.values() if r["week"] == week]
total = sum(int(r["mentions"]) for r in this_week)
with con:
    con.execute("INSERT OR REPLACE INTO bases (base_id, n, definition, decision_id, computed_at) VALUES (?,?,?,?,?)",
                (f"mentions-{week}", total, f"All mentions in {week}, across every brand", "D-1", now))
    for r in this_week:
        con.execute("INSERT OR REPLACE INTO results (result_id, label, numerator, base_id, base, source_id,"
                    " computed_by, computed_at, data_seen) VALUES (?,?,?,?,?,?,?,?,?)",
                    (f"share-{r['brand']}-{week}", f"{r['brand']}'s share of mentions in {week}", int(r["mentions"]),
                     f"mentions-{week}", total, "mentions", "pipeline/analyze_share.py", now, seen))
```

**Record an average** (a mean rating) with `pipeline/means.py`, never with SQL `AVG`: give it one raw
value per person in the base, blanks as they are, and it stores the total, n and the blanks left out
(`con`, `now` and `seen` as in the script above):
```python
import means                                             # pipeline/, on the path as above
answers = dict(con.execute("SELECT record_key, value FROM respondent_records"
                           " WHERE source_id = 'survey' AND field = 'q4_ease'"))
# a gated question: keep only the people who were asked, so a blank means "skipped", not "not asked"
with con:
    con.execute("INSERT OR REPLACE INTO bases (base_id, n, definition, decision_id, computed_at) VALUES (?,?,?,?,?)",
                ("asked-q4", len(answers), "Everyone asked q4", "D-1", now))
means.record_mean(con, "q4-ease-mean", "Average ease rating, 1 to 7", "asked-q4",
                  values=list(answers.values()), scale=(1, 7), source_id="survey",
                  computed_by="pipeline/analyze_q4.py", data_seen=seen)
```
It refuses a 0 on a scale that starts at 1 (a blank typed as zero), a value that is neither blank nor a
number, and values that don't cover the base. When a source already gives averages with their counts
(an average rating and the number of ratings per row), pass `weighted=[(average, count), ...]` from the
loaded rows instead: it weights each by its count, leaves out rows nobody rated, and refuses an average
with no count beside it. Report an average with its n and the blanks beside it, all three taken from
the `means` export, never one alone.

**An analysis that keeps up with the data** (optional, for ongoing work): give the script a `--check`
that fails when the data it reads changed after it last ran, so a pull loaded but not analyzed can't pass
the checks behind an export refreshed over it. It compares content, not times: each result stores the
fingerprint of the data it read (`data_seen`, above), and the check compares it with the data now, so a
pull loaded in the same second as the analysis still fails. Register it in `checks/check.sh` as "Analysis
up to date", one line per script, and put this at the top of the script, before it writes anything:
```python
import sqlite3, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); import manifest

def check(con, source_id="survey", script="pipeline/analyze_q1.py"):
    """Fail when source_id's data isn't what this script's results were computed from."""
    now = manifest.source_fingerprint(con, source_id)
    seen = {s for (s,) in con.execute("SELECT DISTINCT data_seen FROM results WHERE computed_by = ?", (script,))}
    if seen != {now}:
        print(f"REFUSING: '{source_id}' changed after {script} last ran (a pull loaded but not analyzed)\n"
              f"  Fix: python3 {script}, then python3 pipeline/export.py --write")
        return 1
    print(f"{script}: results are up to date with '{source_id}'")
    return 0

if "--check" in sys.argv:
    sys.exit(check(manifest.connect_ro(HERE.parent / "research.db")))   # read-only; safe with '#' in a folder name
```

**Code qualitative data:** add codes to `codes` (name and a one-sentence definition), then one row in
`coded_segments` per passage, with the excerpt copied exactly. Read the counts by person from
`code_counts`; a source with no person key has its counts by file or row in `code_counts_by_key`.

**Export the summaries:** `python3 pipeline/export.py` shows what would change; `--write` writes
`exports/`; `--check` fails when the export is stale or was edited by hand. Before re-exporting a stale
export, find out what changed since the last script run: `python3 pipeline/manifest.py --check` must
pass first. A re-export would otherwise pass a value changed in the database by hand off as data. To
add a summary, append to `EXPORTS` in `export.py`, then `--write` and `--check`.

### Before you share a number

1. `python3 pipeline/manifest.py --check` and `python3 pipeline/export.py --check` both pass.
2. The number is in `results` with its base, or in `means` with its n and blanks, written by a script in
   `pipeline/`.
3. Any quote is checked word for word against its source.
4. Open `DQ-n` flags that touch the number are named beside it, or closed.
