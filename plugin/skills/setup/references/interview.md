# Interview and digest

The first card finds out who the user is and what the folder is for. Your own reading finds out what the
material is. Together they shape the proposed setup (SKILL.md, step 4), which shows how the folder will be
set up, not the work itself. An output's goal, who will see it and by when are never asked here: the
guide skill asks them when each piece of work starts. Every question is answerable with a pick.

## Before asking anything

- **Skip what is already answered.** The opening message, `~/.claude/CLAUDE.md`, an existing `CLAUDE.md`,
  a README, a writing-style profile and the folder itself often answer a question. Apply the answer and
  say so in the recap's bullets: "You said you're new to Claude Code, so I'll explain terms as we go." Common cases:
  Scope when a README says what the work is and how long it runs; Hands off in an app repository, where
  the app-repository rule (`modes.md`) already settles it, or in a proposals-only run, which touches
  nothing.
- **In an audit, experience and role are asked in the first call** (`audit.md`, The first call) unless something
  already says them; tone only if it will be written down, as part of a `CLAUDE.md` proposal the user
  approves (`audit.md`, section 4).
- **Scope is asked once,** on the first card. Never ask it again.
- **An unclear open answer gets options.** Never ask the same open question twice; ask again with options.
- **Options name kinds of work, not job titles.** Ask what the user does, not which title they hold.
- `AskUserQuestion` adds an "Other" choice on its own; don't add one. Put your recommended option first
  and say "(Recommended)" only when you have grounds from the folder, `~/.claude/` or the opening
  message. Never on the experience question, the role, tone or how they like to plan: those are the
  user's facts to state, and never on a card that approves (`shared/voice.md`, Questions).
- Without `AskUserQuestion`, number the questions and letter the options in one chat message, and ask
  for a one-line reply such as `1a 2c`.

## The first card (step 3)

One call, up to four questions, only those the opening, `~/.claude/CLAUDE.md` and the folder leave open.
Draw the options from the folder; an area the files only hint at is an option to confirm.

**E. How much have you used Claude Code?** (header: "Experience") No "(Recommended)": it is the user's
fact, and a newcomer's machine may carry settings IT put there.
- New to it: "Claude explains each technical term the first time"
- I know it: "Claude keeps it brief and skips the basics"

