# Interactive deck starter

A presentation that runs in the browser: one press plays one beat, a presenter view follows in a
second window, live pages run inside slides, and every slide prints to a PDF. Plain HTML, CSS and
JavaScript: no build step, no install, nothing fetched from the network. The same folder also runs
from a claude.ai Artifact link, presenter view included (Present from an Artifact link).

The three slides in `slides.js` show the mechanics, and what a quiet slide looks like: a stat slide whose
48 dots (one per person) arrive staggered and whose 18 light as the number counts up, a list that builds
one short item per press beside a live piece, and a chart whose baseline draws and whose busiest week
lights in place. Each has one claim as its headline, one visual that counts something, one lit subset,
a source line, and no card, small label or caption it doesn't need. Each sits on a shared layout; their
figures are samples. Replace them with the deck's own.

| File | What |
|---|---|
| `index.html` | The deck. Open it in Chrome or Edge |
| `slides.js` | The spine: settings, then one entry per slide with its beats and notes |
| `deck.css` | Tokens on `:root` (placeholders until the design contract replaces them), the motion blocks, shared layouts, presenter view, print |
| `deck.js` | Builds the slides and runs the show. Rarely edited |
| `pieces/` | Live pages a slide embeds. `placeholder.html` shows the protocol |
| `checks/` | `run.py` runs the quick checks and the craft warnings; `checks.js` and `craft.js` hold them |
| `present.sh` | On a Mac, opens the deck in a browser that keeps every window drawing (Present with two windows) |

## Run it

Double-click `index.html`, or drag it into Chrome or Edge. Press **F** for fullscreen. Nothing sits
on the slide but the slide and, when it takes more than one press, a row of beat marks (the current
one in `--pip`, the ink by default: never the accent, which means one thing). A copy opened from the
folder or from a server on this machine behaves the same inside an editor's or an app's preview pane;
only a deck served from elsewhere and shown inside another page, as an Artifact is, counts as hosted.

