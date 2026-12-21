---
name: setup
description: Gets a folder ready for Claude Code in a few minutes. Reads the files itself, asks about the user and the folder on one card, shows a short proposed setup in chat for one yes, then writes a CLAUDE.md that knows the user and lists what to watch out for in their files, with folders and READMEs for a home of ongoing work. A one-off gets a short CLAUDE.md and goes straight to the guide skill. When a CLAUDE.md exists, it audits the setup and proposes ranked improvements, applying only what is approved. Use when starting a project folder, organizing dropped-in files for Claude Code, writing or improving a CLAUDE.md or project structure, auditing a project's setup, or when the guide skill finds no setup marker. Also `/setup feedback`. Not for account, plugin, connector or writing-voice setup, a code review, or an app's build workflow.
allowed-tools: Read(/${CLAUDE_PLUGIN_ROOT}/**)
metadata:
  version: "2.1.1"
  owner: Kyle Blythe
---

# workflow-coach:setup

Setup gets a folder ready for Claude Code and gets the user to their work. What it leaves is a short
`CLAUDE.md` (the file Claude reads at the start of every session): who the user is, how to speak to them,
what the work is, and what to watch out for in their files, so a wrong number is caught when a piece of
work uses it. A home for ongoing work also gets its folders, each with a README. It ends with the setup
marker the guide skill checks for, and hands over.

**Setup stays light:** a card or two, a few minutes, nothing built that the first piece of work doesn't
need. Checks are built later, by the guide skill at Build, for the figures a piece actually uses.

The skills ship together in the Workflow Coach plugin (`workflow-coach`), so users type them bare:
`/setup`, `/guide`, `/check` and `/publish`. The long form, such as `/workflow-coach:guide`, is needed
only when a Claude Code command, another plugin or one of the user's own skills has taken the short name.
This file calls them the setup, guide and check skills.

**Arguments:** `$ARGUMENTS`

- First word `feedback`: follow [shared/feedback.md](../../shared/feedback.md) and do
  nothing else. This skill's short name there is `setup`; its stage names are at the end of this file.
- First word `light`: the guide skill handed off a one-off. Run Light mode
  ([references/modes.md](references/modes.md), Light).
- Anything else is the user's opening message. Treat it as answers already given: "I'm new to Claude
  Code" settles the experience question. "Proposals only", "don't change anything", "just tell me if
  there's anything worth adding" and the like ask to hear, not to change: apply nothing, not even the
  marker.

**Shared rules.** `shared/<file>` in this skill's files means the plugin's one shared folder: `../../shared/` from this skill's folder.

## Before your first reply

1. Read [shared/voice.md](../../shared/voice.md). It governs every message: a recap before every card
   (Recap, then the card), multiple choice, plain words, "my proposal" until the user accepts it, and
   planned work described as planned until it is approved and written. Where voice.md and this file
   differ (asking about tone, and in an audit the user's opening words coming before `CLAUDE.md`'s note
   on them), this file wins.
2. Run step 1 silently. Say nothing about the folder until you have looked, and word no message as if
   you know a result you haven't checked.

## The steps

| Step | Read |
|---|---|
| 1. Check what's there (silent) | [references/audit.md](references/audit.md), section 1, when a `CLAUDE.md` is more than fresh `/init` output |
| 2. Read the folder yourself (silent) | [references/interview.md](references/interview.md), The digest brief, only for a big folder |
| 3. One card: about you and the folder | [references/interview.md](references/interview.md), The first card; [references/modes.md](references/modes.md) |
| 4. The proposed setup, and one card to approve it | [references/interview.md](references/interview.md), Only when it changes the setup |
| 5. Write what was approved | [references/work-types.md](references/work-types.md) only for a database or a sources list the user picked |
| 6. Hand over | |

Put the stages in the session's task list ([shared/task-list.md](../../shared/task-list.md)): About you
and the folder · Your setup · Write it · Hand over. Explain each stage in a sentence when the user
reaches it, never up front. **Pace:** one step at a time up to the yes; after it, the writing runs
through without stopping.

**Two cards and a few minutes for a new setup; three at most,** when the database question or another
follow-up adds one (plus, in a worktree, the offer at hand-over to bring the changes over). An existing `CLAUDE.md` runs [references/audit.md](references/audit.md) in place of steps 3
to 5. A one-off (guide's `light`, or picked on the first card) runs Light mode. Proposals only writes
nothing. An app repository gets proposals only ([references/modes.md](references/modes.md), App
repositories).

**Keep it in proportion to the folder.** A folder of a dozen files gets a `CLAUDE.md` of about a screen
and nothing else; folders only for a home of ongoing work or when the user asks for them.

### 1. Check what's there

Look before you speak; change nothing. One shell call for the listing and git, Read for files
(voice.md, Fewer approvals).

- **The folder:** a listing with each file's size and date, three levels deep (in a big folder,
  summarized by subfolder). Note data files, documents, code, and anything dated or numbered as a
  recurring pull. Count the files.
- **CLAUDE.md:** whether it exists, and whether it carries the marker, `<!-- workflow-coach-setup: v1 -->`.
  Fresh `/init` output (only commands, layout
  and architecture, no rules the user added) is a base to keep and add to. **Anything more means an
  audit:** do the full read in [references/audit.md](references/audit.md), section 1, before your first
  reply.
- **Project settings:** `.claude/settings.json`, `.claude/settings.local.json`, `.claude/agents/`,
  `.claude/skills/`, any hooks already registered.
- **The user's own settings,** read only: `~/.claude/CLAUDE.md`, and the names in `~/.claude/agents/`
  and `~/.claude/skills/`. Never print all of `~/.claude/settings.json`: it holds settings for other
  work. A role or voice note in `~/.claude/CLAUDE.md` is used, not asked again; a writing-style profile it
  names is what `CLAUDE.md` points to. These never settle the user's
  experience with Claude Code: IT may have put them there.
- **Installed skills:** whether `workflow-coach:guide` and `workflow-coach:check` are in this session's list of
  available skills (that list is the answer; don't search the disk).
- **Code and git:** `GIT_OPTIONAL_LOCKS=0 git status` and the branch, if it is a repository. On a Mac,
  run `xcode-select -p` first; if it fails, never run `git` or `python3` this session (either opens
  Apple's installer): look for a `.git` folder instead, and count with `awk` in step 2. Then nothing
  that runs on Python is offered or built (a database, a sources list and its check, any check script):
  if one comes up, name it as waiting on Apple's developer tools. Every git
  read carries `GIT_OPTIONAL_LOCKS=0`, so it never touches the index. App signals (`package.json`,
  `pyproject.toml`, `src/`, tests, CI files) mean proposals only.
- **Where this session works:** a working directory inside `.claude/worktrees/` is a separate copy of
  the user's folder on its own branch, so nothing setup writes shows in their folder until it is
  brought back. Say so in the proposal; the offer comes at hand-over.

Keep a private list of what you checked. Every claim you later make about the folder comes from it or
from your own reading.

### 2. Read the folder yourself

Read the material before the first card, in one message of parallel Read calls: what the opening
points at, the data, the notes, the drafts. Count with one script, never by eye. A folder of more than
about 50 files may have helpers read it in parallel ([references/interview.md](references/interview.md),
The digest brief); re-check every claim a helper reports with your own command before you state it.
Light mode with the guide skill installed reads nothing yet: guide reads the material when the work
starts.

**What you note becomes the watch-out list:** anything that would make a number or a claim wrong if
nobody checked it (a repeated row or file, test rows, a 0 that means "not asked", a value coded two ways,
a smaller base), a claim in the user's notes the data doesn't support (checked by a count with repeats
removed, never a raw row count), two documents that disagree, a rule a document sets that nothing checks
yet, and an input the notes rely on that isn't in the folder. Each with its evidence: the file, the row,
the passage.

### 3. One card: about you and the folder

The recap before it is a bold lead with the single most important checked fact, worded as what the check
showed ("**Two of your weekly files are identical.**"), and the `**Next card:**` line. Then one
`AskUserQuestion` call, up to four questions, only what the opening and `~/.claude/CLAUDE.md` leave open
([references/interview.md](references/interview.md), The first card):

- **Your experience with Claude Code** (sets how to speak to them; no "(Recommended)": it is their fact);
- **Your role in this work,** two or three options drawn from the files (who runs, presents or reviews
  it), no "(Recommended)": it is their fact;
- **What this folder is for,** options drawn from the files;
- **One-off, or a home for ongoing work** (a one-off runs Light mode).

How they like to shape a plan is not setup's to ask: the guide skill asks it at the first plan and
records it. With nothing left open, no card: say in the recap's bullets what you took, and go to step 4. For an existing `CLAUDE.md`, the call asks what the audit still needs
([references/audit.md](references/audit.md), The first call).

### 4. The proposed setup, and one card to approve it

Ask one more card first only when its answer changes what setup writes
([references/interview.md](references/interview.md), Only when it changes the setup): a database, for
data that keeps arriving; a file that mixes the user's own notes with collected ones, when they asked
for folders. Everything else is stated in the proposal, where "Change something first" can change it.

**The proposal is a recap:** "**Here's how I'd set up your folder:**" and three to five short bullets:
- who you are and how I'll speak to you, from your answers;
- what the folder is for, and its shape (a home: the inbox and one folder per area; a one-off: nothing
  but `CLAUDE.md`);
- what to watch out for in the files: the two or three that matter most, which `CLAUDE.md` will list;
- that the files stay where they are (or the moves the user asked for), with a few lines in `CLAUDE.md`
  on how I'll work here (plain words, choices as cards, plans talked through first), and, in a
  worktree, that the changes land on a separate copy until brought back.

It ends with `**Next card:** whether to set up your folder like this`. The card: "Set up your folder like
this?" (header "Setup") with "Yes, set it up" · "Change something first" · "I have a question" · "Not
now" ("Claude writes nothing and carries on without a setup"), the same
bullets in every option's `preview`, no option marked recommended. "Change something first" takes the
change and shows the setup again with the same card. "Not now" ends setup (Every mode ends with the
marker, If the user declines). Write nothing before a yes, even for a user who said
"just set it up". Until then, describe the work as planned ("I'd list the repeated week in
`CLAUDE.md`"), in your thinking too. The yes on this card is setup's check: setup starts no review of its
own. A proposals-only run shows the setup with the line "Nothing in the folder was changed, and nothing
will be." and no card.

### 5. Write what was approved

One progress line as it starts ("Writing your `CLAUDE.md` now"), then only a line if something goes wrong.
Write only what the approved setup names, in this order:

1. **`CLAUDE.md`,** from [templates/CLAUDE.md.tmpl](templates/CLAUDE.md.tmpl) (its short form for a
   one-off). Fresh `/init` output is kept whole and added to. Me holds only what the user said, in their
   words (role, how to speak to them); the work in a line; **Watch out for**, the
   list from step 2, most harmful first, each naming its file; for a home, a "start here" pointer to the
   project README and the rule for deliverable folders; the practices for how Claude works here
   ([references/work-types.md](references/work-types.md), last section); a `## Checks` heading, empty
   until guide adds one; the marker last.
2. **Folders and READMEs, for a home only:** the inbox `raw/<source>/` ("files go in here and are never
   edited"), one folder per area of work, a README in each from
   [templates/README.md.tmpl](templates/README.md.tmpl). Move collected material (exports, documents
   from elsewhere, notes taken from other people) into the inbox only if the setup said so, and confirm
   every file arrived unchanged (same count, same checksums). The user's own working notes never go in
   the inbox. Deliverable folders belong to the guide skill; a layout the user asks for is recorded in
   `CLAUDE.md` as a rule, in their words.
3. **A database or a sources list,** only when the user picked it: a helper builds it now, from its
   template, and proves its checks ([references/work-types.md](references/work-types.md)). Its brief
   carries step 1's developer-tools result.

Re-read what you wrote against the approved bullets before saying it is done.

### 6. Hand over

A short recap: a bold lead on what the folder now knows ("**Your folder is set up, and it will remember
you.**"), then up to three bullets: what it knows about them and their work, where their files are, and
what `CLAUDE.md` will warn about. Then the one next step, named concretely, usually `/guide` on
their first piece of work. In a worktree, a card offers to bring the changes into their folder ("Yes,
bring them over (Recommended)" · "Not now"). No folder tree, no explanation of how `CLAUDE.md` works.

Name a skill as a next step only if step 1 found it installed. Without the guide skill, say in one line
what it does ("it plans and checks each piece of work; it comes with the Workflow Coach plugin, from whoever
shared it with you") and suggest asking Claude for the first piece of work directly.

Light mode ends by handing to the guide skill: back where it left off, or straight into
`/workflow-coach:guide` for the one-off, named in the user's words ([references/modes.md](references/modes.md),
Light).

## Every mode ends with the marker

`<!-- workflow-coach-setup: v1 -->` is the last line of `CLAUDE.md` at the end of every mode, once the user has
approved the work. The guide skill checks for it. If it is already there, leave it.

- In a new setup or Light mode, the approved setup includes it.
- In an audit of a `CLAUDE.md` without it, it is its own question, outside the five proposals, asked once
  something is picked, with "Yes (Recommended)" first ([references/audit.md](references/audit.md),
  section 5).
- **If the user declines** (the marker, or "Not now" on the card that approves the setup, or by saying
  at any point that they don't want one): don't write it, and say in one line that setup will be
  offered again in a later session. When the guide skill handed off, hand back to it at once: it
  carries on with the work without setup for this session.
- **Proposals only, or every proposal declined:** write nothing, the marker included, and don't ask.
  When the guide skill handed off, hand back to it: it carries on without the marker for this session.

## Rules that hold throughout

- **Verify before telling the user.** Every count is your own, from a command; a helper's claim you
  couldn't re-check is reported as the helper's.
- **No hand-typed counts** in anything setup writes. Point to where a number lives (the file and
  column, or the command that prints it). A small count describing a problem ("two rows for the same
  customer") is fine in plain words.
- **Build only what was approved.** No extra rule, file or line, however useful it looks. Something
  worth adding is offered as a one-line question at the end and added only on a yes.
- **Explain as you go** for someone new: one plain sentence per new kind of thing, the first time
  ([references/modes.md](references/modes.md), the glossary).

## What setup never does

- Move, rename or reorganize the user's files unless they asked; restructure folders, scripts or
  routines that already work. Additions only, each approved.
- Build checks, hooks, helper agents or loaders in a new setup: the watch-out list carries what the read
  found, and the guide skill builds a check at Build for each figure a piece uses. (An audit's approved
  proposals and a picked database are the exceptions.)
- Edit a file in `raw/` (the inbox) or any raw data file.
- Change an app repository's build, test, branch or CI workflow.
- Write anything before the yes on the card that shows it, or put setup's proposal in a Doc.
- Build a database because data files are present, or recommend one for a single export (an annual
  survey) or to compare with data that isn't in the folder.
- Change the permission mode or the user's own settings file. Only if the user keeps hitting
  permission prompts, say one line: "Switch the mode selector under the message box to Auto."
- Act as a code review (a bug noticed in passing gets one line pointing to `/code-review`), or create
  `TASKS.md` or a second memory folder. If Anthropic's optional productivity plugin is installed (it
  comes from the `anthropics/knowledge-work-plugins` marketplace), never call its `start` or
  `memory-management` skills: they write their own memory files.
- Handle the account, plugins, connectors or writing voice. When asked, say in one line that setup
  doesn't cover them, and name a skill that does only if it is in this session's list of available
  skills (`setup-claude`, say); never name one that isn't.

## Reference files

| File | Read when |
|---|---|
| [references/interview.md](references/interview.md) | Steps 2 to 4: the first card, the questions that change the setup, the digest brief, where answers go |
| [references/modes.md](references/modes.md) | How each kind of user is spoken to; Light; proposals only; app repositories; the glossary |
| [references/audit.md](references/audit.md) | An existing `CLAUDE.md`: how to audit, rank and propose |
| [references/work-types.md](references/work-types.md) | A database, a sources list or a check the user picked |
| [shared/feedback.md](../../shared/feedback.md) | `/setup feedback` |

## Templates

| Template | Used when |
|---|---|
| [templates/CLAUDE.md.tmpl](templates/CLAUDE.md.tmpl) | Every mode that writes a `CLAUDE.md`; Light mode and a one-off use its short form |
| [templates/README.md.tmpl](templates/README.md.tmpl) | Each working folder of a home, and its root; not `research/`, which gets the research-db README |
| [templates/research-db/](templates/research-db/README.md) | A database the user picked (`work-types.md`) |
| [templates/sources/sources.md](templates/sources/sources.md), [templates/checks/check_citations.py](templates/checks/check_citations.py) | A sources list the user picked, with its citation check |
| [templates/dashboard/data-health.md](templates/dashboard/data-health.md), [templates/dashboard/build_dashboard.py](templates/dashboard/build_dashboard.py) | A data-health dashboard picked with a database |
| [templates/checks/check.sh](templates/checks/check.sh), [templates/hooks/quiet-check.sh](templates/hooks/quiet-check.sh) | A check or quiet hook an audit's approved proposal names |
| [templates/agents/](templates/agents/reviewer.md) | An audit's approved proposal for helper agents |

## Names for feedback mode

Stages: Check, Read, About you, Setup, Write, Hand over. Light mode: Check, About you, Write, Handoff.
Audit: Check, First call, Audit, Proposal, Apply, Walkthrough. Gates: the setup approved on its card
(the proposal approved, in an audit), the marker approved.
