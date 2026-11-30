# Auditing an existing setup

A `CLAUDE.md` is already there. The setup works well enough that someone has been using it, so the job is
to find where it could quietly produce a wrong answer, and to propose the few changes that would stop it.
Nothing is applied without the user's yes, and nothing that works is restructured.

## 1. Read everything first

Read before forming a view. Use Bash and Read; change nothing.

- `CLAUDE.md` in full, and `~/.claude/CLAUDE.md` if it exists.
- Every README, and any decision log, to-do or handoff file.
- `.claude/settings.json`, `.claude/settings.local.json`, `.claude/agents/`, registered hooks, and any
  check or commit scripts.
- The data: every folder of exports or pulls, with file names, sizes, dates and checksums. Open the data
  itself with scripts: row counts per file, column names per file, identifier columns.
- The scripts that compute numbers, and where their output goes.
- The notes or drafts where numbers end up, so you can trace a reported number back to its source.
- `GIT_OPTIONAL_LOCKS=0 git log --oneline -20` if it is a repository, to see how the project actually
  moves. Every git read carries `GIT_OPTIONAL_LOCKS=0`, so it never touches the index (SKILL.md, step 1).

**When the data must not be opened** (the user, `CLAUDE.md` or a README says so, or it is sensitive
per-person data you have no need to read): audit the structure, scripts, manifests, checksums and file
names only; never open the data files. Say so in the proposal's Not checked line, and word every finding
as what the structure shows, not what the data holds.

For large folders, send helper agents in parallel with the digest brief in `interview.md`, adding: "Also
report any rule written in a README or `CLAUDE.md` that nothing checks, and any number in notes or drafts
that you can't trace to a script." Re-check each claim a helper reports with your own command before it
reaches the user or the proposal (SKILL.md, Rules that hold throughout).

## The first call

After the read, one `AskUserQuestion` call asks only what is still open, after a recap whose bold lead
says what you read ("**I've read the notes, the data files and the scripts.**"), not what you found:
findings wait until the user has said who they are.
- **Who the user is,** unless the opening or a note in `CLAUDE.md` says it: their experience with Claude
  Code ("New to it" · "I know it") and their role in this project (two or three options drawn from the
  folder, such as "I run the numbers" or "I review them"). No "(Recommended)" on either.
