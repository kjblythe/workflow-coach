# Lamelle brand guide

*v3.0 · September 2026 · Brand & Design Systems. Use this for anything made by or about Lamelle: product UI, decks, docs, reports, dashboards, the site, events. Questions go to #design-systems.*

| File | What it is |
|---|---|
| `brand.md` | This guide |
| `tokens.css` | Every colour, font, size, space, depth and motion value as CSS custom properties (`--lm-…`), with the **Brightfield** (light) and **Darkfield** (dark) themes |
| `lamelle-logo-primary.svg` | The logo: glass mark and wordmark, for Porcelain, white and other light grounds |
| `lamelle-logo-reversed.svg` | The same for Darkfield and dark imagery |
| `lamelle-logo-mono.svg` | One colour (`currentColor`): solid plates with cut gaps, the beam entering and leaving. Print, embossing, partner pages, anything flat |
| `lamelle-mark.svg` | The glass mark alone (light grounds) |
| `lamelle-mark-small.svg` | The small mark on a Wine tile, drawn on a 32px grid. App icon, avatar, anything 24–48px |
| `lamelle-favicon-16.svg` | The small mark redrawn on a 16px grid. Favicons and browser tabs only |
| `brand-specimen.html` | One page that shows all of it working |

---

## 1. The idea: layers into light

A *lamella* is a thin plate, the kind of slice you put under a microscope. Our customers work in layers: a support ticket, a sales note, an interview, a usage chart, a survey answer. Each one alone is murky. Lined up in register, you can see straight through them to what matters.

**The mark is three glass plates and a beam of light.** The beam enters faint on the left, gets brighter as it passes through each plate, and leaves as one lit point on the right: the read. Evidence in layers, one clear signal out. That is the product, and it is the brand.

Everything in the system is built from three tools:

| Tool | What it is | Where you see it |
|---|---|---|
| **Plates** | Thin, flat, slightly translucent surfaces, stacked in depth | Cards and panels are plates. A view is built as layers, not boxes inside boxes |
| **The measuring grid** | A precise, visible grid, like a cutting mat or a microscope slide's graticule | Covers, title slides, empty states, chart backgrounds, the alignment of everything |
| **The light** | The beam and the lit point: Ruby on Brightfield, white with a Ruby glow on Darkfield | The one value, line or sentence that matters on a view |

**Depth is the hierarchy.** On any view, the one thing that matters sits on the front plate: backlit, raised, sharpest. Everything else sits further back: flatter, quieter, in Mist. A view has one front plate. If two things are equally important, make two views.

## 2. Voice

**Clear, exact, generous, unhyped.** We sound like the best product lead you have worked with: says what the evidence shows, says how sure we are, credits the people who did the work, never oversells.

| We are | We're not |
|---|---|
| Clear: short sentences, the point first | Buzzwords: "unlock", "supercharge", "seamless", "game-changing", "10x" |
| Exact: real numbers, with the denominator | "Massive growth", a percentage with no base, a chart with no source |
| Generous: we credit customers and colleagues by name internally | "I" decks; taking credit for a team's work |
| Unhyped about AI: we say what it does and where it gets things wrong | Sparkles, magic wands, "AI-powered" as a selling point, robots, brains |

**Words:** *customers* (companies), *people* or *users* (the humans in them), *workspace*, *evidence*, *source*, *brief*. Features are named for what they do (Synthesis, Inbox, Briefs), never "Lamelle AI". Say *beta*, not "early access program". US English.

**Numbers:** numerals always. Say what a percentage is a percentage *of* the first time it appears ("17% of inbox items were still untriaged after 7 days"). Round headline numbers and say so ("about 2,700 customers"); be exact with money and with anything someone will check. Money as $32 or $1.2M; per-seat prices as "$32 per seat per month". Dates as Oct 26, 2026 in prose, Oct 26 in tables. A true minus sign (−4%) and an en dash for ranges (Weeks 1–10).

## 3. Colour

