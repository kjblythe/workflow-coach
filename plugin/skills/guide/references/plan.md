# Plan (step 4)

Explain the stage in one sentence when it starts: "First we agree a plan: what this is, what's in it and
what done looks like, so nothing gets built on a guess."

## 1. Talk the shape through, or shape it on a canvas

**First, how the user likes to shape a plan.** It is how the person works, not something
about the deliverable, so it's asked once, at the first plan, and recorded in `CLAUDE.md` under Me ("How I
like to plan"). When it is recorded, take it and say so in the recap; the user can switch ("let's map it
out"). Only when nothing records it, open the stage with one card, "How would you like to shape the plan?"
(header "Plan"):
- "Talk it through" ("A few quick questions here; Claude sketches the plan as you go")
- "Shape it on a canvas" ("Claude lays out a mind map of sticky notes; you move, add and cross things out")

Mark neither, and on the answer add the line to `CLAUDE.md` under Me, saying so in one line (after a declined setup, nothing goes in `CLAUDE.md`: SKILL.md, step 1). Handed back with nothing
recorded ("your call"), take "Talk it through", the shorter way, and say so in one line. Skip the card
when the opening already says which ("let's map it out", "just ask me"), and say what you took.

"Talk it through" runs the rest of this section. "Shape it on a canvas" runs On a canvas, below.

Run planning-funnel.md stages 2 and 3 for the output. The goal question is already answered (steps 2 and
3), so start sketching.

- What shapes a deliverable's plan, in rough order: the one thing it must do for its audience; what's in
  it (sections, slides, questions, pages, scenes) and in what order; what it draws on (which sources,
  which data); what done looks like (the quality bar); anything already fixed (a date, a template, a
  length, a place it must run).
- **An AI feature** (a chat, a summary, answers drawn from the work's data) isn't built here. Say so in
  a line when it comes up; list it in "What's in it" as "not built here: named at hand-over as work still
  to do", and log it in the Decision log, so no gate review counts it as dropped (build.md).
- Read the material that bears on each question before asking it, and offer what you found as options
  ("Open with the three findings your notes star (Recommended)"). A hint in the files is an option to
  confirm, never a fact to plan on.
- Your own calls (an order, a length, which data to leave out) are made here, as recommended options the
  user can take or change, never written into the plan unannounced.
- **The quality bar** is asked for, not assumed: what would make this good enough to be proud of, and
  which Finish checks in ethos.md apply. Ask what would make it good enough in the user's own words; the
  Finish checks that fit go in the plan's quality bar lines without a card of their own (the user can
  change them in the Doc).
- Three to five short exchanges, then the plan is written, with no separate yes to write it
  (planning-funnel.md, stage 3).

### On a canvas

Follow [shared/plan-board.md](../../../shared/plan-board.md). What guide adds:

- **The board.** On a whiteboard (plan-board.md, The canvas), create "<Deliverable> · Plan map"; the
  Design canvas comes at Design. When the Whiteboard type is not listed or the listing failed (say which
  in one line, as plan-board.md, The canvas, says), create "<Deliverable> · Design" now and put
  the board on a page named "Plan map"; Design adds its pages to that canvas later (design.md, section
  3). Create the deliverable's folder and README at the same time, with the `Canvas:` line and
  `Stage: Plan` (start.md), so a later session can pick the board up; a one-off puts the `Canvas:` line in
  `CLAUDE.md`. Record the answers from steps 2 and 3 (what it is, who it's for, when, the format's
  answers, the depth) in the README's For Claude part (a one-off's in `CLAUDE.md`, or in the chat after a
  declined setup), since there is no plan Doc to hold them yet.
- **The branches,** around the goal from steps 2 and 3: who it's for; what's in it (one sticky per
  section, slide, question group, page or scene, in order); what it draws on (sources by name); anything
  already fixed (a date, a length, a template, a place it must run). "Done means" starts as a question
  sticky asking the user's own bar.
- **Your least-sure calls are question stickies:** the same calls section 3 names on the talk path (where
  you chose between real alternatives, assumed something about the audience, or the material was thin).
  They are settled on the board, before the write-up.
