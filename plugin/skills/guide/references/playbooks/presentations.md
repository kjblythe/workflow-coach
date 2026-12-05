# Playbook: presentations

For any deck, presented live or recorded. Read it with `ethos.md` and `banned-defaults.md`; this file
adds what is particular to decks and never overrides them: which engine, how beats are planned and
designed, and the deck's two essential checks.

A **beat** below is one press: what changes on screen between one key press and the next.

Two engines:
- **The interactive deck** (`templates/interactive-deck/`): the showcase option. Per-beat animation, a
  presenter view in a second window, notes per beat, live pieces such as a working slice of a real app,
  and a PDF of every slide. Plain HTML; it opens from a folder with a double-click, and the same folder
  can be published as a private claude.ai Artifact and presented from its link.
- **Claude's Slides artifact type:** fixed 16:9 slides, design system support, simple builds and
  transitions, speaker notes, video clips, and PowerPoint (PPTX) or PDF export.

## 1. Ask the format questions

Ask them after "what it's for, who's in the room, when it's due": a few per card, one decision per
question, your recommendation first; skip any the goal answers, saying in a line what you took. Record
each answer under "Format" in the Plan tab.

1. **Is a presenter view needed?** (a second window with this beat, the next press, notes and a clock)
2. **Speaker notes:** none, one per slide, or one per beat, in step with the animation?
3. **A PDF to send afterward?**
4. **Video clips in the deck?**
5. **Live pieces:** a working slice of an app, a chart people can explore, a prototype driven on stage?
6. **Must it go out as PowerPoint**, or be edited in PowerPoint afterward by someone else?
7. **Or something simpler than all of this?**

Then ask where it will run, on a card of its own unless the material says: the room's screen or
projector, a shared screen on a call, the machine and browser it will be presented from, and whether a
clicker is used. These set the sizes and hardware you test on, so never skip it.

**Pick the engine from the answers** and recommend one, first, marked "(Recommended)":

