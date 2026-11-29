# Playbook: websites

For scrolling story sites, landing pages and small multi-page sites. Read it with `ethos.md` and
`banned-defaults.md`; this file adds what is particular to the web and never overrides them.

A **section** below is the site's unit: one screen-sized step of the story (a beat), or one block of a
landing page. A site is harder than a document because behavior (scrolling, pinning, panels, resizing,
motion) can't be judged on a board, and test browsers lie about how it feels in the owner's hands.

## The format questions

Ask these after the goal, one decision per question, your recommendation first; skip any the goal
answers, saying in a line what you took. Record each answer under "Format" in the Plan tab.

1. **Who opens it, and where?** Options: "A private link I share with a few people (Recommended for a
   first version)" · "Our team's own hosting, behind company sign-in" · "A public site". This sets the
   hosting (below). Prove the route before Design starts: publish a one-line test page the way the site
   will be shared and confirm someone in the audience can open it. An organization may block public
   links or outside sharing; finding that at the last gate means rebuilding the plan around it.
2. **Does it hold anything that must stay private?** Unpublished numbers, names, quotes, anything the
   user's organization restricts. If yes: the site carries only what the user has cleared for that
   audience, totals rather than rows, and nothing row-level in what is shared (below). Never host it
   publicly. Confirm with the user that the share route is approved for that material.
3. **Will people read it on a phone?** Default yes. A yes means every section and every visual gets a
   real phone layout, planned and designed, never a desktop page shrunk to fit.
4. **Do readers need the full text as well as the story?** If yes, plan a reading view: the whole text
   as one plain long page (or an overlay over the site), with its charts.
5. **Does anyone need a download?** A PDF is usually printed from the reading view. Say so in the plan,
   because print has its own layout and its own checks.
6. **Which sizes are in scope?** Recommend: phones from 360 px wide, tablets, a short laptop window
   (about 1024 x 600) up to a wide desktop (2560 px). The smallest and largest are the two you check.

An extra interactive piece (a chat, a live data panel, a form) is its own deliverable with its own plan
and its own written contract for what it may show. Raise it as a separate piece, never as a section.

## Plan

**Content first.** Agree what the site says before anyone talks about how it looks.
- List the sections in the Plan tab, in order. For each: its one point in a single sentence, the
  visual's job in another, and the numbers it shows with their source and base.
- For a section that moves, write its first frame, its last frame and the one moment between them that
  makes the point (`ethos.md`, principle 2).
- **The page stays plain; the detail sits one step away.** Section text says who and when in words a
  reader would use ("the people who answered in week four"). Bases, date windows and definitions live
  in an evidence layer the reader opens on purpose (a side panel, a note, an appendix). A caveat is said
  once, in the place it matters.
- **One source for the words and one for the numbers.** Text written in a Doc comes into the site from
  an export of that Doc, never retyped; numbers come from their source through a script, each with its
  base; quotes are word for word from their source.

**The Plan Doc** has the Plan tab (the current plan, with the quality bar in a few lines) and the
Decision log; a site with many sections adds a Build tracker tab, one row per section. Research behind a
call goes in its own tab, so the Plan stays readable.

## Design

**References and directions.** Follow `ethos.md` ("References and directions"). Show two or three
directions on the Design canvas, on the same real sections at the same size, each with its phone board
beside its wide one. The user picks; build only the pick.

**A working slice whenever behavior is being decided.** Boards can't settle how the site scrolls, pins,
pages, opens a panel, resizes or moves. Build a real page of one or two sections with real content,
nothing else, and put it in front of the owner on their own device early; a long build before the first
look wastes the most time. For any scroll mechanic (pinning, paging, snapping), a small standalone
feel-test page comes first, tried with their own trackpad, mouse and phone, and is integrated only once
they say it feels right. Never present your own checking tools as something for the owner to review.

**The look.** Once a direction is picked, write it under "The look" in the plan Doc, or, when helpers
will build sections, as `design/contract.md` in the site folder (design.md, section 6): color and type as
named tokens in one file, with the reason for the type; the grid, the sizes where the layout changes and
what the phone layout does; the visual vocabulary and what it never uses (`banned-defaults.md`); each
visual's motion mode (below), holds, settle, and what reduced motion and print show; backgrounds between
sections; and the controls. Controls look like controls: a state change shows through layout, never a
color band or stacked cards (`ethos.md`, principle 9).