- **A user who wants to design now.** The board holds shape only, but never stop them. Say once,
  in one line: "A look settled now can lock in before the plan does. I'll keep these as your starting
  reference for Design." Never argue it again. Their sketches, and any you flesh out at their request,
  go on a page named "Early sketches", drawn rough, never as finished directions. Design starts from them
  as the user's first reference (design.md, section 1). The plan is still written and approved at Gate 1
  before Design's directions. A user who wants to get straight to the visuals takes the "just write it
  up" route (planning-funnel.md, stage 3): write a short plan from the board as it stands and go to the
  gate.
- Rounds as plan-board.md says, then the plan is written once a round would no longer change it.

## 2. Write the short plan

Once the shape is settled:
1. Create the deliverable's folder and README (start.md), unless it is a one-off or the board already
   made them.
2. Create the plan Doc from the Docs type (Artifact `quickstart` with intent `document`, then the type's
   instructions; of the Docs guide, read only `topic.index` now and `topic.comments` for section 3, once
   each), titled "<Deliverable> · Plan"; read the name back and set it if it didn't take. Write
   the Plan tab from
   [../templates/plan-doc.md](../templates/plan-doc.md): only what was agreed, in the user's words where
   they gave any, about one screen, with the quality bar as a few lines in it. Add the Decision log tab
   with it, seeded with the calls agreed in the talk-through. That's the whole Doc. On the canvas path,
   the Plan tab follows the board's groups and order, its "Your choices" links the board, and the
   Decision log starts with the calls settled on it (plan-board.md, Writing it up).
3. Put the Doc's link on the README's `Plan:` line (or `CLAUDE.md`'s for a one-off; in the chat after a
   declined setup, SKILL.md, step 1), set `Stage: Plan`.
4. No snapshot yet: the plan lives in the Doc. The first snapshot comes with the first file of the work.
5. Open the Doc beside the chat, post the least-sure calls as comments (section 3), then send the
   what-happens-next message (planning-funnel.md, stage 5), ending on the app's next-step box.

When the Docs type is not listed or the listing failed (say which in one line, as
[shared/voice.md](../../../shared/voice.md), Long content goes in a Doc, says), write `plan.md` in the
deliverable's folder with the same sections and use the `>> note` fallback.

## 3. The least-sure calls, as comments in the Doc

The plan is discussed in one place, the Doc. Before the what-happens-next message, post two or three
comments of your own, each anchored on the line it's about: the call in a few words, one line on why
it's uncertain, and an open question ("Would the room rather see the cost first or the timeline
first?"). The message adds one bullet saying how many questions are waiting, on the lines they're about.

Rules for this turn and the ones after it:
- **Pick the calls honestly:** the ones where you chose between real alternatives, assumed something
  about the audience, or the material was thin. Never a call the user made firmly in the talk-through.
- **Open questions.** Here the user's own words are what's wanted: they answer in the thread, or edit the
  line.
- **Each round** reads those threads with the rest of the comments (voice.md, Working in a Doc): decide
  related ones together, rewrite whole blocks, reply in each thread and leave it open, log every call an
  answer settles. The round ends on the same next-step box.
- **Approval only after the least-sure calls are settled.** "Looks good" before any of them is answered
  gets one sentence: a plan approved on first read usually hides a call nobody looked at, and the
  least-sure call, asked again. If the user still approves, take it and go to the gate.

**On the canvas path,** the least-sure calls were settled on the board, so no comments are posted.
The box asks "Does the plan match your board?" with "Looks good" · "Read my comments". On "Looks good"
straight away, name the one or two lines the write-up added that weren't on the board (usually the
quality bar and What Claude does behind the scenes), ask the user to read just those, and ask again;
then go to the gate.

## 4. The Doc stays small

Two tabs: Plan and Decision log (numbered and dated, who decided and why; a later entry supersedes an
earlier one, never an edit). Add a Build tracker tab only for big work with many pieces (a deck's slides,
a site's sections), and a Research tab only when sources were gathered. When a decision lands, log it and
correct every plan passage it changes in the same pass. No reviews between rounds.

## 5. Gate 1

1. The quick gate review on the Plan tab (SKILL.md, Gates and reviews), the fixes, then the approval card.
2. On the yes: `Stage: Design`, mark the task done. Move on with
   the stage's one-sentence explanation.