The answer also settles how to speak to them (Q2 below is asked only when it doesn't).

**P1. What is this folder for?** (header: "For") The area of work, in the user's own terms. Two or three
options drawn from the files, named the way the files name things ("Volunteer sign-ups and the reports
from them", "The member survey"); the tool adds Other for their own words.

**P2. Is this a one-off task, or a home for ongoing work in this area?** (header: "Scope")
- A home for work in this area: several outputs or projects over time
- A one-off: one piece of work, then done
- Not sure yet

A one-off runs Light mode (`modes.md`, Light): a short `CLAUDE.md`, then straight into `/workflow-coach:guide` for
the task. A home gets folders with a README each; each output gets its own folder later, made by the guide
skill when that work starts. "Not sure yet" builds a home, but small: the inbox (`raw/`) and one working
folder. It is easy to grow and hard to untangle.

**R. What's your role in this work?** (header: "Role") Two or three options drawn from the folder,
naming who runs, presents or reviews the work ("I run the survey and present the results"), no
"(Recommended)": it is the user's fact. Record the answer in their words.

How the user likes to shape a plan isn't asked here: the guide skill asks it at the first plan and
records it in `CLAUDE.md`.

## Only when it changes the setup (step 4)

A pool, not a list. Ask one of these only when its answer changes what setup writes; everything else is
stated in the proposal, where "Change something first" can change it. One extra card at most in a new
setup, two questions on it at most. Light mode asks none of them.

**Q1. Your role** is asked on the first card (R above); an audit asks it in its first call when nothing
says it (`audit.md`).

**Q2. How should I talk to you?** (header: "Tone") Only when neither the experience answer nor anything
else settles it, and in an audit only as part of a `CLAUDE.md` proposal:
- Plain words, and explain any technical term the first time
- Some technical terms are fine; explain the unusual ones
- Technical and brief; I'm a developer

**Q4. Will new data keep arriving, and should it go into one database?** (header: "New data") One
question, asked only when the folder has data files and the area of work points to more coming, and
never on a Mac without developer tools (SKILL.md, step 1):
- Yes, weekly or monthly: load each into one database, so every number is worked out the same way
- Yes, but no database for now: it can be added when a piece of work needs it
- Once a year or now and then (an annual survey, say)
- No, this is all of it

Recommend the first only when the files show recurring pulls (dated or numbered files, more than one pull
expected before the first output); otherwise recommend nothing. The last two never get a database: an
annual survey with one export doesn't qualify. Never justify one by a comparison with data that isn't in
the folder (last year's figure that only a note mentions). On "no database for now", say in the proposal
where it will come from (the user can ask for one when a piece of work needs it), and the watch-out list
gets the line "Check each new file against this list before any figure from it is used." Never build one by
default, and never because data files are present. A data-health dashboard is offered only alongside a
database the user picked (`work-types.md`, Research data: the data layer).

**A file that mixes the user's own notes with notes from others,** only when the user asked for folders:
which way it goes. Notes collected from others (interview notes, transcripts) are source material for the
inbox; the user's own working notes (`my notes.txt`) stay with them. The test: if a line of it would be
quoted or counted as what someone else said or did, it is collected material.

**Checks** are not offered in a new setup: the read's findings go on the watch-out list, and the guide
skill builds a check at Build for each figure a piece uses. A user who asks for checks now, and an audit's
proposals, follow `work-types.md` (Checks and hooks for any work): each named by the problem it prevents,
never the mechanism.

**Who's involved, and how to work with them?** (header: "People") Never by default. Ask only when the
user has already said something about the people around the work (who they report to, a board, a
client, a difficult reader), or the material shows people whose expectations will shape the outputs
(drafts addressed to someone, a reviewer's comments). One question, worded for what you saw: "You
mentioned the board. Is there anything about how to work with them I should keep in mind, for drafts and
wording?" with "Yes, I'll tell you" · "Not needed". What the user says is written as working guidance
(roles, and how to approach each person: "Karen challenges soft claims; give her the source"), never
as a judgment of their character, and shown before it's written. Anything candid goes in a private notes
file (`notes/people.md`, kept out of git and shared copies, `CLAUDE.md` pointing to it); for colleagues at
work, keep `CLAUDE.md` to roles and working preferences.

**Anything you don't want me to touch?** (header: "Hands off") Only in an existing setup that isn't an
app repository and not proposals only (in an app repository, the app-repository rule in `modes.md`
already settles it; proposals only touches nothing): Nothing in particular · Leave my scripts alone ·
Leave the folder layout alone.

## Where the answers go

The answers become part of `CLAUDE.md` only when the user approves the build, and only in their words
where they gave any.

| Answer | Goes to |
|---|---|
| Role, as the user confirmed it | `CLAUDE.md`, the "about me" lines |
| Experience, or how to talk | `CLAUDE.md`, one line in Me on how to speak to them, in their words. For plain words, also add the explain-before-jargon practice under Practices |
| What the folder is for | `CLAUDE.md`, the project's one line (or The work, in the short form) |
| One-off or a home | Light (a short `CLAUDE.md`, then the guide skill) or a home with folders; `CLAUDE.md` says which in a line |
| What the read found | `CLAUDE.md`, Watch out for: one line each, most harmful first, naming the file |
| New data arriving | With a database, the data folder's README states the schedule and the pull routine; without one, the project README's Adding files section |
| Hands off | `CLAUDE.md` or the README, as a standing rule |
| People (only when asked) | `CLAUDE.md`, a short People section: roles and how to work with each, as working guidance; anything candid in `notes/people.md`, out of git, pointed to from `CLAUDE.md` |

If a writing-style profile exists, `CLAUDE.md` points to it instead of describing a voice.

## The digest brief

Use this brief for each helper in step 2 (SKILL.md), only for a folder of more than about 50 files. Fill the brackets. A helper sees none of the
conversation, so the brief must stand on its own.

```
You are reading files for a project setup. Read only; never edit, move, rename or delete a file.

Folder: [absolute path]
Your files: [list of paths]
What the user said this folder is for: [one line from the opening, in their words, or "not said yet"]

For each file, report:
1. What it is, in one line (a data export, a questionnaire, notes, a draft, code).
2. How it relates to the work and to the other files you can see.
3. For data: row and column counts, the identifier column, the date range, and the columns that matter.
   Compute these with a script, never by eye.
4. Anything that would make a number or a claim wrong if nobody checked it. Look for:
   - duplicate rows or identifiers (including near-duplicates minutes apart);
   - test or dummy rows;
   - a 0 or blank that means "not asked" or "unknown" rather than zero;
   - an identifier typed inconsistently (a letter O for a zero, extra spaces, case);
   - a file that repeats an earlier file, or whose dates don't match its name;
   - a column renamed or a category split between files;
   - a value coded two ways (Y/N in one file, yes/no in another) that would break a filter;
   - a claim in notes or a draft that the data doesn't support, or a number typed by hand that
     differs from the data. For every count a note states, give the count your script gets with
     repeated ids removed and test rows left out, and say which rows you left out and why;
   - a question asked only of some people, so its percentages need a smaller base;
   - a file holding several people (notes with one entry per person): how each entry is marked, and
     how many people your script finds;
   - two documents that state the same thing differently (a date, a total, a name);
   - a rule a document sets that the work must keep (a length, "every figure names its source", a
     house style), which nothing yet checks;
   - an input the notes or drafts rely on that isn't in the folder (a report they cite, a missing week).
   For each, give the evidence: file, row, identifier or passage, and the count where there is one.
5. What you did not open or could not read, and why.

Report in plain sentences, under 300 words per file group. Don't fix anything and don't propose a
structure; the main session decides that.
```

Keep the helpers' conclusions, not their transcripts. Before you tell the user about a data problem,
confirm the evidence yourself with one command (a count, a checksum comparison, a grep), so you never
repeat a helper's mistake as fact.