- **Apply or proposals only:** whether approved changes are applied, or the run only proposes. Not when
  the user asked to keep it quick (section 5's quick path covers it).
- **Which folders,** in a workspace that holds several repositories or projects: the whole workspace, or
  one option for each of the two or three folders with the most at stake.

When the opening settles all of it ("Audit this workspace, proposals only"), skip the call and say in the
recap what you took as settled. Never offer to rebuild a working setup from scratch.

## 2. Find the failures waiting to happen

Look for these first. Each row is a pattern, the evidence that shows it, and the kind of change that
prevents it. A pattern without evidence in this folder is not a finding.

| Pattern | Evidence to look for | What a proposal adds |
|---|---|---|
| Per-person data where others can open it | A shared page, export or synced folder that holds one row per person, ids, contact details or verbatims | Exports of totals and summaries only, with a refusal for row-level data, ids and row numbers |
| Data arriving on a schedule with no database behind it | Several dated exports read one at a time; numbers retyped into notes | One database loaded from the raw files, a pipeline that computes every number, a data-quality log |
| Problems in the data going unseen between pulls | A database for ongoing work and no data-health dashboard | The data-health dashboard (`work-types.md`), one proposal for this one failure, ranked like any other |
| A repeated or stale pull | Two files with the same checksum, or a file whose dates don't match its name | A check that each pull's dates match its name and that it differs from the previous pull |
| A rule that lives only as a convention | "Always exclude X", "run the tests before calling it done", with nothing that checks it | A check script with one rule for it, proved by a planted fault |
| A filter that doesn't filter | A filtered count equal to zero, or equal to the unfiltered total; values coded two ways across files | A check that fails when a filter returns zero or returns the unfiltered count |
| Schema drift | A renamed column, a split or merged category between files; comparisons made across the change | A column map at load that refuses a new column nobody mapped (a flag on comparisons that cross the change is a second proposal) |
| A hand-typed number | A number in notes or a draft that differs from what the data gives | Numbers come only from scripts; a check that every shared number traces to the pipeline |
| A percentage without its base | Percentages in notes or drafts with no "of N" | Bases stored beside every percentage, and a check that refuses a percentage without one |
| A stale status paragraph in `CLAUDE.md` | "As of" a date weeks old; counts that no longer match the folder | Cut it to one dated line per project; the detail moves to the README |
| A `CLAUDE.md` that has grown long | Rules repeated, contradicted, or only relevant to finished work | Prune to what every session needs; move the rest to the folder READMEs |
| No agent routing | No `.claude/agents/`; every task at one model and effort | Planner, builder and reviewer definitions with fixed effort |
| Reviews by the same session that did the work | No reviewer agent; "reviewed" claims with no fresh read | A reviewer agent at medium effort, used by the check skill |
| A hook that blocks the finish | A Stop hook that returns a block | Replace it with a check that reports in one line; no hook blocks the finish |
| Gates nobody can see | Checks or hooks that exist but are not listed anywhere | List each in the project README (or under Checks in `CLAUDE.md` for a one-off): what, when, how to switch off |
| Raw files edited in place | Modified dates on raw files after their arrival; no untouched copy | An inbox (`raw/<source>/`) whose files are never edited, with a checksum manifest |

**An existing inbox stays where it is.** When the project already has a folder where data arrives
(`pulls/`, say), a proposed database goes behind it without restructuring: register that folder as a
source where it is (`ingest.py --add-source ... --path ../pulls`), never move its files or invent a link
to it, and prove it with the manifest (`manifest.py --check` passes after the first load and fails on a
planted edit to a file there). When a file there must be fetched again, save the new copy beside the
original under a name that keeps the folder's own naming rule (`pull_2026-04-06.v2.csv`), record why in
a decision, name which file counts (`ingest.py --supersede OLD NEW --decision D-n`; ingest refuses the
copy until then, and the manifest shows the pair), and leave the original untouched.

Also look past this list. The best finding is often specific to the project: a step everyone does by
memory, a number that has been wrong once already, a convention the notes break.

**Check every claim before it goes in the proposal.** "These two pulls are identical" needs a checksum
comparison. "The total includes test rows" needs the query that shows it. Run the command, keep the output,
and quote it in the Doc's For Claude section.

**Not a code review.** If you notice a bug in application code, mention it in one line at most and point
to `/code-review`. Don't count it as one of the five.

## 3. Rank and cut to five

**The five limit your list, never the user's.** Anything the user asks for along the way (in chat or in a
Doc comment: "add a dashboard too") joins the list as its own proposal, ranked with the rest, up to ten
in all. Never ask them to swap one out or move it to "Found but not proposed". The Doc's word budget grows
by about 80 words for each one they add. Past ten, say once in plain words that the list is long enough to
decide on now, and offer the rest as a second round after these are applied.

**Rank by usefulness:** how much each change does for the goal the user gave, counting every failure it
prevents, now and later. A change that fixes a whole kind of problem outranks a check that catches one
case of it, and **a change that would remove the cause of other findings ranks first** (one shared source
that computes every figure the same way, say, when the other findings are figures computed by hand): those
findings become its evidence, and the checks for them follow it. Personal data exposed always comes first
(item 1 below). So does a wrong number already in front of a decision-maker, unless the first-ranked
change is the one that fixes it. Use the order below to judge single failures and to break ties, then
how strong the evidence is. The user never sees the word "harm": lists say "most useful first".

1. Sensitive or per-person data exposed (a shared page, export or folder that shows one row per person,
   their ids or their words where others can open it), and a wrong number or claim reaching a
   decision-maker or anyone outside the project. These two share the top.