| Key | Does |
|---|---|
| → Space PageDown, or a click | Next beat, then next slide. On slide 1 the first press plays its first beat. A press while a beat is still moving finishes it (fast, never a jump), in every window; the next press always moves on |
| ← PageUp, or Shift-click | Back a beat, shown at rest (no replay) |
| Home End | First or last slide |
| F | Fullscreen |
| P | Presenter view, in a second window (from an Artifact link, in a new tab: Present from an Artifact link) |
| O | Audience window, from the presenter view: opened, or brought forward |
| T | Start or pause the presenter's clock |
| M | Presenter mirror: live (beats play there too) or still (each beat at rest) |
| H | High contrast, in every window |
| E | Print view: every slide at its print beat, ready for a PDF (from the deck's folder only) |
| ? | The key list |

The address remembers the place: `index.html#3` is slide 3, `#3.2` is its beat 2, both at rest.
`#presenter` opens the presenter view (`#presenter-3.2` on slide 3, beat 2) and `#print` the print view.
The older `?view=presenter` and `?print=1` still work from the folder.

## Present with two windows

1. Open the deck, press **P**. The presenter view opens: this beat, the next press (after the last
   beat, an end card), every beat's note
   for the slide (click one to show that beat), a jump list of slides, and a clock against the planned
   length with the time on this slide and whether the talk is on pace. The Next button says what the
   next press will do: Play, Finish or Next. The deck waits on slide 1 until the first press.
2. Drag the audience window to the projector and press **F** in it. If the browser blocks the window,
   the presenter view says so: allow pop-ups for the page and press **O** again.
3. Drive from either window; the other follows. The chip in the presenter's bar says how the audience
   window is doing: **Audience in step**; **Audience on 3.2** when it has been on another beat for
   more than a second and a half; **Audience not drawing** when it has the right slide but isn't
   drawing it (see below); **Audience window gone** when it was closed.
4. Either window can be reloaded mid-talk: it asks the other where the talk is and arrives there at
   rest. A window opened late never moves the others. The clock survives a reload; **Reset clock**
   asks for a second click. **Exit presenter** goes back to the audience view.

**On a Mac, with the audience window on another screen or shared on a call,** open the deck with
`bash present.sh` (or `bash present.sh edge`) instead. macOS counts a window on another Space, or one
covered by another window, as hidden, and the browser stops drawing it: the presenter view still says
the audience is in step while the room or the call sees a frozen slide. The launcher starts the browser
with that turned off. It quits an open browser first (it asks), and the setting lasts until the browser
quits, so quit it after the talk.

The deck works alone, with no presenter view; a single screen needs nothing else. Both windows share
one browser process, so everything the presenter mirror plays costs the room frames. If a heavy
slide stutters, switch the mirror to still (M): each beat shows at rest and live pieces pause.

## Present from an Artifact link

A deck published as a private claude.ai Artifact is shared as one link and presented from it, with
nothing changed in the deck. Publish `index.html` as the Artifact's page and every other file the deck
uses as its files, at the same paths: `deck.css`, `deck.js`, `slides.js`, and `pieces/`, `media/` and
`fonts/` when the deck has them. To present from the link:

1. Open the link and click the slide once. Inside an Artifact the keys reach the deck only after a
   click, and that first click doesn't move the deck. For the first few seconds a line at the top
   says so.
2. Press **P**, or click **Presenter view** (it shows while the pointer moves). The presenter view
   opens in a new tab. From an Artifact link the deck never opens a window itself: one opened from
   inside an Artifact keeps the Artifact's sandbox and comes up broken. Instead, **Presenter view** is
   a real link to the deck's own link with `#presenter` at the end, and **P** clicks it; claude.ai
   opens a link clicked inside an Artifact as an ordinary tab of its own. A deck can't read its own
   link from inside an Artifact, so publishing writes it into the published copy:
   `<meta name="artifact-link" content="https://claude.ai/artifact/<the deck's id>">` at the top of
   `index.html` (the plugin's publish skill does this after the first publish, then publishes again
   to the same link). Only that form of link is taken: a `claude.ai/code/artifact/` link hasn't been
   tested as a deck's own link, so the deck ignores it and shows the notice below. A notice with the link stays until the presenter tab opens, so where no tab
   opened, the link is there to copy. **O** in a presenter tab opened first opens the audience view
   the same way. While the other view is open in a tab, **P** or **O** says so and opens no second one.

   Without the link written in, a notice says what to do instead: open the same link in a new tab
   with `#presenter` at the end, in place of any `#` part already there:

   ```text
   https://claude.ai/artifact/<the deck's id>#presenter
   ```

   The two tabs stay in step, and either one can drive. Either can be opened first.
3. Put the audience tab on the room's screen and press **F**, or click **Full screen**. If the browser
   refuses, or full screen hasn't started two seconds later, a notice names its own full screen
   instead (Control-Command-F on a Mac, F11 on Windows).

What differs from the folder:
- **No printing.** An Artifact can't print, so **E** says to make the PDF from the deck's folder
  (Export a PDF), and the key list says the same.
- **The place is written `#3-2`, not `#3.2`.** An Artifact passes on only letters, digits and hyphens
  after the `#`; the deck reads both forms.
- **On a Mac with the audience tab on another screen or shared on a call,** the drawing problem in
  Present with two windows still applies: open the link with `bash present.sh chrome "<the link>"`
  (from the deck's folder), drag the audience tab out into its own window, and quit the browser after
  the talk. A presenter without the deck's folder uses the one-line form, which needs none: quit the
  browser completely first (Cmd-Q; the setting applies only when it starts), then run, with
  `Microsoft Edge` in place of `Google Chrome` for Edge:

  ```bash
  open -na "Google Chrome" --args --disable-backgrounding-occluded-windows "<the link>"
  ```

## Add a slide

Copy an entry in `slides.js` and change it:

```js
{
  id: 'what-changed',                 // unique, lowercase-with-dashes
  layout: 'stat',                     // optional; a shared layout (below)
  html: `<h1 class="title" data-in="rise">...</h1>`,  // the markup; no id attributes (the presenter draws slides twice)
  css: `[data-slide="what-changed"] .title { ... }`,   // optional; only what this slide alone has
  beats: [
    { note: `What to say on arrival.` },
    { note: `What to say at beat 2.` },
  ],
}
```

Slides are authored at 1600 × 900 and scaled to fit any window. Order in the list is the order shown.

## Shared layouts

Each kind of slide is one class in `deck.css`, styled once, so every slide of that kind changes
together. A slide names its layout with `layout: 'stat'`, and the deck puts `.layout-stat` on it.

| Layout | Holds |
|---|---|
| `title` | A large title and a lead, centered vertically |
| `stat` | The claim on top; under it one `.stat` (`.num` and its line, `.what`) beside the marks that prove it, then a `.source` |
| `split` | Two columns: words on the left (`.words`), one object on the right (a chart, a live piece, an image); a `.source` under both |
| `list` | Title, then one large `.list` |

Shared parts any layout can use: `.title`, `.lead`, `.list`, `.source` (where the figures come from,
or what they are measured against; never a caption), `.dots` (counted marks: one `<i>` per real unit, quiet in `--quiet` until the slide
lights its subset; `--cols`, `--dot` and `--dot-gap` set the grid) and `.kicker` (a small label over a
headline, for the slide that needs one, not every slide). Nothing sits on a card by default: when the
design calls for a surface, the design contract adds it. When a new kind of slide turns up twice, add
`.layout-<name>` to `deck.css` rather than copying a slide's `css`. A slide's own `css` is for what only
that slide has, such as a chart's marks.

## Add a beat

Add an entry to `beats`, then make that press do one thing, with the motion blocks below:
something arrives, a list grows, a number counts, the object changes in place. A video plays with
`<video src="media/clip.mp4" muted playsinline data-play-at="2"></video>`; at rest, and in print, it
shows its last frame. The checks read its length from the file, but not the words drawn into its
pictures: list each line that appears after its motion starts, with when, as
`data-words='[{"at": 2000, "text": "18 people at week 6"}]'` (milliseconds from the press; `'[]'` when
there are none), and count the words its last frame shows as `data-print-words="4"` (`"0"` for none).
Without them, the slide's captions and words are reported as not measured.

## Motion

Motion is set once for the whole deck: an attribute on an element says what it does, and the tokens
at the top of `deck.css` say how it looks. Choose the vocabulary at Design (how a title, a list, a
number and a chart arrive) and use it on every slide, so no slide needs its motion written by hand.

| Attribute | Does |
|---|---|
| `data-beat="k"` | The element appears at beat k, with the deck's default entrance (`--enter`). Without it, an element with `data-in` arrives at beat 1, as the slide arrives |
| `data-in="rise"` | Its entrance. `rise` (a short move up and a fade), `fade`, `reveal` (a wipe from the left), `reveal-up` (a wipe from the bottom), `scale` (from 96%), `draw` (SVG strokes drawn on), `none` (appears, no motion) |
| `data-stagger` | On a parent: its children enter one after another, in the order written, `--stagger` apart, on the parent's beat. Its `data-in` sets the children's entrance; set `--stagger` on the parent to change one interval |
| `data-build` | On a list: the first item at beat 1 (or `data-build="2"`: from beat 2), then one item per beat. Earlier items step back to `--dim`; print shows them all at full strength |
| `data-count` | A number counts up to the text written in the element, on that element's beat, and lands on that exact text: `1,600`, `100%`, `$12,345.50`, `-12.5%`, `40 ms`. `data-count="90"` counts from 90 (it can count down). Plain text only |
| `.at-k` | Change in place: a class on the slide for every beat up to the current one (pattern below) |

| Token | Sets |
|---|---|
| `--enter` | The default entrance for `data-beat` elements |
| `--beat-in`, `--ease-settle` | How long an entrance takes and how it settles |
| `--beat-rise`, `--in-scale` | How far `rise` travels; where `scale` starts |
| `--stagger` | The interval between staggered children |
| `--arrive-delay` | How long entrances on arrival wait into the move between slides |
| `--draw`, `--ease-draw` | How long a stroke takes to draw on |
| `--count` | How long a count takes |
| `--dim` | The strength of earlier build-up items |
| `--change` | How long a change in place takes (a subset lights, a bar grows, a value swaps) |
| `--slide-move`, `--move`, `--ease-move` | The move between slides: `fade` (through the ground: the old slide's content leaves, then the new slide arrives), `push` (the new slide pushes the old one off to the left) or `none` |

```html
<h1 class="title" data-in="rise">...</h1>      <!-- the claim, on arrival -->
<div class="dots" data-stagger data-in="fade"> <!-- one dot per person, one after another, on arrival -->
  <i></i><i class="lit"></i>...
</div>
<p class="stat" data-beat="2"><b class="num" data-count>18</b><span class="what">came back</span></p>
<ol class="list" data-build>...</ol>           <!-- one item per press -->
<svg>                                          <!-- the baseline draws, then each column arrives -->
  <line data-in="draw" .../><g data-stagger data-in="fade"><g>...</g><g>...</g></g>
</svg>
```

**Change in place** (a subset lights, a bar grows, a value swaps): write each state as the resting
style under the slide's `.at-k` class, with a `transition` on the element, using `transform`,
`translate`, `scale`, `opacity` or a colour:

```css
[data-slide="x"].at-2 .dots .lit { background: var(--accent); }   /* the 18 light at beat 2 */
[data-slide="x"] .bar { transform: scaleX(.32); transition: transform var(--change) var(--ease-settle); }
[data-slide="x"].at-2 .bar { transform: scaleX(.71); }             /* a bar grows at beat 2 */
```

For a value that swaps, stack both values in one grid cell and cross them over. The stat and chart
slides in `slides.js` light their subsets this way.

Every block keeps the rules that keep each view honest:
- **It holds still once it lands.** Entrances are from-only keyframes, so the resting style is the
  end of the motion; nothing loops or drifts.
- **Rest is instant.** Going back, a jump by address, a reload, print, the still presenter mirror
  and reduced motion all show the final frame at once: counts at their text, strokes drawn, items in
  place. A beat always plays from the frame before it, whatever was on screen.
- **A press mid-beat finishes it** (entrances, staggers, counts, draws, changes and the move between
  slides) in a fraction of a second, and the next press moves on.
- **The move between slides plays going forward only**; back and jumps cut.
- **Light on the machine:** only `opacity`, transforms and colour move, plus `stroke-dashoffset` for
  draw and `clip-path` for reveal. Entrances use the `translate` and `scale` properties, so an element's
  own `transform` is kept.

Things that bite:
- `draw` draws every stroked shape inside the element (it sets `pathLength="1"` and a dash). Keep
  dashed lines and gridlines outside it, or give them their own `data-in`.
- `reveal` clips the element while it plays; anything reaching more than 60px beyond its box shows
  only at the end.
- An element hidden until its beat still takes its space, so the layout never jumps.
- Settle into rest in 500 ms or less, hold after each act long enough to read it, and when a slide
  runs long, cut a beat instead of speeding the tokens up. A slide's motion, all its presses added up,
  ends within about 6 s: the marks build, one thing lands, then it rests.
- No caption narrates a beat. A sentence that arrives after the marks move, to say what they just did,
  is cut: the marks show it. A short label arriving with its own mark is fine, and so is a `.source`.
- Evidence first. A picture's own line (in the same panel) arrives with the picture or after it, never
  on screen before it: give the line the picture's `data-beat`. The opening frame is the headline and
  quiet ground, not a full set of words over empty charts.

## Drawn to scale

A bar, column or block whose length shows a number carries that number in `data-value`, and the marks
of one chart sit inside one element with `data-scale` (`data-scale="width"` or `"height"` names the
side that is the length; left empty, it's the side that varies most):

```html
<div class="chart" data-scale="width" aria-label="Sign-ups per week">
  <i style="width: 120px" data-value="12"></i>
  <i style="width: 190px" data-value="19"></i>
</div>
```

Draw every mark from zero, on its chart's one scale; a negative number is drawn as long as its size. `deck.css` keeps a `data-value` mark from being
squeezed by its row (a long label beside a bar in a flex row shrinks it otherwise), and the scale check
measures each mark at the slide's last beat and fails when a drawn length doesn't match its number. Dots
or squares that count one unit each need no `data-value`: their count is the number.

## Add a note

Each beat's `note` is what the presenter sees while that beat is on screen, with the next press's
note underneath. For one note per slide instead, set `notes: 'slide'` in `DECK` and give each slide a
`note`. The checks hold the deck to whichever you choose. Notes go in backticks, as in the starter: an
apostrophe inside single quotes ends the string and stops the whole deck loading.

## A live piece

A slide can hold a working page: a slice of a real app, a chart to explore, a prototype. It runs in a
frame on the slide, and the deck's presses step it, so the slide's words and the piece move together.

1. Put the page in `pieces/` (or anywhere inside the deck's folder).
2. On the slide, add `<div data-piece></div>` where it goes and a `piece` entry:
   `piece: { src: 'pieces/my-piece.html', frame: 'window', steps: 3 }`. `frame: 'device'` draws a
   phone-shaped frame instead; change its size in `deck.css` (`.piece-device`) to match the device.
3. Give the piece the protocol (copy the marked block from `pieces/placeholder.html`):

| Message | Direction | Meaning |
|---|---|---|
| `{ type: 'piece:ready', steps, motion, words, printWords }` | piece to deck | Loaded; how many steps it has; and, for the craft warnings, how long each step moves (`motion: [ms, ms, ...]`, from the press until it rests; `loops: true` if something never stops), each line of words that arrives after its marks start moving (`words: [{ step, at, text }]`, `at` in ms from the press; `[]` when none), and how many words it shows at its print step (`printWords`, every visible word, as the deck counts its own). Leave any out and that slide is reported as not measured |
| `{ type: 'deck:step', step, mode }` | deck to piece | Show step `step` (the slide's beat). `mode` is `'play'` or `'rest'` |
| `{ type: 'deck:visible', visible }` | deck to piece | Pause any loop while `visible` is false |
| `{ type: 'piece:key', key, shiftKey }` | piece to deck | A key pressed inside the piece, so the arrows keep working |

Things that bite:
- **Print sends the piece its print step at rest.** The piece must draw that step without animating,
  and its resting state must be the end of its motion.
- **A piece that fetches files** (data, images by URL) won't work from a double-clicked folder; serve
  the deck instead: `python3 -m http.server 8000` in this folder (on Windows, `py -m http.server 8000`,
  or `python -m http.server 8000` where `py` isn't installed), then open `http://localhost:8000/`.
- **Pieces load for the slide on screen and its neighbors only**, hidden, never `display: none`, so
  they arrive ready.
- **Opened on its own,** a piece steps with its own arrows, for building and checking it alone.

## Export a PDF

From the deck's folder (an Artifact link can't print), press **E**, then print that page (Cmd+P or Ctrl+P), choose Save as PDF, set margins to none and turn
on background graphics. Each slide prints on its own 1600 × 900 page at its `printBeat` (the last beat
unless the slide says otherwise), with every live piece on its print step.

Without a window, with Chrome:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --user-data-dir="$(mktemp -d)" --no-pdf-header-footer --virtual-time-budget=5000 \
  --print-to-pdf=deck.pdf "file://$PWD/index.html?print=1"
```

A heavy piece that animates in may need real time rather than a time budget: drive the browser over
its debugging protocol and wait for `window.__printReady` before printing. Soft shadows print as grey
boxes in macOS Preview, so print swaps `--shadow` for `--shadow-print`. Open the PDF in Preview
before sharing it.

## Checks

```bash
python3 checks/run.py           # run the checks
python3 checks/run.py --prove   # plant a fault for each check in a copy, confirm each one fails
```

| Check | Fails when |
|---|---|
| beats | Two slides share an id, a slide has no beats, or anything on a slide (a `data-beat`, a `data-build` list's last item, an `.at-k` in its `css`, a video's `data-play-at`, `printBeat`, a piece's steps) asks for a beat the slide doesn't have; a `data-in` names no entrance, a `draw` has no shape, a `data-count` holds no number; or a piece doesn't load |
| notes | A beat (or slide) has no note |
| timing | The notes, spoken at a quick pace, run past `DECK.minutes`, or at a careful pace fall short of 85% of it |
| fonts | A font is loaded from outside this folder (a font service, or an `@font-face` or `@import` of an outside address) |
| print | The print view, printed to a PDF in headless Chrome, doesn't have exactly one page per slide (something outside the slides prints, such as a hidden notice fixed to the window, or a slide runs taller than its page) |
| scale | A mark with `data-value` is drawn longer or shorter than its number on its chart's scale (by more than 3% or 2 px), or sits outside any `data-scale` (Drawn to scale). Measured on the slide at its last beat, in `craft.js`. A deck with no `data-value` marks gets a NOTE: nothing was held against its number |

Then four craft warnings, measured on the deck itself (`checks/craft.html` plays every beat of every
slide and reads what moves from the browser's own list of animations). They count meanings, not
pixels: a slide of 300 dots with one lit subset is one visual. A warning prints WARN and never fails
the run; cut what it names, or put it to the user on a card, and log their answer if they keep it
(never keep one on your own). If the measuring page can't run, that is a
FAIL, so "nothing found" and "not measured" never look the same.

| Warning | Warns when |
|---|---|
| words | A slide carries more than 130 words at its print beat, its live pieces' and videos' reported words included |
| motion | A slide's motion, its presses added up (each from the press to the last thing settling, the move between slides included), runs past about 6 s; or something never stops moving |
| captions | A sentence (five or more words ending in . ! or ?, or twelve or more however it ends) arrives after the slide's first marks start moving. A short label with its mark, or anything in a `.source`, is not one |
| order | A picture arrives on a later press (a `data-beat` element holding a mark) while a line of five or more words in its own panel (its parent, below the slide) is already on screen: the words that read the evidence come ahead of it |

A live piece or a video moves inside itself, out of the checks' sight, so it reports itself: a piece
in its `piece:ready` message (`motion`, `words` and `printWords`, A live piece), a video through its
own length, its `data-words` and its `data-print-words` (Add a beat). What it reports counts with the
slide's own motion, captions and words. What it doesn't report is not measured: a NOTE line for that
slide, never a PASS. A slide that is one full-bleed piece is measured only through its report.

The thresholds pass the densest slide this plugin's owner approved (a summary of four
small counted visuals: 124 words, 5.6 s, no captions).

**Film a beat** for a review, as a strip of frames about every half second from the press until it
rests: `python3 checks/run.py --film 3.2` (slide 3, beat 2) writes them into `checks/film/`. The times
come from the browser's virtual clock, so they are close, not exact.

They run in headless Chrome or Edge against the real `slides.js` (set `CHROME=` to point at another
browser), or open `checks/check.html` in a browser to read them there. Run them after every change to
`slides.js` and before every rehearsal. The fonts check reads the folder's files and the print check
prints the deck, both in `run.py`; the rest run in `checks.js`, and the warnings in `craft.js`. A new
check goes in `checks.js`, with a planted fault for it in `run.py`'s `FAULTS`, so `--prove` shows it
catches what it should; `--prove` needs the starter to pass with no warnings and every slide measured first.

**The two-window check** runs the presenter view and the audience window together, served over http
on this machine only, and checks they stay in step: slide 1 waiting, every press forward and back, a
press that finishes a beat, the end card in the presenter's Next press box on the last beat (reached
press by press or by a jump), quick presses with motion turned off, a window opened mid-talk, a reload,
the presenter's notes showing the current note's first line on every move, a window that stops
drawing (waiting up to 4.5 s for the chip to say so), one that closes, **F** starting full screen with
no notice, and **P** opening the presenter view. Then it frames the deck the way an editor's or an
app's preview pane shows a local file, from this machine's server and from `file:`, and checks it
isn't treated as hosted: no hosted controls or first-click line, printing offered, **E** opening the
print view. Then it runs the deck hosted, the way an Artifact shows it (on a site of its own, inside
another site's frame that gets only the `#` part of the address and no referrer, with pop-ups and full
screen refused):
`#presenter` opens the presenter view and the two tabs stay in step; the first click gives the keys
focus without moving the deck; **P**, **F** and **E** each show their notice when refused, and **F**
does too when the browser never answers; with pop-ups allowed, **P** and the Presenter view button
still open no window and show the notice, and when the host passes its link on, one click copies it
(a `claude.ai/code/artifact/` link is never taken as the deck's own).
Last, a copy of the deck with its own link written in, on a stand-in for claude.ai that the browser
answers itself (nothing leaves the machine): **Presenter view** is a real link to that link with
`#presenter`; **P** and a click on it each open the presenter view in a new tab, in step; a presenter
tab opened first opens the audience with **O**; with pop-ups refused nothing opens and the notice keeps
the link until a presenter tab opens. It needs Node 22 or later:

```bash
node checks/two-windows.mjs
```

The checks don't see motion or timing on real hardware. Rehearse the deck the way it will be
presented: both windows open, stepping with the keys, on the machine and screen it will run on.

## Fonts and images

Keep everything inside this folder so the deck runs anywhere without a network. A font the design
contract names is copied into `fonts/` with an `@font-face` rule in `deck.css`, never loaded from a font
service (the fonts check fails on one); images and clips go in
`media/`.
