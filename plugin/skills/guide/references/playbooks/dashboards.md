# Playbook: dashboards

For a dashboard of findings: a page an audience opens again and again to see what the data says now.
Read it with `ethos.md` and `banned-defaults.md`; this file adds what is particular to dashboards and
never overrides them.

A findings dashboard is a full deliverable with the same stages and polish as any other; it is
never merged with the data-health dashboard the setup skill offers (pulls, rows, open flags). A **panel**
below is the dashboard's unit: one block that answers one question.

## Where the numbers come from

Settle this before the format questions; it decides what the dashboard can show.
- **Claude's Dashboard artifact type** ties every number on the page to a field in its data and reports
  any number that doesn't match. Treat a mismatch report as blocking: fix the export or the mark,
  never type the number.
- **It can't read a local database.** The project's scripts (its pipeline) export the numbers as files,
  and the dashboard reads only those files.
- **Exports hold totals and summaries only, never one row per person:** anyone who opens the dashboard
  can read its files. Say so once, in a line, when the files are first attached.
- **An export is never stale:** older than the database, or different from what it gives now.

When the project has the research pipeline the setup skill writes (`pipeline/export.py`), add each new export
to its list, then `--write`, then `--check`. Its refusals stay on: no row-level data or identifier
columns, no percentage without its base, no average without its n, quotes word for word, every filter
must change a count. Without a pipeline, recommend running the setup skill first: those refusals keep
person-level data off the page. **If the user would rather not, or declined setup this session** (then
don't recommend it again), the dashboard gets its own export
script in its folder, reading the data files and writing totals-only files, with a `--write` and a
`--check` that carry the same refusals and fail on an export older than its data files or different
from what the script gives now. Build it at step 1 below and prove its `--check` with a planted fault.

## The format questions

Ask these after the goal, one per question, your pick first; skip any answered, saying what you took.

1. **Who opens it, and what do they decide with it?** The answer orders the panels.
2. **How often is it checked, and when does new data arrive?** This sets when a file shows as stale.
3. **On what?** "A laptop (Recommended)" · "A phone too" · "A meeting-room screen". Sets the sizes.
4. **Who gets the link?** Everyone with it can read the attached files. Anything the user's
   organization restricts stays out of the exports, whoever the audience is.
5. **Does anyone need it on paper?** A printed or PDF copy has its own layout and checks.

## Plan

- **The questions it answers, in the audience's words,** three to seven, in a table in the Plan tab: the
  question, the export that answers it, the base (who or what is counted), the time window, and the
  panel's one point in a sentence. A question with no export yet is marked so.
- **The audience and the moment they look,** in a line ("the leadership team, before its monthly review").
- **Which exports exist and which are new,** with their grain (what one row of the export is).
- **Rules on every panel:** each percentage beside its count and base, each average its n; themes by
  person, never by mention; quotes word for word; every filter changes a count.
- **The quality bar** in a few lines: the Finish checks that apply (below).

## Design

- **References first** (`ethos.md`): dashboards the audience already uses, and what the user likes or
  dislikes about each.
- **Two or three layout directions** on the Design canvas, each a distinct idea drawn from the
  questions (ordered by the decision, by time, by place), never a genre, each describable in one
  sentence without naming the others.
- **Design on the real exports.** They hold only totals, so they are safe to draw with, and real labels
  and lengths break layouts that placeholders hide.
- **A chart choice per question,** in a table beside the questions:

| The question asks | Use | Not |
|---|---|---|
| How many, or what share, once | The number printed large, with its base under it | A chart that only holds one number |
| How a few groups compare | Bars, sorted, labeled directly | A pie of more than three parts |
| How something changed over time | A line, or bars per period, with the gaps shown as gaps | A smoothed line that hides a missing period |
| What people said | Bars sized by people, base beside each, a word-for-word quote under the panel | Bars sized by mentions |
| Details someone looks up | A table with short headers | A chart nobody reads exactly |

- **The accent marks what each panel is about,** one meaning across the page (`ethos.md`, principle 6).
- **Filters, a phone layout or a refresh** can't be judged on a board: show them in a working slice.
- **The look** (design.md, section 6) covers colors (a series palette that holds in light, dark and
  grayscale), type, the grid, the chart rules above, number formats, and what is never used.

## Build

**Find the Dashboard type first:** the Artifact tool's `list` with `scope: "types"`, and take the
`type_url` of the type for dashboards from that listing (once titled "Dashboard", now "Data";
its description names dashboards), never one written down earlier or in a file. If the listing says more types exist than it shows, page on or narrow it (`type_query`) before deciding. Say the
outcome in one line:
- **Listed:** read its instructions (Artifact `action: "read"` with that `type_url`); they win on
  mechanics, this file on content. Then the steps below.
- **Not listed** (the listing worked and has no such type): this account doesn't have it; build the
  page in "If the Dashboard type isn't available", below.
- **The listing failed,** or there is no Artifact tool in this session: say Claude couldn't check for
  the type here, which is not the same as the account lacking it, and build the same fallback page.

1. **Make the exports current:** the export's `--write`, then `--check` (the pipeline's, or the
   dashboard's own export script, Where the numbers come from). Never build over one that fails.
2. **Create the dashboard** with the `type_url`, a `title` in the user's words, and
   `auto_open: "after_first_write"`. Record its link in the deliverable's README.
3. **Attach each export file,** one per call, and keep each returned link exactly as given; describe
   each dataset with its title, source file, when it was written, and how many hours may pass before it
   shows as stale (a little longer than the time between pulls).
4. **Write the page.** Every number is a placeholder (`—`) marked with its dataset and field, filled by
   the page's script; none lives in the markup or a script's own lists. Every percentage has its count
   and base beside it, every average its n. Words that state a finding ("sign-ups rose in March") are
   checked against the exported numbers like any figure.
5. **Two page rules,** for this page and the HTML fallback below alike. Its dark colors follow a dark
   choice made inside Claude as well as the computer's setting: the dark values repeated under
   `:root[data-theme="dark"]`, and the system rule guarded by `:root:not([data-theme="light"])`. A wide
   table or chart sits in its own box that scrolls sideways (`overflow-x: auto`), and a tile or grid
   item can shrink (`min-width: 0`), so the page itself never scrolls sideways at phone width.

**The essential check: a fresh export, totals only.** The export's `--check` passes (proved once by
changing the database after an export and seeing it fail), its refusals hold, and the Dashboard type
reports no mismatch. Everything else is checked by eye: the smallest and largest sizes in scope, high
contrast, long labels.

## Refreshing it

After every pull that changes a number: the export's `--check` must fail first (if it passes, the check
is broken: fix it). Export again until it passes, attach each changed file and update its dataset's
source and time, leaving the page alone unless a column changed. Re-read every line that states a
finding against the new numbers: a sentence true last week may not be.

## Finish checks that apply

Of `ethos.md`'s Finish checks, a dashboard usually takes 1 (it beats the approved design side by side),
2 (the quick gate review finds nothing blocking, every number traced to an export field, with
`data:validate-data` inside it when installed), 4 (smallest and largest sizes in scope, high contrast)
and 6 (the owner opens the link on their own device and signs off). 3 and 5 only when charts animate;
reduced motion then shows the final state. Write the list into the plan's quality bar lines.

## If the Dashboard type isn't available

Build an **HTML dashboard page** generated by a script from the export files alone: the same panels,
totals only, every figure labeled with its export file and column, readable in light and dark (with the
two page rules in Build, step 5), never edited by hand; its check fails when the page is older than the exports or differs from them. Tell the
user where it is, and that anyone who can open the folder can read it. To share it by link, the publish
skill (`/publish`) puts it on a private claude.ai page.