| Name | Hex | Token | Role |
|---|---|---|---|
| **Porcelain** | `#EEF0F4` | `--lm-porcelain` | The Brightfield ground: cool and backlit. Pages are Porcelain, not white |
| **Plate** | `#FFFFFF` | `--lm-plate` | Raised surfaces. The front plate is backlit: `#FFFFFF` → `#FFF7F8` with a Rosé top edge |
| **Plate Sunk** | `#E4E7EE` | `--lm-plate-sunk` | Wells, inputs, table header bands |
| **Hairline** | `#D3D8E2` | `--lm-hairline` | 1px rules and borders |
| **Graphite** | `#1B1E25` | `--lm-graphite` | Ink, 14.6:1 on Porcelain. Secondary `#4A4F5C` (7.2:1); captions `#5E6370` (5.3:1, and 4.9:1 on Plate Sunk) |
| **Garnet** | `#8C1237` | `--lm-garnet` | Primary brand colour: links, active UI, the glass of the mark on light grounds. 8.2:1 on Porcelain |
| **Ruby** | `#C8234C` | `--lm-ruby` | **The light on Brightfield:** the focus mark in a chart, the beam's exit, the point. 4.8:1 on Porcelain, so a short label in Ruby passes AA |
| **Ruby Lit** | `#D63A5E` | `--lm-ruby-lit` | The glass of the mark on dark grounds, and the focus series on Darkfield. Never text |
| **Rosé** | `#FFB1B9` | `--lm-rose` | The beam and the glow; links on Darkfield (9.3:1 on Wine) |
| **Blush** | `#F7E9EB` | `--lm-blush` | Halo tint: selection, the focus row in a table, focus fills |
| **Wine** | `#3A1428` | `--lm-wine` | The Darkfield ground: a deep wine you can see is a colour (Lab L 13), washed toward Wine Deep `#6B1236`. Plates on it are Wine Plate `#4A1D35` |
| **Mist** | `#B9BDC6` | `--lm-mist` | Context in charts. 1.9:1 on Plate, so it is always labelled |
| **Steel** | `#5C6B85` | `--lm-steel` | Cool counterweight: diagrams, illustration, magnitude in dashboards |

**Proportions:** on Brightfield, about 80% Porcelain and Plate, 15% Graphite, the rest Garnet, with the light as a point. On Darkfield, Wine with Porcelain text and the light. If more than about 3% of a view is Ruby, the light is lost.

**Not this:** no black ground with a single neon accent (Wine is a colour, and the Darkfield light is white); no purple-to-blue gradient; no rainbow "AI" gradients. The only gradients we use are *light in glass*: Garnet into deeper Garnet inside a plate, the Darkfield wash, the beam, the glow and the front plate's backlight. Each runs from one hue to itself.

**Print:** white stock stands in for Porcelain. Starting values, proof before a run: Garnet CMYK 20/100/60/30 (ask the print vendor for the nearest spot colour), Ruby 10/95/65/0, Graphite 75/65/55/70, Wine 50/95/50/60. Memos and anything printed in greyscale use the mono logo.

### Colour in charts

- **Focus and context is the house style.** Everything in Mist (or `--lm-context-strong` `#7F8491` for lines that must be seen); the point in `--lm-signal` (Ruby on Brightfield, white on Darkfield); optionally one comparison in Graphite. That is it.
- **Several series,** when they are genuinely needed: `--lm-series-1…6` in order (ruby, cobalt, bronze, dusk, moss, orchid). The order is the colour-blind safety mechanism; never re-order or skip. Validated with the CVD checker (OKLab ΔE×100 under simulated protan and deutan vision): worst neighbouring pair 9.6 on Brightfield, 8.6 on Darkfield; slots 1–3 pass for every pair, so scatters and maps use slots 1–3 only.
- **When status chips share the view,** charts use slots 1, 2 and 4: bronze sits close to Watch and moss close to On track.
- **Sequential:** the **Steel** ramp for dashboards and anything with a status nearby; the **Garnet** ramp only for decks and covers, where nobody reads it as "worse". **Diverging:** cobalt ↔ neutral ↔ bronze. The light never stands for a direction.
- **Status** has reserved colours and always an icon and a word: ✓ On track (`--lm-status-good`), ▲ Watch (`--lm-status-watch`), ■ Off track (a solid Graphite chip on Brightfield, an outline chip on Darkfield). **Ruby is the light, not an alarm.** We never use red for bad, so nobody wonders whether the focus is a warning.
- **On Darkfield** charts use the Darkfield series steps, context `#7A6070`, gridlines at 10% white, axis text `#B3A4AC`, and the focus in white with the Ruby glow. Each Darkfield token is in `tokens.css`; never reuse a Brightfield hex on Wine.
- Chart text is always a text colour (Graphite, a caption grey, or the Darkfield equivalents), never a series colour, and never smaller than 13px *as rendered*. Size SVG text in pixels after scaling, not in viewBox units.
- Partial and missing periods are hatched (`--lm-hatch`: 2px lines every 6px at 45°) and labelled "partial week" or "no data". Never drawn as a drop to zero.

## 4. Type

| Use | Typeface | Setting |
|---|---|---|
| Headings, display, big numbers | **Instrument Sans** 600 | SemiCondensed (`font-stretch: 87.5%`), tracking −0.02em, leading 1.08. Sentence case |
| Body, UI, tables | **Instrument Sans** 400 and 500 | Normal width, 16px, leading 1.55, measure about 68 characters |
| Labels, eyebrows, axis ticks, IDs, source lines, code | **Azeret Mono** 500 | 13px minimum, uppercase, +0.08em |
| Every number in a table, axis, KPI or stat | Instrument Sans, `font-variant-numeric: tabular-nums` | Numbers line up. Big numbers are SemiCondensed 600 |

