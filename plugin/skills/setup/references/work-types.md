# Mechanisms by kind of work

Mechanisms come from the work, not from a fixed list. Use the table to choose, then the sections below to
build. A new setup writes only `CLAUDE.md` (with its watch-out list), a home's inbox and folders, and a
database or sources list the user picked. Everything else here (checks, hooks, helper agents) is built
only when an audit's proposal is approved or the user asks for it, each offered with the failure it
prevents, and nothing before the yes.

**What setup builds and what guide builds.** Setup builds the project-wide layer, never the work. The
guide skill builds each deliverable's own folder, README, plan doc (where the work itself is planned) and
stage gates. When a mechanism below belongs to one deliverable (a deck's timing model, a site's size
sweep), setup mentions it in the proposal as "guide adds this when you start the deck" and does
not build it. The same holds for deliverable folders: when the user asks for a layout for them during
setup, setup records it as a rule in `CLAUDE.md` (the project's start-here block), in the user's words,
and guide creates each folder by that rule when the deliverable starts.

| Kind of work | Setup builds | Guide adds per deliverable |
|---|---|---|
| Research data to analyze, qualitative or quantitative | An inbox (`raw/<source>/`) of files kept unchanged, and the watch-out list. Only when the user chooses it (below): one database, a pipeline, bases stored with percentages and n with averages, a data-quality log, filter checks; for qualitative data a codebook, counts by respondent (a person key for notes that cover several people) and a verbatim quote check; a data-health dashboard if they pick that too | The analysis plan; the data layer when a deliverable needs one and setup didn't build it; runs the project's checks at each gate |
| Research and writing drawn from many sources, with no numbers to compute (a research brief, a report from reading) | When the user chooses it: a sources list (`sources.md`: each source, its link, the date it was opened and what it supports) and a citation check that every source a draft cites is in the list and was opened | Sources opened and read, never snippets, each added to the list as it is opened |
| Research gathered across many sources, with data to compute | When the user chooses it: a research database, one record per source, each finding tied to its source, a log of what changed between pulls | Citation checks in review |
| Reports and docs | Nothing in a new setup; an audit may propose a voice and spelling check or a verbatim quote check | The plan doc and its decision log |
| Deep-dive research | Nothing beyond `CLAUDE.md`, unless it spans many sources: then the sources list (above) | Sources opened and read, never snippets; a citation check |
| Research design, such as surveys | Nothing project-wide | A review of the instrument against its objectives |
| Presentations | Nothing project-wide | Structure checks, a timing model, runtime checks, playback in the real setup |
| Websites and one-pagers | A rule that numbers come only from the source | A size sweep from phone to wide desktop, runtime checks, accessibility at milestones |
| Charts and dashboards of findings | With a database, the pipeline's export and its staleness check | The charts or dashboard themselves, through Plan, Design and Build |
| Designs | Nothing project-wide | Boards, standing rules per piece, a side-by-side check against the reference |
| Animated video | Nothing project-wide | Comments pinned to frames or time ranges, the plan's look over the tool's defaults, an export check |
| App builds and prototypes | Proposals only (`modes.md`, App repositories) | Proposals only |

Helper agents (planner, builder, reviewer) are added only by an audit's approved proposal or when the user
asks (`templates/agents/`).

## Research data: the data layer

Never by default, and never just because data files are present. Raise it in the sketch only for data
that keeps arriving: new pulls on a weekly or monthly cadence, or more than one pull expected before the
first output (`interview.md`, Q4). An annual survey with one export does not qualify: there, setup
recommends "Not now", and the guide skill sets up a database if a piece of work needs one. Never justify a
database by a comparison with data that isn't in the folder (last year's figure that only a note
mentions). When it qualifies, say it in one plain sentence ("Load each new file into one database, so
every number is worked out the same way"), offer "Not now" beside it, and build it only if the user
picks it. Otherwise leave it, and say where it will come from: the guide skill sets one up when a piece of
work needs it, or, when the guide skill isn't installed, the user asks Claude for one then. In an audit, it is
a candidate proposal when the evidence is there (`audit.md`).

Use `templates/research-db/` and follow its `README.md` for the file layout; that `README.md` is also
the `research/` folder's README (not `templates/README.md.tmpl`). Register each source with its record
key, what one row is: a respondent for a survey or interviews, or a label such as week, region, channel
or brand (several together if need be) for rows that aren't people; the README has the commands. Text
sources say how they find people: notes that cover several people in one file (weekly interview notes)
get a person marker, the line that starts each person's entry with their id, so people are counted by
id and never as files; one transcript per person is keyed by its file name; documents with no people
are keyed by file and never counted as people. Read the first lines of two files before choosing. The
pieces and the rule each one enforces:

| Piece | Rule | Prevents |
|---|---|---|
| `raw/<source>/` (the inbox) | Files land here, one folder per source, and are never edited, renamed or deleted. A manifest records each file's checksum on arrival. The README tells the user, in plain words, to drop every new pull here; if one lands elsewhere, ask before moving it in, then load it. Material received that isn't data (a questionnaire, a brief) goes in its own source folder, registered as kept files that are checksummed but not loaded. Notes the user collected from others (interview notes) are source material and come in like any pull; the user's own working notes stay outside the inbox (`interview.md` has the test). A folder where data already arrives stays where it is, registered with `--path` (`audit.md`, existing inbox) | A number that can't be traced back to an untouched original |
| One database (`schema.sql`) | The single source of truth. Every source loads here, never into side files | Two copies of the data that disagree |
| `pipeline/ingest.py` | Loads `raw/` into the database, re-runnable from scratch. Maps renamed columns explicitly: a per-source column map (`--map-column`, kept in `column_map`), and a file with a column its source never had and the map doesn't name is refused. A file sharing keys with another file of its source is refused until a decision names which counts (`--supersede`), allows the repeat (`--repeat-keys-ok`), or marks the source cumulative (`--cumulative`: each new pull supersedes the last on its own). A file that holds the same rows as an earlier pull under another name is refused as a copy, naming both, until a decision sets it aside (`--set-aside`) and the real pull is fetched again | Hand-edited tables; schema drift that silently drops or splits a column; last week's file loaded again as this week's |
| `pipeline/manifest.py` | Records and checks the checksums of every raw file, following linked folders with the same walk as ingest, and a hash of what each file loaded into the database; fails when it sees no file the database loaded, or when loaded data changed outside the scripts | A raw file edited after arrival; a value changed by hand in the database and then re-exported as data; a pull that repeats the last one; a check that passes because it saw nothing |
| Bases | Every stored percentage carries its count and its base, and the rule that set the base (who was asked). For row-keyed data the base is the rows or units the share is computed over (all mentions that week, across every brand), stored the same way. Every average (a mean rating) carries its n and the number of blanks left out, stored in `means` through `pipeline/means.py`; blanks are never counted as zero, and a source that gives averages is weighted by its counts | "40%" with no "of what"; a gated question reported on the full sample; a brand's share taken over the wrong week's total; an average rating with no n, or with blanks averaged in as zeros |
| Data-quality log | A table of every problem found: what, severity, where (file, row, identifier, kept in the flag's detail and never exported), what was done, when. Each entry has a short id. Ingest raises flags at load; `pipeline/flag.py` adds, lists and resolves one found later | Problems fixed silently and rediscovered later |
| Filter checks | Every filter is checked to change the count: a filter that returns zero rows, or returns the unfiltered count, fails | A filter that silently stops filtering when a value's coding changes |
| `pipeline/export.py` | Writes the numbers any page or dashboard reads, as aggregates only | Pages that compute their own numbers; row-level data leaking into a shared page |

**Load-time checks to write**, each as one rule in the check script, each proved with a planted fault.
Ingest already flags an exact repeated key (counting it once, from its earliest row, and the export refuses
until a decision says which row counts), a row whose id says test or dummy (leaving it out of respondent
counts; a column whose cells only say test, such as an A/B arm, is flagged for review and stays counted)
and a respondent source whose ids are plain numbers, and refuses a pull whose rows copy an earlier pull or
aren't saved as UTF-8; write the rest of this list for the data at hand:
- duplicate identifiers, and near-duplicate submissions minutes apart;
- test or dummy rows (by identifier pattern, text such as "test", or impossible values);
- zeros or blanks that mean "not asked" or "unknown" on a scale that has no zero, or on a gated question;
- identifiers that normalize to the same value (letter O for zero, spaces, case);
- a pull whose dates don't match its name (a copy whose dates were changed passes ingest's copy check);
- a value coded two ways across pulls (Y/N against yes/no);
- every percentage written to the export has a base.

Log each finding in the data-quality log as it is found (`pipeline/flag.py add`), with the evidence in
its detail, where it stays.

**Qualitative data adds:**
- a codebook: each theme, its definition, and an example in the respondent's words;
- coding stored per respondent and theme, so themes are counted by respondent, never by mention or by
  file. A person who raises the same theme three times counts once; a person interviewed twice is one
  respondent; a notes file covering several people counts each of them (the person marker, above). A
  source with no person key gets no person count at all: `ingest.py --people` refuses it, saying why;
- a verbatim check: every quote used anywhere matches its source text exactly.

**The user never works in the database directly** when they are not technical. They see findings in plain
words, the data-health dashboard and the READMEs; Claude queries the database for them. Write this rule
into the data folder's README.

## Research and writing: the sources list

For work drawn from many sources with no numbers to compute (a research brief, a report written from
reading, a literature review), the lighter choice is a list, not a database. Offer it in the sketch, after
the plain line of context, named by the problem it prevents: "A claim in the brief that rests on a source
nobody opened". Build it only if the user picks it:
- `sources.md` at the project's top level, from `templates/sources/sources.md`: one row per source, with
  an id (`S-1`), the source, its link or file, the date it was opened and what it supports. A row goes in
  when the source is opened and read, never from a search result's snippet.
- The citation check, `templates/checks/check_citations.py`, registered in `checks/check.sh`: drafts cite
  a source by id (`[S-3]`), and the check fails when a draft cites an id that isn't in the list, cites a
  source with no date opened, or links to an address the list doesn't hold. With no draft citing
  anything yet it prints `nothing to check yet:`. Prove it with a planted draft that cites a missing id.

Material the user collected for the work (saved articles, interview notes) still goes in the inbox; the
list records what was opened and what it supports, wherever it lives.

## Research gathered across many sources, with data to compute

When research spans many sources and yields numbers to compute (counts across sources, shares, ratings),
gathered by helper agents in parallel or over many weeks, offer a research database built from the same
template, by the same rule (the user's choice, never a default):
- one record per source: its address or file, when it was opened, who or what opened it, and its type;
- each finding tied to the source it came from, with the passage it rests on;
- a log of what changed between pulls: sources added, dropped or changed;
- a check that every cited finding points to a source that was opened, never a search snippet.

## The data-health dashboard

Offer it only alongside a database the user picked, for data that keeps arriving; it is never on by
default. In an audit it is a candidate proposal (`audit.md`). Build it from
`templates/dashboard/data-health.md`. It makes the data's state visible the way a plan doc makes
decisions visible. The mechanical checks still run; the dashboard does not replace them.

It shows:
- rows per source and per pull;
- bases beside every percentage;
- what each filter changed (rows before and after);
- open data-quality flags;
- what changed since the last pull.

Rules:
- It reads only what `pipeline/export.py` writes, never the database.
- Exports hold aggregates only: counts, totals, summaries. Never one row per person or respondent, because
  anyone who can open the dashboard can read its files. Data-quality flags export as counts by kind
  (`flags_by_kind`), plus each flag's short id, status, severity and a plain description that names no
  person, respondent or row number (`data_quality`); which rows stays in the database, and the export
  refuses text that names one. Respondent counts leave flagged test rows out.
- A check fails when the export is older than the database, so a new pull can't sit behind a stale page.
  Prove it: load a pull, run the check before exporting, see it fail.
- Build it as a Dashboard artifact when that type is listed; `data-health.md` says how to look it up and
  how to tell the account lacking it from a listing that failed. Otherwise, or in a run that can't publish,
  use the fallback page, `templates/dashboard/build_dashboard.py`: one plain HTML file built from the
  export, every number traced to its export file and column, with a check that fails when the page is
  older than the export (`data-health.md`, last section).
- The README's pull routine is: drop the pull in `raw/<source>/`, load it, rerun the analyses, run the
  checks (the stale-export check fails here, as it should), export, then republish the dashboard to the
  same address. Write that routine into the data folder's README. For ongoing work, propose an analysis
  check too (the research README's pattern: a script's `--check` fails when a pull was loaded after it
  last ran), so a pull loaded but not analyzed can't hide behind a refreshed export.

## Checks and hooks for any work

**Check scripts** start from `templates/checks/check.sh`.
- One rule per failure the approved proposal (or the user's ask) named. Fastest first. The template's own
  "Check scripts parse" stays only when the proposal named it; otherwise delete its line.
- A pass prints one line. A check that finds a problem already acknowledged passes with a `known:` line,
  which the ladder shows beside the "ok", and only a new case fails, so a check doesn't fail on the day
  it is installed over problems already found. A check with several cases asks about each one.
  - **Without a database,** problems are acknowledged in `checks/known.txt`, one line each: id (`K-n`),
    file, what's wrong, the decision or "open", and the date. A check asks with
    `checks/check.sh --known FILE "what's wrong"`; a listed case passes as `known: K-n …`, an unlisted
    one fails and prints the line to add. When a check catches a problem the watch-out list already
    names, it lists that problem here as "open" (the first piece of work
    handles it), and proves the check with a new, unlisted case.
  - **With a database,** the data-quality log does it: `known: DQ-n …` while the flag is open, and
    `known: DQ-n resolved by D-n` for good once a decision resolved it on a file that hasn't changed
    (`flag.py known DQ-n`, or case by case `flag.py known --file PATH --key KEY`). A flag closed without
    a decision, or one whose file changed, counts again.
  - The ladder confirms every `known:` line a check prints, not just the first; a line naming no listed
    problem or covering flag fails the check.
- A failure names what broke and the command that fixes it, and the fix must be true: check where the
  files it names really are. A changed or missing raw file is fetched again from its original source
  (the export or email it came from) or asked of the user, never "restored from backups", which hold
  database copies only; the manifest names which file changed.
- Prove each rule with a planted fault before listing it. A rule with nothing to check yet prints
  `nothing to check yet:` and what is missing, never a silent pass.
- Run them at the points the README names: after each pull, before anything is shared.

**Hooks** are few and quiet: each reports in one line and never blocks the finish (`shared/voice.md`,
Gates, hooks and reviews).
- **A quiet automatic check** (`templates/hooks/quiet-check.sh`; its header has the settings entry) is the
  recommended way to run a check nobody has to remember: a PostToolUse hook, scoped to the paths that
  matter (the pipeline, the schema, the deliverable's source), that runs only the fast checks after an
  edit there and, only when one fails, gives Claude one line of context. It never blocks and never runs
  the full test suite on every edit; the full ladder stays in `checks/check.sh`, before sharing. Propose
  it when a rule keeps being forgotten between runs of the ladder, and prove it like a check: plant the
  fault, make a matching edit, see the line; remove the fault, see silence.
- Add another hook only where a check script can't do the job.

**Listing.** Every check and hook goes in the project README's "What the checks mean" table (for a
one-off, under `## Checks` in `CLAUDE.md`): its name, what it checks, when it runs, and how to switch it
off. That list is the authority. A folder README (`research/`, say) may describe its own checks in plain
words, and points to it. A gate that isn't listed is a gate nobody can trust or turn off.

## The practices in `CLAUDE.md`

These say how Claude works in the folder; they go under Practices, never in Me, which holds only what
the user said. A new setup writes 3 to 7 (6 only for someone who isn't a developer or asked for plain
words); 1 and 2 only when helper agents were added, by an audit's approved proposal or the user's ask.
Existing setups are offered them and keep what they accept.

1. **Use helper agents for the work.** The main session plans and decides; helpers read, build and check,
   each with a complete brief. A helper's claim is re-checked by command before the user hears it.
2. **Route by kind of work.** Planning and building run on Opus at high effort; plan reviews on Sonnet,
   design and build reviews on the session's model, set per review. The agent definitions hold the rest.
3. **Talk a plan through first.** In short turns; once its shape is settled, a short Claude Doc the
   user can comment on, with chat carrying a note on what happens next and the link.
4. **Questions come as choices.** Multiple choice wherever an answer can be picked, the recommended
   option first.
5. **Say what was and wasn't done.** No message is worded as if a result is known before it is checked.
6. **Explain before jargon.** For a non-developer, or a user who asked for plain words: no invented
   shorthand, the user's words for their work, and a one-sentence explanation of a technical term the
   first time it appears. The short form (light mode) keeps this one practice for a non-developer.
7. **Keep `CLAUDE.md` lean.** Rules accumulate; prune them. Status is one dated line per project at
   most, never a paragraph; detail lives in the README.
