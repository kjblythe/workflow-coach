# Data-health dashboard

Instructions for Claude: building and refreshing a dashboard that shows the state of a project's
research data, over the files `pipeline/export.py` writes. It makes the data's state visible the way
the plan doc makes decisions visible. It doesn't replace the mechanical checks; they still run.

It is built with Claude's **Dashboard** artifact type. Before the first build, find the type: the
Artifact tool's `list` with `scope: "types"`, and take the `type_url` of the type for dashboards from
that listing (it has been titled Dashboard and Data; its description names dashboards), never one
written down earlier. If the listing says more types exist than it shows, page on or narrow it (`type_query`) before deciding. Then read its instructions: the Artifact tool with `action: "read"` and that
`type_url`. They are the contract; where this file and they differ on mechanics, they win. This file
says what to show and how to keep it honest. If the listing worked and has no such type, the account
doesn't have it; if the listing failed or there is no Artifact tool, Claude couldn't check. Say which in
one line, then use the fallback page (the last section).

## What it shows

One page, in this order. Every figure is a citation of one export column; nothing is typed into the page.

| Section | Export (dataset id) | What the reader learns |
|---|---|---|
| Totals strip | `totals` | Sources, pulls, files, rows, open and closed flags, results, decisions, last pull |
| Rows per source | `rows_per_source` | Files, rows loaded, respondents (after flagged test rows are left out, with `respondents_excluded` beside it) and open flags for each source (both respondent columns are blank for a source keyed by week, region or another label, and for kept files) |
| Rows per pull | `rows_per_pull` | How much arrived in each pull, by source (a bar per pull) |
| Since the last pull | `changes_since_last_pull` | Rows before, rows added, rows now and flags raised, per source |
| Results with bases | `results` | Each result as its percentage **beside** "numerator of base" and the base's definition |
| Filters applied | `filters` | Each filter's rule, the count before and after, and how many it removed |
| Open data-quality flags | `data_quality` (open ones) | Each open `DQ-n` flag, its source, kind, severity and plain description (never which rows; that stays in the database) |
| Flags by kind | `flags_by_kind` | How many flags of each kind each source has, open and closed, and how many of them leave someone out of respondent counts (`respondents_excluded` in Rows per source counts the people) |
| Themes by respondent | `code_counts` | For qualitative data: respondents per code, with the base and percentage beside it |
| Averages with n | `means` | Each average **beside** its n, the blanks left out and the base's definition (blanks left out shows empty when the source gave averages, not answers) |
| Themes by file or row | `code_counts_by_key` | Themes in a source with no person key (documents, rows keyed by week or region): files or rows per code, never shown as people |

Leave out a section whose export is empty for this project (no codes yet, say) rather than showing an
empty table, and say so in the hand-over.

## Rules that keep it honest

1. **Totals only.** The dashboard reads the export, never the database. Anyone who opens the dashboard can
   read its attached files, so the export holds totals and summaries only; `export.py` refuses anything
   else. Say this to the user once, in a line, when you first attach the files.
2. **Every number tied to its data field.** Each number on the page is a placeholder (`—`) marked with
   `data-source` (the dataset id) and `data-field` (the column), plus `data-where` for one row, and a
   script fills it from the data. A table drawn from rows is marked once, with `data-row-key`. No number
   lives in the markup or in a script's own arrays.
3. **No percentage alone.** Wherever `pct` appears, `numerator` and `base` (or `respondents` and `base`)
   appear beside it, each marked to its own field. **No average alone** either: wherever `mean` appears,
   `n` and `blanks_excluded` appear beside it.
4. **Mentions never stand in for people.** In the themes section the bar length is `respondents`;
   `mentions` may appear only as a secondary column. Files or rows never stand in for people either: the
   themes by file or row are their own section, labeled by `counted_by`, never merged into the people's.
5. **Fresh or flagged.** Each dataset carries `updated` (when the export was written) and
   `staleAfterHours` (a little longer than the project's pull cadence), so the dashboard itself shows a
   stale file. The mechanical gate is `python3 pipeline/export.py --check`, which fails when the export
   is older than the database or differs from it; it is registered in `checks/check.sh`.

## Building it

1. **Make the export current.** Run `python3 pipeline/manifest.py --check` first (it finds data changed
   outside the scripts, which a fresh export would pass off as data), then
   `python3 pipeline/export.py --write` and `python3 pipeline/export.py --check`. Don't build over an
   export that fails the check.
2. **Create the dashboard.** Publish with the Dashboard `type_url`, a `title` in the user's words (for
   example "Week-one survey: data health"), and `auto_open: "after_first_write"`. Keep the returned `url`
   and record it in the research folder's README.