Two typefaces, both Google Fonts, both under the SIL Open Font License. For slide and office apps, install the static instances: Instrument Sans SemiCondensed SemiBold for headings, Instrument Sans Regular and Medium for text, Azeret Mono Medium for labels. **Scale** (16px base, ratio 1.25): 13 · 14 · **16** · 20 · 25 · 31 · 39 · 49 · 61 · 76 · 96. Nothing under 13px.

**Mono is for what a machine would say:** labels, IDs, axis ticks, timestamps, units, source lines, coordinates on the grid. Never sentences.

**Fallbacks:** Helvetica Neue then Arial for Instrument Sans; SF Mono, Menlo or Consolas for Azeret Mono. Files that leave the building (PDF, offline HTML) embed or bundle the fonts.

## 5. Logo

**The mark:** three plates of glass at the plate angle (they rise 8 units over 18), each overlapping the next; a beam running *under* the glass that brightens at every plate; the lit point where it leaves. **The wordmark:** "lamelle" in lower case, Instrument Sans 600 SemiCondensed, drawn as outlines, with the tops of its three l's cut at the plate angle. Never retype it.

| Version | Ground | Colours |
|---|---|---|
| Primary | Porcelain, white, light imagery | Garnet glass, Rosé beam, a Ruby point with a white core, Graphite wordmark |
| Reversed | Wine, dark imagery | Ruby Lit glass, Rosé edges (`#FFC9CF`), a white point in a Rosé glow, `#F3F1F4` wordmark |
| Mono | Anything flat, one ink | `currentColor`. Solid plates with cut gaps; the beam enters as two dashes and leaves the front plate to the point |
| Small mark (32 grid) and favicon (16 grid) | Always on its own Wine tile | Three Rosé plates at 42%, 68% and 100%, a white point |

**Size and space:** primary at least 160px / 40mm wide. The glass mark alone at least 48px; below that, the small mark; at 16px, the favicon. Clear space on every side: a quarter of the mark's height (16 units of its 64).

**Don't:** recolour the plates, add a fourth plate to the logo or a second point, flip the direction of the light (it always leaves on the right), add drop shadows, put the glass mark on busy imagery (use mono or a plate behind it), animate the wordmark, or pair the mark with sparkles. The *stack graphic* (section 7) may use 3–6 plates; the logo always has 3.

## 6. Layout, grid and depth

- **The measuring grid.** Everything sits on an 8px unit and a 12-column grid (24px gutters, max width 1280px). On covers, title slides and empty states, show it: 24px cells in `--lm-grid-line`, a + tick every four cells in `--lm-grid-tick`, optional mono coordinates in the margin. It says "measured". Never behind body text.
- **Four planes.** *Back* (`--lm-depth-0`, flat, hairline only: context). *Plate* (`--lm-depth-1`: the standard card). *Front plate* (`--lm-depth-2` with the backlit fill and the glow behind it: the one thing). *Overlay* (`--lm-depth-3`: menus, tooltips, dialogs). Shadows are tinted wine and fall from above, in both themes.
- **Plates have a lit top edge** (1px inner highlight) and 10px corners. They are thin: no thick borders, no heavy fills.
- **Headlines carry the finding** ("Triage time fell every month"), not the topic ("Inbox").
- **KPI numbers are Graphite** (Darkfield: `#F3F1F4`). The front plate and the glow carry the emphasis; Ruby belongs to chart marks and the point.
- **Tables:** header row in mono caps on Plate Sunk; 1px Hairline between rows, no vertical rules, no zebra stripes; numbers right-aligned and tabular; the one row that matters gets `--lm-row-focus` and 600 weight.

## 7. Light, imagery and motion

- **The stack** is our main graphic: 3–6 large plates on the grid, often carrying real data (each plate a source, a week, a segment), with the beam passing through and leaving as the point. On Darkfield it glows; on Brightfield the plates are Garnet glass on Porcelain, the beam is Ruby and the point is Ruby with a white core. For covers, section openers and hero moments.
- **The glow** (`--lm-glow-signal`) sits behind the front plate only. It is a light source, not decoration: one per view.
- **Product screenshots** sit on a plate at 100% or 50% scale, never tilted in fake 3D. Crop to the part that proves the point.
- **Photography:** real customers in their real workplaces, with permission, in natural light. No stock photos of people pointing at screens, no glowing brains, robots or circuit boards.
- **Motion: into register.** Plates arrive from a small offset up and to the left and settle (520ms, `--lm-ease-register`, 50ms stagger); the beam crosses once (900ms); a number may count up once. Then nothing moves. Every frame we would screenshot, print or show with reduced motion is the settled frame.

