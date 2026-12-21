# The plan board: shaping a plan on a canvas

Some people would rather see a plan and move it around than talk it through. For them, the sketch
(planning-funnel.md, stage 2) runs on a board: a mind map of sticky notes on a whiteboard that the
user rearranges, adds to and comments on. Everything else in the funnel holds: the goal comes first, the
plan is written once the shape is settled (stage 3), the written plan is short (stage 4), and the
what-happens-next message follows it (stage 5). The board is a way into the written plan, never a
replacement for it.

The skill decides when the board is offered, which canvas and page it goes on, and what its branches are.
This file decides how the board is made, read and changed. Where the two differ, the skill's SKILL.md wins.

## Making the board

- **The canvas.** Find the Whiteboard type first: the Artifact tool's `list` with `scope: "types"`; if
  the listing says more types exist than it shows, page on or narrow it (`type_query`) before deciding.
  The skill names the board. The Design canvas holds the directions later, never the plan board when a
  whiteboard is available. Three outcomes, each said in one line before going on:
  - **Listed:** the board is a Whiteboard artifact, following its instructions for stickies and layout.
  - **Not listed** (the listing worked and has no Whiteboard type): this account doesn't have it; the
    board goes on a Design artifact (Artifact `quickstart` with intent `design`, passing
    `design_systems: false`).
  - **The listing failed,** or there is no Artifact tool in this session: say Claude couldn't check for
    the Whiteboard type here, which is not the same as the account lacking it, and use the Design
    artifact too.

  Whichever it is, follow the type's instructions for every file you write; the notes format below is the
  Design canvas's.
- **The "Your turn" panel.** One small artboard at the top left of the board's page, the only artboard
  there. It says, in two or three plain lines, what to do this round ("Move what's in the wrong order,
  cross out what doesn't belong, answer the orange questions"), then the canvas comment line (below),
  then "When you're done, come back to the chat and pick 'I'm done with this round'." Rewrite it every
  round, so it always describes the round in hand.
- **The stickies** are the canvas's own notes (`notes` in `project/canvas.json`: no `kind`, a `w` of
  about 200, the board's `page`). Give every note you write an id starting `claude-`, so yours can be
  told apart from the user's.
- **The shape is a mind map.** The goal sits in the middle, on a bold sticky. Each branch is a cluster
  around it: a bold gray sticky naming the branch, then one sticky per item, in order, top to bottom.
  You draw no lines or arrows: those are the user's on a canvas. The clusters' places carry the map.
- **Question stickies** carry your least-sure calls, each a short question, orange. A choice the skill
  would otherwise raise on a card while shaping the plan (two sources that disagree, a count to settle)
  is a question sticky here instead. Other stickies keep
  one color per kind, the same every round.
- **Small.** About 20 stickies at most, a few words each, never a sentence that runs to a paragraph.
  Everything comes from the material and the answers so far, the way the talk-through's options do. A
  hint in the files is a question sticky, never an item stated as fact.
- **Shape, not looks.** No layouts, wireframes or styled boxes on the board unless the user asks for
  them (the skill says where they go).

## Sending it

Open the canvas beside the chat (the Artifact tool's `open`) in the same message. Then:

> **Here's the board,** open beside this chat (or [here](link) if it isn't):
> - What's on it, in a line: "Your goal in the middle, what's in it, what it draws on, and three
>   questions in orange."
> - What to do this round, the same words as the "Your turn" panel.
> - You can ask me anything or change direction at any point; nothing gets written until you say so.
>
> **TO COMMENT: CLICK A STICKY OR BOARD, CLICK THE COMMENT BUBBLE, UNTICK "@CLAUDE", THEN POST.**

That message is a recap (voice.md, Recap, then the card). Its last line, on its own and with no quote
marker, is `**Next card:** where you are with the board`, which ends the turn; the card follows by itself, one `AskUserQuestion` question, "Where are you with the board?" (header
"Board"), with "I'm done with this round" ("Claude reads the board now") · "I have a question".

## Reading a round

- Read `project/canvas.json` (the notes and the user's own shapes on the board's page) and every comment
  on the canvas (the ArtifactComments tool).
- How to read it: stickies close together are a group; within a group, top to bottom is the order; a
  sticky moved into another cluster has moved branch; a sticky the user wrote is a new item; a sticky
  crossed out, struck through or deleted is out; an arrow links what it starts and ends beside; words
  written on a question sticky, or a comment on it, are the answer.
- **Ask, never guess.** An arrow between two groups, a sticky left halfway between branches, a crossing
  out that could mean "not now" or "never": ask in one card, naming the sticky's words.
- **Reply in chat** under "**So far:**", two or three short bullets on how the shape changed this round,
  in the user's words where they wrote any. The bullets and the board must agree. Then, in the same
  message, the rest of Sending it for the new round: what to do this round (matching the panel), the
  canvas comment line and the `**Next card:**` line, with the card after it as Sending it says. Every
  round says what's expected; never only the "So far:".
- **Change only your own notes.** Add new stickies (a new question, an item an answer implies) and
  rewrite the "Your turn" panel. Never move, recolor, rewrite or delete a note that isn't exactly as
  you last wrote it: once the user has moved or written on one of yours, it is theirs. In a later session,
  treat every note on the board as the user's. An answered question sticky stays where the user left it;
  the answer goes in the next "So far:".
- **Before every write,** read `project/canvas.json` again and change only your own keys (the type's
  Revising steps). A refused publish means the user saved in the meantime: read again and redo the edit.
- **Stop when a round would no longer change the plan,** usually after two to four rounds. Then write
  the plan, as stage 3 says. A question sticky still unanswered becomes your call, written in the plan as
  "my proposal" ("My proposal: the meals figure stays off the page until it has a source") and logged in
  the Decision log as yours, for the user to change in the Doc.

## Writing it up

The written plan follows the board: the same groups in the same order, in the user's words where they
wrote any, so it reads as their board written down. It links to the board. The calls settled on the
board, the answered question stickies included, are the Decision log's first entries.
