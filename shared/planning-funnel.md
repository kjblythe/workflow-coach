# The planning funnel: talk, agree, then write

A plan is reached together, not handed over. Work out the shape of the work with the user in short
turns, agree it, and only then write the plan; then refine the written plan together until they approve
it. Each stage narrows the plan a little. A plan that arrives suddenly, long and self-authored, means
corrective work and frustration the moment it has gone down a path the user didn't intend.

The skill decides what is being planned (a project setup, a deliverable, an audit) and which questions
shape it. This file decides how the conversation runs. Where the two differ, the skill's SKILL.md wins.

## 1. Goal first

- Your first substantive question is the goal. Ask it before you propose anything. What "the goal" is
  depends on what is being planned:
  - **For setup,** it is the folder's purpose: the area of work, in the user's own terms, and whether
    the folder is for a one-off or a home for ongoing work. Setup never asks an output's audience or
    date; those belong to each piece of work.
  - **For guide,** it is the output's goal: what the piece of work is for, who will see it, and by when.
- Ask in one `AskUserQuestion` call, up to three questions, multiple choice wherever an answer can be
  picked. The tool adds "Other" for the user's own words; don't add one. Never ask for paragraphs.
- Draw the options from what you found. A hint in the files is an option to confirm, never a fact to act
  on; what the opening settles is skipped and said in the recap (`voice.md`, Questions).

## 2. Sketch the shape together

- **Short turns.** After each answer, reflect the emerging shape back in a recap led by "**So far:**",
  two or three short bullets (`voice.md`, Recap, then the card). Then ask the next one or two questions
  that most change the shape.
- **Context before a choice.** When a question offers something the user didn't ask for (a check, a
  safeguard, a new folder), say first, in one plain line, what you found and why it matters, then what
  you could add. Each option names the problem it prevents in plain words, never the mechanism behind
  it.
- **Ask what changes the plan.** If every answer to a question leads to the same plan, don't ask it:
  take the default and list it under the plan's "What Claude does behind the scenes" (stage 4), or in
  For Claude when it is an internal mechanic.
- **Concrete options.** Draw them from the user's files and their earlier answers ("Load the weekly
  sign-up sheets into one place, so each new week is checked the same way"), never a generic menu.
  Recommend one, first, when you have grounds.
- **A delegated answer** ("your call") takes the recommendation, at any stage (`voice.md`, Questions).
- **Say it once, early.** In the first sketching turn, tell the user plainly that they can ask questions
  or change direction at any point; the plan is written once the shape is settled, for them to change
  in the Doc.
- **Findings stay short:** a few recap bullets tied to the user's goal; detail waits for For Claude.
- **Until the shape is clear.** Most users need three to five short exchanges. It is never a fixed
  questionnaire: stop asking once the next answer would not change the plan.
- A question or a change of direction from the user is part of the funnel, not a detour. Answer it,
  update the "So far:" bullets, and carry on.
- **On a board.** When the skill offers it and the user picks it, this stage runs on a canvas instead of
  in chat turns: a mind map of sticky notes the user rearranges (`plan-board.md`). Each round still ends
  with the "So far:" bullets in chat, and stage 3 follows once the board settles the shape.

## 3. Write it once the shape is settled

- When the next answer would no longer change the plan, write it. No separate yes: the Doc is where the
  user sees the proposal and changes it, so asking first would have them approve the same thing twice.
- The turn's text says so in a line ("The shape is settled; I'm writing the plan now."), then the plan
  is written (stage 4) and sent (stage 5).
- Until the user approves the plan, everything in it is planned, not done: "I'd put…", "the plan
  would…", never "everything's organized now" when nothing has moved (`voice.md`, Say what was and
  wasn't done).
- A user who says "just write it up" earlier gets it written then, from the shape as it stands.

## 4. Write a short plan

- Record only what was agreed, in the user's words where they gave any. About one screen.
- The user's part keeps two things clearly apart, each under its own heading: **"Your choices"** (what
  the user decided or can change) and **"What Claude does behind the scenes (nothing for you to do)"**,
  a short plain list of the practices Claude follows that the user didn't discuss. Anything else you
  didn't discuss is left out.