## 8. Recipes

**Decks**
- 1920×1080, 96px margins, on the 12-column grid.
- **Darkfield** for keynotes, exec reviews and anything projected; **Brightfield** for working sessions and anything read on a laptop.
- Title 76px SemiCondensed; body at least 28px; chart labels at least 22px; one hero number per slide at 96–160px.
- A headline on every slide that states the finding. One idea and one front plate per slide.
- Reversed (or primary) logo 200px wide, top-left on the title slide only; the small mark at 32px bottom-left on the rest; slide number in mono bottom-right.
- Speaker notes carry the detail; the slide carries the point.

**Reports and research write-ups (screen first)**
- Brightfield, a 720px reading column; charts may break out to 1040px.
- A cover with the stack on the grid (Brightfield stack). Then a summary plate (the front plate): the recommendation, the three findings that carry it, and how sure we are.
- Every chart: a finding headline, a source line in mono caps ("SOURCE: INBOX EXPORT, JUN 30 · ALL WORKSPACES"), and a table behind it.
- Quotes from customers at 20px Instrument Sans 500, curly quotes, with a Garnet rule on the left; attributed by role and company size, never by name outside the company.
- Mark each finding *strong*, *moderate* or *early signal* and say why.

**Memos (one page)**
- US Letter, 0.75in margins, prints well in greyscale. **Mono logo** 40mm, top-left; mono metadata top-right (To, From, Date, Decision needed by).
- The decision and the recommendation in the first three lines. At most three numbers, on one front plate drawn in print as a 0.5pt Graphite hairline box. At most one small chart.
- Options as a table with the same columns for each. Risks and what we'd watch, last.

**Dashboards**
- **Brightfield only.** Designed at 1440×900, works at 1280. UI text 14–16px; numbers tabular.
- A filter row above the charts, one row only. "Data through … · refreshed …" always visible top-right in mono.
- **KPI tile:** mono eyebrow; the number in Graphite, Instrument Sans 600 SemiCondensed (40–49px); a comparison line with an arrow and words ("▲ 5 pts above the 12% ceiling"); a status chip if it has a target. One tile may be the front plate; the rest are plates.
- Focus-and-context charts; Steel for magnitude; partial periods hatched and labelled; a table view for every chart. No count-up animations (the numbers refresh).

## 9. Accessibility

- Text at least 4.5:1 (AA); large text and chart marks at least 3:1. Every text token passes on its own theme's ground and plates. Mist (1.9:1) and Darkfield context (2.9:1) are deliberately recessive and never carry meaning without a label.
- Never colour alone: direct labels, status icons with words, a table behind every chart.
- Visible focus: a 2px Garnet ring with a Blush halo (Rosé on Darkfield).
- 16px body minimum on screen, 13px for anything at all, as rendered. Headings in order. Alt text that says what the chart shows, not what it is.
- Motion respects `prefers-reduced-motion`; nothing flashes.

## 10. Do and don't

| Do | Don't |
|---|---|
| One front plate per view, with the light on the one thing | Ruby as a fill, a background or a second highlight; Ruby KPI numbers |
| Cool Porcelain ground, Graphite ink, Garnet glass | Pure white pages; black grounds with a neon accent |
| Light in glass: one hue into itself | Purple-to-blue or rainbow gradients |
| Plates with a lit edge and a wine-tinted shadow | Grey drop shadows, thick borders, boxes inside boxes |
| The measuring grid on covers and empty states | Grid lines behind body text |
| Focus and context, with the denominator stated | Rainbow charts, 3D, dual axes, a percentage with no base |
| Mono for labels, IDs and ticks | Sentences in mono |
| Features named for what they do | Sparkles, wands, brains, "AI-powered" |
| Plates that settle into register once | Loops, floating, pulsing, parallax for its own sake |

---

*v3.0 changes (Sep 2026): the light theme moved to a cool, backlit Porcelain and the themes were renamed Brightfield and Darkfield; Darkfield moved from near-black to Wine and its light became white; the beam now runs under the glass; the l's in the wordmark are cut at the plate angle; the small mark became three Rosé plates, with a separate 16px favicon; diverging moved to cobalt ↔ bronze and dashboards moved to the Steel ramp; Watch, moss and context-strong were re-stepped after a contrast and colour-blind pass; status "Off track" is a Graphite chip so that Ruby is never read as an alarm. Checked in August and September 2026 against the identities of the main product, research and analytics tools in our category; the dark-theme accent was moved away from one competitor's pink. Layered-pane icons are common in software; what makes the mark ours is the plate angle, the overlap, the beam brightening through the glass and the point of light leaving on the right.*
