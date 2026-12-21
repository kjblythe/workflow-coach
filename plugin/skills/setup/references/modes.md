# Modes

Every new setup runs the same steps (SKILL.md); the first card's experience answer sets how setup speaks.
The mode decides how much gets written and how much gets explained. It never lowers the accuracy bar: a
newcomer's numbers and a developer's face the same watch-out list.

| Mode | When | Writes | Talks |
|---|---|---|---|
| New setup | No `CLAUDE.md`, or fresh `/init` output only | What the approved setup names | New to Claude Code: plain words, each new term explained once. Knows it: brief, no basics |
| Existing setup | A `CLAUDE.md` beyond fresh `/init` output | Only approved proposals: five from the read, up to ten with the user's own | Matches the user (`audit.md`, section 4) |
| Light | A one-off: guide hands it off with `light`, or the user picks it on the first card | A short `CLAUDE.md`; then into the guide skill | Matches the user |
| Proposals only | The user asks to hear, not to change | Nothing, the marker included | Matches the user |

## Detecting the mode

1. **Argument `light`, or the guide skill just handed off a one-off** → Light. Settled; don't ask.
2. **`CLAUDE.md` exists:** fresh `/init` output is a base for a new setup, kept whole. Anything more is an
   existing setup, with or without the marker. With the marker, it is a re-audit: say setup ran here
   before and you'll look for what has drifted.
3. **No `CLAUDE.md`** → a new setup.
4. **App signals** (`package.json`, `pyproject.toml`, `src/`, tests, CI) change what you may apply, not the
   mode: see App repositories.

When the signals conflict (the user says they are new, but the folder is a code repository), trust what
the user says about themselves for how you talk, and the folder for what you may change.

## New to Claude Code

Plain words. Explain each new kind of thing once, in one plain sentence, the first time it comes up;
these are starting points, in your own words for the user's situation:

| Term | One-sentence explanation |
|---|---|
| `CLAUDE.md` | A short file Claude reads at the start of every session, so it remembers who you are and how this project works. |
| README | A short note at the top of a folder saying what belongs there and the rules for it. |
| Inbox | The `raw/` folder: files go in here and are never edited, so there is always an untouched original to go back to. |
| Watch-out list | The problems found in your files, listed in `CLAUDE.md`, so every piece of work checks the figures it uses against them. |
| Check | A small script that looks for one known kind of mistake and says in one line whether it found it. |
| Database | One file that holds all your data in tables, so every number comes from the same place. |
| Base | The number a percentage is out of, such as "12 of 40", kept beside every percentage. |
| Dashboard | A page that shows the state of your data at a glance, rebuilt after each new batch. |
| Claude Doc | A page you open in your browser to read, edit and comment on, where plans go instead of long chat messages. |
| Auto mode | A mode, picked under the message box, in which Claude takes safe, routine actions without asking each time. Named only if the user keeps hitting permission prompts. |
| Setup marker | One hidden line at the end of `CLAUDE.md` that tells the guide skill setup has run here. |

A non-technical user never sees a database itself: Claude queries it for findings, summaries and the
dashboard. With a database, write that into the data folder's README as a rule.

## Knows Claude Code

Brief, with no basics. The folder's shape goes in the proposal's bullets for them to change, not in a
question. If they want something more (a check now, helper agents, a database), they'll say so through
"Change something first" or "Other"; build it as `work-types.md` says, without the explanations.

## Existing setup

Follow `audit.md` from start to finish: the read, the ranking, the agreement turn, the proposal Doc, the
comment loop and the approval card. Talk at the user's level, settled by the first of these that says
anything: their answer to the experience question, their own words in the opening, what `CLAUDE.md`
notes about them ("not a developer"), else plain words.

## Light

A one-off in a single folder. Keep it short and get the user to their work.

**Asks** at most one card, with the first card's questions still open except scope (`interview.md`, The
first card): their experience and their role. Don't ask whether the work is a one-off again.

**Reads** what is there (SKILL.md, step 1). Only when the guide skill isn't installed does it read the
files themselves, quickly and without helpers, to spot obvious disagreements between them (two totals for
the same thing, two dates for one event) for the closing line. With the guide skill installed, guide reads
the material when the work starts.

**Writes** a short `CLAUDE.md` from the short form of `templates/CLAUDE.md.tmpl`: who the user is and how
to speak to them, only as they said it (or a pointer to their writing-style profile); the work in one
line; for a user who isn't a developer, the explain-before-jargon practice; an
empty `## Checks` heading, where guide lists any check it builds; the marker last. A `CLAUDE.md` that is
already there is never replaced: add only what is missing.

**Doesn't write** folders, READMEs, agent definitions, hooks, checks or a database. No Doc.

**The okay** is one card after a recap that shows the file's lines: "Write this CLAUDE.md?" (header
"CLAUDE.md"), or "Add these lines to your CLAUDE.md?" for an existing one, with "Yes, write it" ·
"Change something first" · "I have a question" · "Not now" ("Claude writes nothing and carries on
without a setup"), the lines in every option's `preview`, no option marked
recommended. "Change something first" gets the change made, the lines shown again and the same card.
"Not now" writes nothing and hands back to the guide skill (SKILL.md, If the user declines).

**Ends** by handing to the guide skill in one line that names the user's piece of work in their words:
back where guide left off, or straight into `/workflow-coach:guide` for the task. Guide asks what the output is
for, who will see it and by when, so setup never does.

**Without the guide skill,** the closing has no README, inbox or folder wording, a line each: what the
guide skill does and how to get it; the next step (ask Claude for the deliverable directly, named in the
user's words); and, only if the quick read found any, the obvious disagreements between the files, naming
the files.

## Proposals only

Show what you'd set up (or an audit's proposals) the same way, then close with "Nothing in the folder was
changed, and nothing will be." No card, nothing written, the marker included. An audit's proposal Doc is
the exception that may be created, since it lives outside the folder (`audit.md`).

## App repositories

A folder with application code, tests or CI is a developer's workspace with a workflow that already works.

- **Proposals only.** Present every suggestion for approval. Apply nothing by default, and write nothing
  into the repository while proposing.
- **What an approved change may touch:** additions such as agent definitions in `.claude/agents/`, a
  quiet hook in `.claude/settings.json`, a short section in `CLAUDE.md`, the marker. Show each before
  writing it.
- **What it never touches:** the build, test, lint or type-check commands, the branch and pull request
  rules, CI files, package files, or the developer's own `CLAUDE.md` conventions. If one of these could be
  better, say so as a proposal and leave the change to the developer.
- **Not a code review.** A bug noticed in passing gets one line at most, pointing to `/code-review`.
- **Respect git.** Don't commit. If nothing was approved, `GIT_OPTIONAL_LOCKS=0 git status` shows nothing
  new at the end.

Good proposals for an app repository usually turn a written convention into a quiet check, for example a
rule in `CLAUDE.md` such as "run the tests and the type check before calling anything done" with nothing
enforcing it: a check script, or the quiet automatic check (`work-types.md`) running only the fast part,
never the full test suite on every edit.
