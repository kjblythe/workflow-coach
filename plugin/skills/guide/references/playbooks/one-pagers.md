# Playbook: one-pagers and simple pages

For a one-page summary, a handout, a fact sheet, a flyer or a single short page read on screen. Read it
with `ethos.md` and `banned-defaults.md`; this file adds what is particular to a one-pager and never
overrides them.

A one-pager takes the full path, sized to the page: a plan of about half a screen, a Design stage with two
or three layouts on the Design canvas, then the build, each ending at its gate; about ten minutes from the
layout pick to sign-off. When the plan is approved, say plainly that the look comes next: "Next, the
look: what you'd like it to feel like, then two or three layouts to pick from." Short never means looser
numbers: a wrong figure or a clipped table is the whole failure.

## The format questions

Ask these after the goal, one decision per question, multiple choice with your recommendation first.
Skip any the goal or the files already answer, and say in a line what you took as answered.

1. **How will it be read?** Options: "Printed and on screen (Recommended when unsure)" · "Printed only" ·
   "On screen only". Both means it must work on paper and on a phone.
2. **Paper size:** don't ask when the readers' country makes it plain (US Letter in the US, A4 almost
   everywhere else) and the page is one side: say it in one line. Ask only when it isn't plain.
3. **Who reads it, and where?** Worded for this page: "Who reads it, and what do they do with it?" A
   board reading it at a table, a visitor taking a handout, a manager opening a link on a phone. The
   answer sets type size, how much fits, and which size the page is judged at.
4. **A designed page or a Doc?** Recommend a **single HTML page with print styles** when the layout
   carries the point (one large figure, a chart, a set layout on paper). Recommend a **Claude Doc**
   when it is mostly text that readers will comment on or edit; it exports to PDF and Word. Say what
   each choice means in one plain line on the card.

## Plan: short

- **Talk the shape through in two or three exchanges,** not five. Most of the shape is already in the
  sources: the page's one point, three to five blocks, and the figures it must show.
- **Read every source before the talk-through ends.** List each figure you would use with the file it
  comes from. Where two sources disagree, where a count measures something other than what the prose
  around it claims (a count of visits or entries described as a count of people), or where one source
  asks for something another leaves out, raise it in chat as a choice card before the plan is written:
  the two versions, where each comes from, and your recommendation. Never pick one silently, and never
  add or drop a request on your own.
- **The plan is about half a screen** in the Plan tab: the one point, the reader and where they read it,
  the blocks in order, the figures with their source and base, how each conflict was settled, the format
  answers, the due date, and the quality bar in a few lines (the Finish checks below). The Decision log
  tab holds the calls. Nothing else goes in the Doc.
- **The call you're least sure of** goes in the Doc as your comment on its line (SKILL.md, step 4).
- **Folder discipline.** A one-off in a single folder ends with its sources, `CLAUDE.md`, the page and its
  one number check. No other folders, no README. Renders made for checking go in the scratchpad.

## Design: the look, then two or three layouts

- **References, briefly.** One question: anything they have seen that they'd like it to feel like, and
  what they like about it. With none, one contrast question drawn from the subject (`ethos.md`).
- **Two or three layouts,** on the real content at the real size, each a real choice (which figure
  leads, or text-first against figure-first). Each is named for its idea. A due date never cuts them
  unless the user picks that trade-off (start.md).
- **Put them on the Design canvas** (design.md, section 3), always: a board at the paper's proportions
  and one at phone width for each layout; images in chat only as a preview beside the canvas link.
- **A static page makes its point at a glance** (`ethos.md`, principle 2). Name the one large object:
  usually the headline figure printed big with its base, or one chart that earns its place. A chart
  that only holds a single number is a banned default; print the number instead.
- **The look is five lines** under "The look" in the plan Doc: colors, type and sizes, the grid, the
  visual vocabulary, what is never used. **The pick** is a card; then Gate 2 (SKILL.md), and the picked
  layout is finished in place.

## Build: the page

**A single HTML page** (the usual choice): one self-contained file, styles and any drawing inline, no
outside requests. Print styles: `@page` with the agreed paper size and margins; `break-inside: avoid` on
blocks that must not split; `print-color-adjust: exact`, or a print palette that reads in grayscale; link
addresses written out where a printed reader needs them. Body type at least 9 pt on paper; a single
column at phone width. It fits the agreed page count exactly: a spill of two lines is a failure.

**A Doc:** the blocks in the Doc, tables of a few short columns; check the page count of the PDF export.

**The one check: every number traced to its source** (build.md, Checks). A small table of every figure on
the page, its source file and the exact text it comes from, read against the built page: no number on the
page missing from the table, none different, none whose source text has gone. Prove it once by changing
one figure and seeing it fail. Every figure carries what it counts and its base ("120 visits, not
people", "62% of 140 members"), and every percentage says what it is a share of.

**Then look at it, by eye.** Print it to PDF at the agreed paper size with headless Chrome, under a time
limit, stopping it only by the id you hold (shared/browser-safety.md), render the page to an image and
look: every table column present (text checks pass on a table cut off at the margin), nothing clipped,
nothing nearly alone on a second page. Keep column headers short and put the explanation in the sentence
before the table. Then open it at phone width: the main figure still reads, nothing overlaps, no sideways
scroll. When it goes to an office printer, a grayscale glance: the accent still marks what it marks.

## Finish checks and hand over

Of the Finish checks in `ethos.md`, a one-pager usually takes 1 (it beats the approved layout side by
side), 2 (the quick gate review finds nothing blocking, every figure checked against its source), 4 (it
holds on paper, on a phone and in a wide window) and 6 (printed or opened the way it will be used, and
signed off by the owner on their own device or paper); 3 and 5 only when something moves. Write the
chosen list into the plan's quality bar lines word for word.

Hand over in a few lines: the page and a PDF of it printed at the agreed size (so nobody has to set print
margins), what the number check proves, and any source conflict the page settled, with how.