| Answers | Engine |
|---|---|
| A presenter view, any beat that animates, live pieces, notes per beat, or the deck is the team's showcase | Interactive deck |
| Must ship as PowerPoint, or will be edited there | Slides |
| Static slides, notes per slide at most, a PDF or a PPTX, and the user picked "simpler" | Slides |
| Slides is not listed (the Artifact tool's `list` with `scope: "types"` worked, paged on or narrowed with `type_query` when it says more types exist, and has no Slides type), or the listing failed and Claude couldn't check, which is not the same as the account lacking it: say which in one line | Interactive deck, one beat per slide where nothing moves |

Offer the interactive deck up front for any talk it would help; don't wait to be asked. In its option
description, say what it gives that Slides doesn't, in the user's terms ("each point animates in as you
click, and your notes follow along in a second window"). It is as easy to start as a plain deck.

If the user wants PowerPoint and per-beat motion, say plainly that a PPTX can't carry the beats or live
pieces, and let them pick which matters more. Log the engine pick in the Decision log.

## 2. Start from the starter (interactive deck)

1. Copy `templates/interactive-deck/` into the deliverable's folder as `deck/`.
2. In `slides.js`, set `title`, `minutes` (the planned talk length, not the slot) and `notes`
   (`'beat'` or `'slide'`, from the answers).
3. Open `deck/index.html` and show the user the sample slides stepping: seeing it beats describing it.
4. Keep the sample slides as the reference for the mechanics until the first real slides go in; then
   delete them with their `css`.
5. Leave the tokens in `deck.css` as they are; the look replaces them at the end of Design. The
   starter's grey ground and quiet marks are a neutral stand-in for the mechanics, never a starting
   point for the boards. Its sample slides show the quiet default: a claim as the headline, one
   counted visual, one lit subset, no card behind a number, no small label over every headline, no
   caption per beat. Nothing is branded unless the user named a brand guide to follow (design.md, A brand guide the user names).

## 3. Plan the beats in the Plan Doc

The Plan tab carries a slide list, one row per slide:

| Column | What goes in it |
|---|---|
| Slide | Its one point, in a sentence |
| Beats | One line per press: what changes on screen, in plain words |
| Notes | The talking points per beat (or per slide), which become the speaker notes |
| Minutes | Its share of the talk |
| Live piece | What it shows and where it comes from, or none |

- **One idea per beat.** For each beat, write its first frame, its last frame, and the moment between
  that makes the point (ethos principle 2). If the first and last frames mean the same thing, cut the
  beat or find a different visual.
- **Evidence first.** A slide whose pictures build opens on its headline and quiet ground; each
  picture's own line arrives with that picture or after it, never on the opening frame over an empty
  chart (craft.md, test 4).
- **The minutes add up** to the planned length with room for questions. When they don't, cut a beat or
  a slide; never plan to talk faster.
- **Every printed slide stands alone:** its headline, every line, and its print beat. Name the print
  beat in the slide list when it isn't the last.
- **Live pieces** get a row each in the plan: what the room sees, what it proves, the steps the deck
  drives, and the data it shows (invented or mock unless the real data is the point).
- The **quality bar** is a few lines in the plan: the Finish checks that apply (section 7).

## 4. Design the beats on the canvas

- **References first** (`ethos.md`, "References and directions"). Then two or three directions on the
  Design canvas, each shown on the same two or three slides: the opening, the hardest slide, and a
  slide with a live piece if there is one. Same 16:9 size for all. When a slide carries numbers, at
  least one direction shows them as a counted picture (design.md, Numbers get a counted direction).
- **Beat by beat for the picked direction.** One board per beat, at its resting frame, so the user can
  comment on each step. One large object per slide; change in place; the accent only on what the slide is about (ethos principle 6).
  On a summary slide of several small pictures, the accent means one thing and is lit in every
  picture that carries the point, never in some (craft.md, A summary unit).
- **Judge motion before building.** A board can't show motion. Draft each animated beat as a short
  Motion study the user comments on at the exact second ("0:04 lands too fast"). The approved film is
  the reference the live beat is built to match. Find the Motion type as `motion-video.md` says (listed, not listed, or the listing failed, said in one line); when it isn't listed or couldn't be checked, build that one slide in the starter
  and let the user press through it. Pace for landing: hold after each act, settle in 500 ms or less,
  and cut a scene from a long beat rather than speed it up. A slide's motion, its presses added up,
  ends within about 6 s, and nothing narrates it: no caption arrives after a beat to say what just
  happened.
- **Live pieces get a working slice** in their window or device frame before they are designed around.
- **The look,** in a few lines under "The look" in the plan Doc and as `deck.css` tokens: ground, ink,
  the accent and its one meaning, type and why, the smallest text size (readable from the back of the
  room), depth, beat timing and the move between slides.
- **The motion vocabulary,** decided here whenever the user wants motion or flourish, never left to the
  build: how each kind of element arrives (a title, a list, a number, a chart, an image, a quote), using
  the starter's motion building blocks (its README: entrances, stagger, count up, draw, change in place,
  build-up lists, the move between slides), with timing and easing as tokens. Show it in one short study
  (a Motion film, or the deck's real first one or two slides built in the starter, which the user presses
  through and which stay in the deck) and get the user's yes. Then it
  applies everywhere by default: the user never asks for "fade these in one at a time" slide by slide.
- **Slide layouts, shared:** each kind of slide is one layout class styled once, so a change to "the stat
  slide" changes every stat slide. The starter ships title, stat, split and list; add any other kind the
  deck needs (a chart, a quote) the same way, once, in `deck.css`.
- **Standing rules per slide** at the top of its entry in `slides.js`, as a comment: every earlier note,
  so nothing the user ruled out comes back.
- The presenter view keeps the starter's neutral tool styling; it needs no boards.

## 5. Build it

- **This conversation builds from the approved boards, in place,** and owns the spine (slide order,
  ids, beat counts and notes in `slides.js`). Every slide uses a shared layout and the agreed motion
  vocabulary from its first version: choreographed beats are the default, not an upgrade the user has
  to ask for. The approved boards are the floor: each slide beside its
  board at the same size and moment is clearly better, never only equal.
- **Helpers only for a deck with many slides,** in parallel batches, each writing to
  `deck/drafts/<id>.js` (and `deck/pieces/<id>/`) for you to move into `slides.js`, so two never edit it
  at once. A short brief per build.md, with the starter's `README.md` and the slide's boards or film.
- **Look at the frames by eye:** headless Chrome under a time limit (`perl -e 'alarm 30; exec @ARGV'`
  on macOS, which has no `timeout`), a scratch `--user-data-dir`, `--screenshot`, and the address
  `index.html#3.2` picking the slide and beat at rest. Clean up exactly as
  [shared/browser-safety.md](../../../../shared/browser-safety.md) says: stop only by the id you hold, never by
  name, pattern or a `grep` list, or every app on the user's computer closes.
- The starter's `python3 deck/checks/run.py` catches a broken beat, a missing note, notes that run long
  or well short of the planned minutes, and a font loaded from outside the folder; run it before the
  gate. It also warns, without failing, on a slide with too many words, motion past about 6 s (presses
  added up), captions narrating the motion, and words ahead of their evidence (order: a panel's line
on screen before its picture arrives). Never fix a caption warning by moving the line ahead of its
picture: shorten it to a label of under twelve words, with no full stop, that arrives with the
picture. Each warning is fixed before the gate (cut what it
  names), or put to the user on a card that says what it costs and recommends the fix; never log one as
  accepted on your own (SKILL.md, Gates and reviews: A craft warning ends one of two ways). A live
  piece or video is measured only through what it reports about itself (the starter's README, A live
  piece); a NOTE that a slide is not measured means its piece or video doesn't report yet: add the
  report, never read the NOTE as a pass.
- **Every length that shows a number is measured.** Each bar, column or block drawn from a number
  carries it in `data-value`, inside its chart's `data-scale` element (the starter's README, Drawn to
  scale); `run.py` then fails any mark drawn longer or shorter than its number, such as a bar a long
  label squeezed in its row. A NOTE that no mark carries `data-value`, on a slide with bars, means
  the lengths weren't checked: add them, never read it as a pass.