3. **Attach each export file** to that dashboard as an asset, one CSV per call (the type calls this
   `upload_asset`; with the Artifact tool it is a publish with the dashboard's `url`, `file_path` and
   `asset: true`). Keep each reply's `url` exactly as given.
4. **Write the documents** in one batch (the type's `write_db`, the ArtifactData tool's `batch`):
   - `dash/meta`: `{title}`.
   - `datasets/<export name>` for each file, for example:
     ```json
     {
       "title": "Results with bases",
       "description": "Every reported result with its numerator, base and the base's definition, from pipeline/export.py.",
       "source": {"kind": "file", "url": "<the asset url as returned>", "name": "results.csv"},
       "updated": {"at": "<generated_at from exports/export_meta.json>", "by": "pipeline/export.py"},
       "staleAfterHours": 192
     }
     ```
     Take each `title` from `exports/export_meta.json`; they are already two to five words. Before
     setting `staleAfterHours`, read the type's features reference (`artifact-type/reference/features.md`,
     its part on a file that stays current) and follow it.
   - `files/index.html`: the page. Its sections follow the table above, with the marks below.
5. **Hand over** in a few lines: what it shows, which sections were left out and why, that the files are
   readable by anyone who opens it, and how it is refreshed. Per the type's rules, don't render or
   screenshot it unless the user asks.

## Marks, by section

CSV cells arrive as text: convert with `Number(x)` before drawing.

- **Totals strip:** one element per figure, for example
  `<span data-source="totals" data-field="open_flags" data-row="0">—</span>`.
- **Tables** (rows per source, since the last pull, filters, flags): `<table data-source="rows_per_source"
  data-row-key="source_id">` with `<th data-field="rows">Rows</th>` for each column; the script writes
  the cells' text only.
- **Results:** a table keyed by `result_id`, with `pct`, `numerator`, `base` and `base_definition` as
  their own columns, so each is its own citation. **Averages** the same way: a table keyed by `mean_id`,
  with `mean`, `n`, `blanks_excluded`, `base` and `base_definition` as their own columns.
- **Open flags:** a calculation over `data_quality` that keeps rows whose `status` is `open`, for example
  `dash.calc("open_flags", {inputs: ["data_quality"], fn: (data_quality) => data_quality.filter(r => r.status === "open"), title: "Open flags", description: "Data-quality flags not yet closed."})`,
  and a table marked `data-source="open_flags" data-row-key="flag_id"`.
- **Rows per pull chart:** the container marked `data-source="rows_per_pull"`; bars sized from `rows`,
  grouped by `pull`, colored by `source_id`, with a tooltip giving the exact count.
- **Themes:** bars sized from `respondents`, with `base` and `pct` beside each bar as marked text.

## Refreshing it

After every ingest or analysis run that changes a number:

1. `python3 pipeline/manifest.py --check`; when it passes, `python3 pipeline/export.py --write`, then
   `--check`.
2. For each file whose checksum in `exports/export_meta.json` changed: attach the new file, then one
   `update` of that dataset's `source.url`, `source.name` and `updated`.
3. Leave `files/index.html` alone unless a column changed. If one did, update the page in the same pass.

If a reader reports a number that doesn't match, re-run the export and compare before touching the page.

## If the Dashboard type isn't available

When the Dashboard type isn't available, or the run can't publish, use the fallback page: copy
`build_dashboard.py` (next to this file) into the research folder's `pipeline/`, then:

1. `python3 pipeline/manifest.py --check`, `python3 pipeline/export.py --write`, then
   `python3 pipeline/build_dashboard.py`. It writes `dashboard/index.html` from `exports/` alone: the same
   sections as above, totals and summaries only, every figure marked with its export file and column
   (`data-source`, `data-field`, and the file and column named in each caption and heading), each
   percentage beside its count and base, no script, readable in light and dark. It refuses to build over
   an export older than the database.
2. Register its check in `checks/check.sh` after "Summaries up to date":
   `register "Dashboard page up to date" "python3 research/pipeline/build_dashboard.py --check" "python3 research/pipeline/build_dashboard.py"`.
   It fails when the page is older than the export, or differs from what the export gives now (stale, or
   edited by hand). Prove it once: export again, run the check, see it fail; rebuild, see it pass.
3. List it in the project README's checks table, and tell the user where the page is and that anyone who
   can open the folder can read it.

The page is generated: never edit it by hand. The `export.py --check` gate applies unchanged.