- No sections the user never talked about, no big tables of internals, no commands. Internal mechanics
  (markers, hooks that only prompt Claude, which helper runs on which model) never appear in the user's
  part. They, and the evidence the build needs (commands and their output, file paths), go in a short
  closing part headed "For Claude", or are left out.
- Where the plan goes: a commentable Claude Doc, or the Markdown fallback (`voice.md`, "Long content goes
  in a Doc").

## 5. Say what happens next

First open the Doc beside the chat (the Artifact tool's `open`), even if it was opened when it was
created: the user may not have been looking then. Then send this message, adapted to the plan's name:

> **Here's the plan,** open beside this chat (or [here](link) if it isn't):
> - Read it through. It should match what we agreed; if anything doesn't, that's for me to fix.
> - Leave as many comments as you like (or edit the text directly), then tell me here.
> - Questions are welcome, and the shape can still change. Nothing is built until you approve it.
>
> **TO COMMENT: HIGHLIGHT THE TEXT, CLICK THE COMMENT BUBBLE, UNTICK "@CLAUDE", THEN POST.**

**The comment line stands alone, in every mode.** Users miss the comment steps when they sit inside a
list, so every message that sends something to comment on (a Doc, a canvas, a Motion study, a prototype)
carries them as a line of their own, in bold capitals, with nothing else on that line and never inside a
bullet list. For a canvas it reads **TO COMMENT: CLICK A STICKY OR BOARD, CLICK THE COMMENT BUBBLE,
UNTICK "@CLAUDE", THEN POST.** Anything else sent for comments (a Motion study, a prototype) gets the
same line, with that page's own steps in place of the first two. Unticking "@Claude" matters: otherwise
each comment is sent to Claude on its own. This is the one place the skills use capitals for emphasis
(`voice.md`).

**Then end the turn on the app's next-step box,** not a card: the box's two-button question at the
turn's end (`wrap_up`), "Where are you with the plan?" with "Looks good" · "Read my comments". (The
guide skill first posts its least-sure calls as comments in the Doc; its plan.md.) Where the app has no
such box, ask the same question as a card, after a recap ending in the `**Next card:**` line. Never offer
"one more round of comments" before the user has left any. "Read my comments" runs one round of the
comment loop (`voice.md`, "Working in a Doc the user comments on"); the round ends on the same box,
"Where are you with the plan?" with "Looks good" · "Read my comments".

With the Markdown fallback, the comment line becomes **TO COMMENT: ADD A LINE STARTING `>> note`
WHEREVER YOU WANT A CHANGE.**

Approval is the user's explicit yes, never silence or praise for one part. The skill may adapt the
options' wording to its work (an audit decides on proposals rather than building).

## Example (invented: a piece of work with the guide skill, so the goal is the output's)

> **User:** Can you help me with my volunteer sign-up sheets? Notes are in the folder too.
>
> **Claude:** What's this work for? (What it's for: The grant application your notes mention · The
> yearly report to members · Just for me, to understand the numbers) (Who sees it: The grant panel ·
> Members · Only me) (When: Within two weeks · This season · No date)
>
> **User:** The grant application, for the city's grant panel, end of next month.
>
> **Claude:** **So far:**
> - A grant application for the city's panel, due end of next month, built from your sign-up sheets.
> - Your notes give a volunteer count the sheets don't match once repeat names are removed.
> - You can ask me anything or change direction at any point.
>
> **Next card:** which volunteer count to use
>
> *(the card follows by itself)* Should the application use the count from the sheets? (Yes, from the
> sheets (Recommended) · Check with me first)
>
> **User:** From the sheets.
>
> **Claude:** The shape is settled; I'm writing the plan now. [The short plan in a Doc, then the
> what-happens-next message above, ending on the box: "Where are you with the plan?" (Looks good · Read
> my comments)]