- **Film each slide that moves** for the gate review: `python3 deck/checks/run.py --film 3.2` shoots
  slide 3's beat 2 about every half second from the press until it rests, into `deck/checks/film/`. Slides with numbers get the one numbers check (build.md, Checks).

## 6. The two essential checks

A slide that passes alone can break in the real setup (scaled, preloaded hidden, mirrored, entered going
back). Run both yourself before Gate 3; the user's own press-through, on their machine with their
clicker, is their step at the gate.

- **Played in two windows, as presented:** the starter's `node deck/checks/two-windows.mjs` runs the
  presenter view and the audience window together and checks they stay in step, forward and back, through
  a finished beat, a late window, a reload, a window that stops drawing and one that closes, and again
  hosted the way an Artifact shows the deck. Then look at
  the frames yourself: the notes fit and every beat ends on its rest frame. A heavy slide that stutters with both open: try the still mirror, then cut layers.
- **The PDF opened** where recipients will read it (Preview, Edge, Acrobat): every page stands alone and
  nothing prints mid-motion.

## 7. Finish checks that apply

For an interactive deck, all six from `ethos.md` apply: it beats the approved boards and films side by
side (1); the quick gate review finds nothing blocking (2); every resting frame matches the end of its
motion, going back and in print (3); it holds on the room's screen and the smallest window in scope, in
reduced motion and high contrast (4); no stutter on the presenting machine with both windows open (5);
and it is played as it will be presented, then signed off by its owner on their own machine (6).

## 8. Hand-over (interactive deck)