2. A wrong number inside the project that later work builds on.
3. Lost or overwritten work.
4. Time wasted, or a check that runs but proves nothing.
5. Friction: prompts, repetition, a long `CLAUDE.md`.

Something already happening (the evidence shows a wrong number in a draft) outranks something that could
happen. Propose five at most from your own read, across the whole audit: a workspace of several repositories or projects
still gets five in total, within the folders the user chose in the first call. If you found more, list
the rest in one line each under "Found but not proposed this time", in the Doc's For Claude section; the
Doc's opening sentence says how many there are, so the user knows they exist.

**One proposal prevents one failure.** Never bundle several rules or failures into one proposal to stay
under the cap ("three new checks" is three proposals). Split them, rank them, and cut to five; the rest
go under "Found but not proposed this time". Before the Doc goes out, read each Prevents line: if it
names two failures, or its Change fixes two things that fail separately, split it or cut one. One run
bundled "the final report isn't scanned" with "the source is pinned to a superseded file"; those are
two proposals.

**For a user who knows Claude Code, the candidates include** agent routing (planner and builder agents
on Opus at high effort, a reviewer at medium), quiet gates, the check skill's reviewer agent, and the
guide skill's Plan stage (a plan doc, its decision log and its gates for each
deliverable). Each one the setup lacks is a candidate, named by the failure it prevents and ranked with
the findings above in the same order. Don't leave the Plan stage off the list: decisions that live
only in chat are lost work, and a deliverable with no gates is how a wrong number reaches a
decision-maker.

**Agree what to write up before writing it** (`shared/planning-funnel.md`, shortened because the read is
done). Scope and kind of help come first, agreed in chat: which folders, and whether approved changes
will be applied or the run is proposals only. The first call asks whichever is open (above),
and the opening message often settles both. Then one sketching turn: a bold lead line on what the read
found and why it matters, then two or three short bullets, as a recap (`shared/voice.md`, Recap, then the
card), and one `AskUserQuestion` multi-select, "Which of these should I write up
as proposals?", one option per ranked proposal (the change and the failure it prevents, a few words
each, most useful first; five spread over two questions in the same call). Say once that the user can
ask questions or change the focus. Any pick is the yes to write those, and no Doc is written before it;
a question or a change through "Other" gets an answer and the list again. When nothing else was open,
this call comes after the user has said who they are, and its lead line carries the most harmful finding
(The first call). What wasn't picked goes under "Found but not proposed this time".

**When data arrives on a schedule with no database behind it, the database is always one of the
options** (the table in section 2, first row), even when other failures outrank it: one option, with a
one-sentence reason tied to the user's goal, in their words (how often new data arrives, and what the
numbers are for). It counts toward the five. It is built only if picked and then
approved.

## 4. Write the proposal

The proposal is the audit's plan, and like a new setup's plan it is about how the folder is set up, not
the work in it: the ranked proposals for improving the setup (a check, a rule, a README, an agent, a
hook), one failure each. Never an analysis plan, a finding or a deliverable step; those are the guide skill's.

In a Claude Doc. When the Docs type is not listed or the listing failed (say which in one line, as
`shared/voice.md`, Long content goes in a Doc, says), write `setup-proposal.md` with the same content; in a proposals-only run
or an app repository, put that file outside the project (your scratch or temp directory) and give its
path, so nothing in the project changes. Keep it short for a user who asked for speed; it is still a
Doc. Lead with one sentence: how many proposals, the most important failure they prevent, and how many
more were found but not proposed (listed under For Claude), if any.

**Budget: about 600 words before the For Claude section.** Draft the Doc in a scratch file first, count
the words above For Claude (`wc -w`), and trim to the budget before the Doc is created; detail that
doesn't fit moves to For Claude or is cut.

Each proposal, in this shape:

