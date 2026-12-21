# Start: shape the work (steps 1 to 3)

## Picking up where it left off

A deliverable under way is recorded where guide writes it: its README (for a one-off, `CLAUDE.md`), with a
`Plan:` line linking the plan Doc and a `Stage:` line ("Stage: Design, as of October 14, 2026"), updated
at each gate. Big work with a Build tracker tab also has its steps there. A plan still being shaped on a
board has a `Canvas:` line, `Stage: Plan` and `Plan: not written yet` instead.

To find them, read `CLAUDE.md`, then the README of each folder the project README lists as a deliverable
(or every README one level under the area folders when the list is missing).

**Resuming:** read the plan Doc (and its Build tracker, if it has one), then say in one line where things
stand and what comes next ("The board deck is in Build: four of seven slides are done; next is the
timeline slide."). Put the stages in the task list again with the done ones marked. Re-read the look and
the notes on any piece before touching it. Then carry on; don't re-ask what the plan records.

**A board in progress:** a README (or `CLAUDE.md`) with a `Canvas:` line, `Stage: Plan` and no plan Doc
yet means the plan was being shaped on a canvas (plan.md, On a canvas). Read the answers from steps 2
and 3 from the README's For Claude part (or `CLAUDE.md`'s one-off section), so nothing is asked again.
Read the board, treating every note on it as the user's (plan-board.md), say in one line where the shape
stands, and carry on with the next round.

**Several under way:** one card, "Which piece of work should we pick up?", an option per deliverable with
its stage in the description ("Board deck: in Build, timeline slide next"), the most recently changed
first and marked "(Recommended)", plus "Something new" when there is room.

**A deliverable at "Done":** never reopen it on its own. If the user wants changes, it is a new round:
log the reason, set the tracker's step back to In progress, and work through the same gates at the level
the change calls for.

## Read first

Before the first decision card (when the opening doesn't say what is being made, after that one card),
read everything that bears on the work yourself, in one message of parallel Read calls, with
`CLAUDE.md`'s Watch out for list in hand. A folder of about 50 files or more may have one helper index
it; the files the decisions rest on you still read yourself. Numbers the cards rest on come from a
script, never by eye: no theme is ranked or compared until a script has counted it by person.

## What you're making

One card, one question, nothing else in the call. The options name things a person makes, in plain words,
never engines or artifact types. When the opening or the material points at something, offer it first in
its own words ("The member survey your notes mention (Recommended)"), then the nearest other families.
With nothing to point at, offer the four families in this order: "A presentation" (a deck to present,
live or recorded) · "A report, survey or analysis" (written findings, a questionnaire or interview guide,
numbers from data) · "A website or one-pager" (a page or site people open and read) · "A video or a
dashboard" (a short animated film, or a page of live numbers).
"Other" (added by the tool) takes anything else; when the answer doesn't fit a family, pick the closest
playbook and say which in one line. A page people scroll through on screen (a landing page, a
site, anything with several sections) is a website; a single page meant to be printed or handed out is
a one-pager.

**One-off or project.** Setup records it. When `CLAUDE.md` doesn't say, read it from the setup: a
deliverable-folder rule or a project README listing areas means a project; a short `CLAUDE.md` with only
its `## Checks` heading and no folders means a one-off. Say which you took in one line.

## Purpose questions, worded for the thing being made

One call, up to three questions: what it's for, who will see it, when it's due. Each worded for the
format and with options drawn from the material. Skip any the opening or the files already answer and say
in one line what you took; when all three are answered, skip the call. Examples to adapt, never to copy:

| Making | What it's for | Who sees it | When |
|---|---|---|---|
| A deck | What should the room decide or feel when you finish? | Who's in the room? | When do you present? |
| A report | What decision does it inform? | Who reads it? | When is it due? |
| A survey | What do you need to learn from it? | Who reads the results? | When are the results needed? |
| An analysis | What question should the numbers answer? | Who uses the answer? | When is it needed? |
| A website | What should someone do or know after opening it? | Who opens it, and on what (phone, laptop, a big screen)? | When does it go live? |
| A one-pager | What should the reader take away? | Who reads it, and where (printed, on screen)? | When is it needed? |
| A video | Where will it play, and what should it leave people with? | Who watches it? | When is it needed? |
| A dashboard | What questions should it answer at a glance? | Who opens it, and how often? | When is the first version needed? |

"No date" is always an option for when. A due date that leaves less time than the depth needs is said in
one plain line once the format questions are answered, with the trade-off as the user's choice on a card
("A full site in four days is tight: keep three directions, or go with one to save a day?"). Nothing is
cut unless they pick it, and the plan records the pick.

## The format's own questions

From the family's playbook. Ask only the ones whose answers change the build; take the default for the
rest and list it under the plan's "What Claude does behind the scenes". Two or three per card, one
decision per question, the recommended option first. Each question asks one thing: "who answers it" and
"who reads the results" are two questions. An answer the files state outright ("it runs in our usual
survey tool") is taken and said in one line; a hint (a tool mentioned once) is offered as the
recommended option to confirm, never acted on. When the playbook offers a showcase option (the
interactive HTML deck), say in its description what it gives that the simpler one doesn't, in the user's
terms.

## The deliverable's folder

Created when the shape is settled and the plan is written, never before; on the canvas path, when the board is
made (plan.md, On a canvas), with `Plan: not written yet`:
- **Where:** by the rule in `CLAUDE.md` ("Deliverable folders: one folder per report under reports/").
  With no rule, beside the area of work it belongs to, named in the user's words, lowercase with hyphens;
  say where in one line.
- **Listed:** add a row for it to the project README's What's here table (the folder, what it is, and
  its plan's link, or the canvas's while the plan is still on a board), so the next session finds it.
- **What goes in:** `README.md` from [../templates/README.md.tmpl](../templates/README.md.tmpl), with the
  `Plan:` and `Stage:` lines (and `Canvas:`, once there is a canvas); the rest by the playbook
  (`design/`, `checks/`, the build itself). A `reviews/` folder is made, and listed in the README, only
  when the check skill saves a report there. A folder that will be published or shipped as is (`site/`,
  `dist/`) never holds the README's working notes, reviews or briefs.
- **A one-off in a single folder** gets no new folder and no README: `CLAUDE.md` gets the `Plan:` and
  `Stage:` lines under its one-off section, and its `## Checks` heading lists the gates. After a
  declined setup, those lines go in the chat instead (SKILL.md, step 1).

## Git, asked once

Only when the folder is already a git repository and this session isn't in an app-made worktree (that is
already a separate branch). Asked after the purpose and format questions and before the first snapshot:
"How should I keep this work's history?" (header "History") with
"On a separate branch, merged after review (Recommended)" ("Your main work stays untouched until the
finished piece passes its review") · "The way I already work" ("Claude makes no commits of its own; your
own history is the record"). Record the answer in the deliverable's README (For Claude). What follows each:
[build.md](build.md), Snapshots. Never explain git to a user who isn't a developer beyond the
option descriptions; the question exists because their history is theirs.