**Standing rules per piece.** Before revising any section or component, list every earlier note on it
and write its standing rules at the top of its file ("never the ring icons", "the caption stays one
line"). A new note adds to them; it never brings back something the user ruled out.

## Build

**A static site by default:** plain files, built once, no server, database or login of its own, so it
hosts anywhere and has little to break. A piece that truly needs a server (a chat, live data) is its own
deliverable. The folder holds a README (what the site is, how to run and share it, the rules that hold
everywhere) and the look; work on a branch where the user has a repository.

**Content as data.** One file per section, holding its words and naming its visual. A number in the
text is never typed: the text names it, and the build fills it in from the exported source and fails on
a name it can't find. That is the site's numbers check (build.md, Checks), proven once.

**Helpers for sections, in parallel.** This conversation owns the plan, the calls and the site's spine;
helpers build bounded pieces (a section, a visual) that don't touch each other. A short brief per
build.md, carrying this line verbatim: "The approved design is the floor. If what you built looks
finished, push it further, then look for anything that reads cheap: banding, seams, jagged edges,
stutter, font swaps, layout shift." Check what each made before you say it's done.

**Motion.** Each visual uses one of three modes, and none is driven by scroll position or scroll speed:
- **Steps:** the reader's action (a scroll to the next stop, a key, a click) picks the state; the
  change plays at the visual's own pace.
- **Paints in:** it plays once when its section arrives and then rests.
- **Plays:** it plays on arrival or on a Play control, with a Replay.
- A play starts promptly, within a fraction of a second of its section arriving. Preparation never
  holds it: what isn't ready plays on a stand-in and is swapped in. Heavy drawing that never changes is
  done once at build time, not in the reader's browser.
- Hold after each act; cut a scene rather than speed things up; settle in 500 ms or less; the rest frame
  is the end frame (`ethos.md`, principle 8). Animate only movement, fading, blur and clipping, which
  browsers draw smoothly; never animate size or layout.
- Under reduced motion (the device's own setting; add no switch of your own), every visual shows its
  rest frame, and a stepped visual becomes a set of stills.

**Every visual has a real phone layout,** decided with the visual: one that steps beside text on a wide
screen might become a short deck of cards; one that can't work small gets a version making the same point.

**Scroll mechanics have one owner:** the browser's own snapping or a script, never both; two movers
fight under real hands. A section's layout (pinned, scrolling inside, flowing) is decided from the window
size and the content alone, measured one fixed way, so it can't flip as it changes its own height.

**Basics that are never optional.** Real buttons and links; keyboard use with a visible focus; a skip
link; labeled dialogs that trap focus and close on Escape; one overlay at a time; text alternatives for
visuals; contrast that holds in high-contrast mode; fonts and assets served with the site rather than
pulled from elsewhere where the host's security rules require it; a weight budget per page.

### The essential checks

Beyond the numbers check, a site gets two; everything else is checked by eye:
- **Phone and wide widths.** Scroll it top to bottom at the smallest phone and the widest desktop in
  scope, and in a short laptop window: nothing clipped or overlapping, every section reachable, the phone
  layouts as designed. Judge a full-height rule where only the rule can make it pass.
- **The sharing route proven:** the built site opened the way the audience will open it. Private
  material: nothing row-level, no identifiers or names in what is shared.

## Test it the way it runs

- **Real input, by hand.** A test browser's simulated scroll can take the wrong path through the code
  and never reproduces a real trackpad's momentum or a thumb on a phone. Try each scroll mechanic with a
  trackpad, a wheel mouse, the keys and a phone, in a visible browser (a hidden preview pane may run no
  animation at all). A `?debug` readout of what each gesture did helps when something misbehaves.
- **What the owner sees.** When the owner reports something you fixed, check what their own running
  copy serves before changing code; a stale local server can serve new pages with old styles.
- **The owner's own laptop and phone** at Gate 3, where it will be hosted. That try is part of the gate,
  never replaced by a passing check.

## Hosting and sharing

Explain the options in plain words at the format question and recommend one. Publishing or sharing
anything needs the user's explicit yes each time.
- **An Artifact page:** private, shared only by link when the user chooses; best for prototypes, feel
  tests and small sites of a page and a few files. Check its size limit (16 MB a page) before planning
  large media. The publish skill (`/publish`) puts the built site there.
- **The team's own hosting,** if they have it: usually company sign-in in front, and a pipeline that
  publishes the main branch. Ask who runs it. Don't set up hosting for a non-technical user; write a
  short note of what the site needs (static files, any security rules it must meet) for whoever does.
- **A public site:** only with the owner's explicit approval, and never with private material.

## Finish checks that apply

All six Finish checks in `ethos.md` apply. For a site: side by side with the approved boards and slices,
the build is clearly better (1); the quick gate review finds nothing blocking (2); every visual's rest
frame (skip, reduced motion, print) matches the end of its play (3); it holds at phone and wide widths,
in reduced motion and high contrast (4); motion is steady on the owner's own hardware (5); the owner
opens it where it will be hosted, on their own devices, and signs off (6).