```
1. [Short name of the change]
   Prevents: [one failure, in one sentence]
   Evidence: [one plain line: what shows it, in words ("the March file has two rows for the same store")]
   Change: [exactly what would be added or edited, file by file]
```

A proposal that would create `checks/check.sh` from the template says in its Change line that the file
also brings a check that the check scripts themselves run, so that check is approved with it.

Then:
- **Working parts I'm leaving alone:** name them, in one line. Folder layouts, scripts and routines that
  work are never proposed for restructuring.
- **Things I noticed that your next piece of work will need to handle,** if any, as in a new setup's
  watch-out list (SKILL.md, step 2) and for any kind of work: problems in the data itself (a repeated row, a number
  in a draft the data doesn't give), gaps between notes and their sources, rules in the user's own
  documents that nothing checks yet, and missing inputs. Plain words, one line each, **five lines at
  most** (a line may cover several problems of one kind; the rest go in For Claude). They may be a
  proposal's evidence (why a check is needed), but fixing them is the guide skill's job, never a proposal.
- **Not checked:** one line: what the audit didn't look at, most important first, and why (data that
  must not be opened, a folder outside the chosen scope).
- **For Claude,** last, outside the budget: for each proposal, the commands behind its evidence with
  their output quoted, its **Leaves alone** line (what stays exactly as it is) and its **Switch off**
  line (how to remove or disable it); when `CLAUDE.md` lacks the setup marker and the run isn't
  proposals only, one line that it will be offered if anything is applied (an internal mechanic, so
  never above For Claude, and not counted among the five); then **Found but not proposed this time**, one line per item, if
  any, and no sub-bullets: the failure and where it shows, in one sentence; then any noticed problems
  beyond the five lines.

For every user, seasoned or new, the visible Evidence line is one plain line, and the commands and their
output go in the Doc's closing For Claude section (SKILL.md, Rules that hold throughout).

**How to speak to the user in an audit.** Settle it before the first reply and keep it for the whole
run, from this evidence, in this order; the first that says anything decides:
1. **The user's own words in the opening message** ("I'm new to Claude Code", "I inherited this folder",
   "I'm not technical"). They win over anything a file says.