The where-it-runs answers (section 1) say which browser it's presented from and how; ask on a card only
what they leave open. When it's presented from Chrome or Edge on a Mac with the audience window on
another screen, or shared on a call, the hand-over gives the one command the presenter needs, in its own
code block: `bash "<deck folder>/present.sh"` (add `edge` for Edge). Say why in a sentence: macOS stops
drawing a window it counts as hidden, so the room or the call would see a frozen slide, and the launcher
turns that off. Say when to quit: the setting lasts until the browser quits, so quit it after the talk.

**When the deck is shared as an Artifact link,** publish it with the publish skill: `index.html` as the
page and the deck's other files (`deck.css`, `deck.js`, `slides.js`, and `pieces/`, `media/`, `fonts/`
when there are any) as its files, at the same paths. The publish skill also writes the deck's own link
into the published copy and publishes again to the same link, so the deck can open its presenter view
from a real link; the deck's folder doesn't change. Keep it private unless the user asks to share it.
Then the hand-over tells the presenter, in plain words:
- Open the link and click the slide once: the keys work only after that click, and it doesn't move
  the deck.
- Press P, or click Presenter view: the presenter view opens in a new tab, and the tabs stay in step.
  Where no tab opens (a deck published without its link written in, or a browser that refuses it), a
  notice says to open the same link in a new tab with `#presenter` at the end; give that link in its
  own code block.
- Press F in the audience tab for full screen, or click Full screen.
- The PDF comes from the deck's folder, not the link: an Artifact can't print.
- The command that keeps the audience view drawing, unprompted, whenever the presenter may use a
  second screen or a call from Chrome or Edge on a Mac: give it when the where-it-runs answers say so,
  leave it out only when they rule it out, and ask on a card only when they leave it open. In its own
  code block, with the deck's folder (where `present.sh` is) and the real link filled in (`edge` in
  place of `chrome` for Edge):

  ```bash
  bash "<deck folder>/present.sh" chrome "<the link>"
  ```

  When the presenter is someone other than the author, they won't have the deck's folder: give the
  one-line form instead, which needs none. First quit the browser completely (Cmd-Q; the setting applies
  only when it starts), then run, in its own code block (`Microsoft Edge` in place of `Google Chrome`
  for Edge):

  ```bash
  open -na "Google Chrome" --args --disable-backgrounding-occluded-windows "<the link>"
  ```

  Say why: macOS stops drawing a browser window it counts as hidden (on another screen or Space,
  covered, or shared on a call), so the room sees a frozen slide while the presenter view still says
  it's in step, and this reopens the browser with that turned off. Say when to quit: `present.sh`
  quits the open browser first (it asks; with the one-line form the presenter quits it), and the
  setting lasts until the browser quits, so quit it after the talk.
  And one more step: drag the audience tab out into a window of its own, then move that window to the
  room's screen.

Before handing it over, check the two views stay in step on the link, as the publish skill's "See it
load" step says: in a browser signed in to claude.ai, the audience tab and a presenter tab opened by its
address, a few presses forward and back, and the same slide and beat in both. If that couldn't be done,
say plainly what wasn't checked; never claim a check that wasn't done.

## 9. The Slides route

When the deck must go out as PowerPoint, will be edited there, or the user picked something simpler.

- Start it from the Slides artifact type (the Artifact tool's quickstart with `intent: "slides"`).
- **Plan:** the same slide list, one point per slide; builds instead of beats; notes per slide.
- **Design:** references first; directions shown as two or three sample slides in the Slides type
  itself, at its fixed 16:9; the picked direction becomes its design system.
- **Build** in the Slides artifact, builds simple and one per point. **Check** that every slide's text
  fits and has its notes; open the exported PPTX in PowerPoint (fonts can reflow) and read the PDF.
- **Finish checks:** 1, 2 and 6 always; 3 and 5 only where slides have builds; 4 as the room's screen.
- If per-beat motion or a live piece turns up later, say so at once: it means moving to the
  interactive deck, which is cheaper before the build than after it.