2. **What `CLAUDE.md` or `~/.claude/CLAUDE.md` notes about the user** ("not a developer", "explain
   terms", "technical and brief"). Only a note about the user counts: a `CLAUDE.md` full of build
   commands says what the project is, not who the user is.
3. **Neither says:** plain words by default.

When the opening or a note says the user is new or not a developer, speak as for someone new
(`modes.md`, New to Claude Code): plain words, each technical term explained in one sentence the first time it comes up,
and the sentence on what a Claude Doc is before the first link (section 5). Plain words by default (3)
also explain each term once. Ask about experience and role only in the first call, and only when
neither the opening nor a note about the user says them (The first call). Ask one plain question about tone only if
the audit will write voice notes (a `CLAUDE.md` proposal on how to speak to the user; `interview.md`,
Before asking anything), and offer its options without a "(Recommended)".

Label every proposal as your proposal. Teammates and their existing choices are peers: describe what the
change adds, never why the current way is wrong.

## 5. Comments, then approval

Open the Doc beside the chat, then end the turn on the what-happens-next recap from
`shared/planning-funnel.md` (stage 5), its last bullet adapted to the run: "Nothing is applied until you approve it". A proposals-only run has no agreed
shape to match and nothing to build, so it sends this instead, and no question follows it:

> **Here's the proposal:** [link]
> - Read it through.
> - Leave as many comments as you like (or edit the text directly), then tell me here.
> - Questions are welcome.
> - Nothing in the project was changed, and nothing will be.
>
> **TO COMMENT: HIGHLIGHT THE TEXT, CLICK THE COMMENT BUBBLE, UNTICK "@CLAUDE", THEN POST.**

An audit's proposals show how the folder is set up for the user's needs, never the work in it: the work
is planned with the guide skill, one plan per piece of work.

For a user new to Claude Code or not a developer (by the order in section 4), open the message once with
one plain sentence: "This is how we'll work on every piece of work with the guide skill: I write
a short plan, you read it and edit or comment, and we change it until it's right. This one is only about
how your folder is set up.", and the one sentence before the link on what a Claude Doc is.

**A proposals-only run (the user asked for proposals only) ends with the Doc** and that message; there
is nothing to decide, so no question after the link and no approval questions. Write nothing, the marker
included, and don't ask about it. If the user comments later, run the comment loop below.

In every other run, ask one `AskUserQuestion` question after the link, "Where are you with the
proposals?", with "I've left comments" · "Looks good, let's decide" · "I have a question". Never offer "one more round of comments" before the user has left
any. "I've left comments" runs the comment loop from `shared/voice.md` ("Working in a Doc the user
comments on"): read every open thread, decide related threads together, apply each edit as a whole block,
reply in each thread with what changed or why nothing did, and leave every thread open. After each round,
count the words above For Claude again; if the round pushed the Doc past about 600, trim it back first
(detail to For Claude, never what a comment asked for) and say in one line what moved. Then ask "The
comments are addressed. What next?" with "Decide now" · "More comments" · "I have a question". "More
comments" waits for the next round; the question comes back after it. "Looks good, let's decide" is the
same as "Decide now".

On "Decide now", ask for a decision on each proposal: one yes-or-no question per proposal ("Apply" / "Not
now"), two questions per `AskUserQuestion` call at most, never four, so five proposals take three calls.
A follow-up that depends on an answer (a date for the status line, a name) is never in the same call as
that proposal's yes-or-no: ask it after, and only if the answer was "Apply".
Nothing is approved by silence or by a comment that only praises it.

Then the marker, when `CLAUDE.md` lacks it and at least one proposal was approved: one question, "Yes
(Recommended)" first. If every proposal was declined, don't ask it and write nothing.

**When the user asked to keep it quick (and not proposals only),** don't run a separate comment round and
then the yes-or-no calls, and never ask "apply, or just list?" first: the multi-select covers both. Send
the Doc link and the message (its "tell me here" line becomes this question) with one `AskUserQuestion`
call: one multi-select question, "Which should I apply?", one option per proposal plus "None for now" (a
question takes four options, so four or five proposals spread over two multi-select questions in the same
call, with "None for now" in the last). If the user comments in the Doc instead, run the comment loop
once, trim back to the budget if the round pushed past it, then ask the same call again. When `CLAUDE.md`
lacks the marker, the marker question, worded "If you apply any of these, also add the one hidden line to
`CLAUDE.md` that tells the guide skill setup ran here?", "Yes (Recommended)" first, rides in the same call only
when the proposals fit one question (three or fewer); otherwise it is a call of its own, asked once
something is picked. A call never holds more than two questions. If nothing is picked, or only "None for
now", write nothing, the marker included.

"Just tell me if there's anything worth adding", "just list them" and the like are a proposals-only
request (SKILL.md, Arguments), not a quick one: the run ends with the Doc, as above.

## 6. Apply and confirm

- Apply only the approved proposals, one at a time. After each, re-read the changed file in full and run
  any check it added, proving it with a planted fault. A problem the new check finds that the Doc
  already names is acknowledged, in `checks/known.txt` or through its data-quality flag
  (`work-types.md`, Checks and hooks), so the check fails only on a new case.
- Never touch files outside the approved changes. Scripts and data folders that work stay byte for byte
  the same.
- Finish with a short summary: what was applied (count and names), what was declined, what was left alone,
  and whether the marker was written. If the folder is a git repository, say how to see the changes
  (`git diff`); don't commit.

## Re-audits

When the marker is already there, setup ran before. Read the same way, and compare against what the
README and `CLAUDE.md` say the setup is: gates listed but missing, gates present but not listed, folders
that drifted from their README rules, and a `CLAUDE.md` that has grown. The same limits apply: five
proposals at most, nothing applied without a yes.
