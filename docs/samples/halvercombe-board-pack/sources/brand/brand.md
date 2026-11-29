# Halvercombe Libraries brand guide

*Version 1.1 · October 2026 · Halvercombe Libraries Trust. Follow this guide for anything made for or about the Trust: board slides, reports, one-pagers, dashboards, posters, web pages.*

| File | What it is |
|---|---|
| `brand.md` | This guide |
| `tokens.css` | Every colour, font, size, space and motion value as CSS custom properties (`--hl-…`), with a light **Paper** theme and a dark **Night** theme |
| `halvercombe-logo-primary.svg` | Main logo: the shelf mark beside the two-line wordmark. For light backgrounds |
| `halvercombe-logo-reversed.svg` | The same for dark backgrounds (Night, photos) |
| `halvercombe-logo-mono.svg` | One colour, follows the text colour (`currentColor`); the lit spine is drawn hollow |
| `halvercombe-logo-stacked.svg` | Mark above the wordmark, for square and narrow spaces |
| `halvercombe-mark.svg` | The shelf mark alone |
| `halvercombe-mark-small.svg` | The small mark: five spines on a Night tile, drawn on a 16px pixel grid (favicon, app icon, avatar) |
| `branches/halvercombe-logo-<branch>.svg` | Eight branch logos, each lighting its own spine |
| `brand-specimen.html` | One page showing all of it |

---

## 1. The idea: the valley shelf

Halvercombe is one valley with eight libraries along its river, from the fells at Hobfell to the estuary at Saltry. **The mark is a shelf of eight books, one for each branch, standing in valley order.** Their heights follow the land as the river falls, from the fells to the sea. A band runs through every spine: the river that joins them, and the band on a book's spine. **One book is lit:** a lamp on in the valley, a library open.

It says three things at once. We are **one network** (one shelf, one river), **of this place** (this valley, in this order) and **open** (the light's on). It is about books without a cartoon book, and about place without a postcard.

The shelf is also a **system**:

- **Each branch has a spine,** in valley order: 1 Hobfell, 2 Tannersby, 3 Hollinsgate, 4 Lindmere, 5 Corrow Bridge Central, 6 Wendlecote, 7 Oxlade Green, 8 Saltry. A branch's own materials use its branch logo, which lights its spine. The master logo lights spine 5, where the river is bridged; it stands for the whole Trust.
- **Spines are the graphic language.** Bars in charts, dividers, progress and tiles are spines: upright, flat-topped, square-shouldered, with a 2px gap between them.
- **The light is the emphasis.** Lamplight marks the one thing to look at: one bar, one number, one row. One lit thing per view (the logo doesn't count).

## 2. Voice

**Plain, warm, local, straight.** We sound like the best person at the counter: knows the answer, says it simply, means it.

| We are | We're not |
|---|---|
| Plain: short sentences, everyday words | Jargon, acronyms, "stakeholders", "footfall journey" |
| Warm: we like our members and our places | Gushing, exclamation marks, "exciting journey" |
| Local: real branch names, real places | Generic "communities", "the service" |
| Straight: the hard thing, said kindly, with the number | Spin, burying bad news, rounding to flatter |

Words: **members** (not customers or users), **branches** (not sites or outlets), **visits**, **loans**, **young people** (not youth or kids, in print). British spelling.

**Numbers and dates:** numerals always. Headline numbers rounded and marked ("about 12,000"); money and people counted exactly. Money as £36,000, or £36k in charts. Percentages as whole numbers, with one decimal place under 10%. A true minus sign (−4%), en dash for ranges (9–5, 2026–27), times as 9am and 5.30pm, dates as 25 October 2026 (Mon 9 Nov in tables).

## 3. Colour

| Name | Hex | Role |
|---|---|---|
| **River** | `#14504E` | Primary. Logo, headings, links, key UI, the focus in charts. 8.2:1 on Paper |
| **River Night** | `#0C3536` | Dark surface: evening slides, the small-mark tile |
| **Lamplight** | `#EFA62F` | Signature accent: the lit spine, the one highlight. A shape colour on Paper (never text there). On Night it can be text (6.4:1). Ink on Lamplight is 8.1:1 |
| **Paper** | `#F6F2E9` | Default screen background: warm, not white |
| **Linen** | `#ECE5D6` | Panels, table stripes, quiet blocks |
| **Ink** | `#17201F` | Body text (14.9:1 on Paper). Secondary `#4B5654`; captions `#5C6563` (5.4:1 on Paper, 4.8:1 on Linen) |
| **Heather** | `#7A4D78` | Secondary: the uplands. Sections, illustration, "below" in diverging data |
| **Bracken** | `#A9502C` | Secondary: autumn hillsides. Sections, illustration |

**Proportions:** mostly Paper and Ink, River for structure, Lamplight as a single point of light. More than about 5% Lamplight on a page and the idea is lost. Heather and Bracken section long documents; never both on one page.

**Print:** white stock stands in for Paper; never flood a page with Paper. Starting CMYK values (proof before a print run): River 88/45/58/40, River Night 90/55/60/65, Lamplight 4/37/88/0, Ink 75/60/62/75, Heather 55/78/30/15, Bracken 20/75/95/10.

### Colour in charts

- **Focus and context** is the house style: everything in `--hl-context` (warm grey), the point in River (`--hl-accent`), at most one mark in Lamplight (`--hl-highlight-mark` on Paper). It's the logo's idea applied to data.
- **Several series** use the validated palette `--hl-series-1…6`, in order: river (light), lamplight (deep), estuary blue, bracken, heather, moss. Checked for colour-blind readers on Paper and on Night. Slots 1–3 are safe in any combination (scatter, maps). From four series up, label lines directly, and never put series 4 (bracken) next to series 6 (moss).
- **Sequential** uses the river ramp `--hl-seq-100…800`; ranked or discrete steps use 400–800 only.
- **Diverging** runs heather ↔ neutral ↔ river.
- **Status** colours (`--hl-status-…`) mean good / warning / serious / critical, always with an icon and a word. Lamplight is never a status.
- Chart text is Ink, never the series colour. Bars and stacked segments have a 2px gap (`--hl-spine-gap`).
- Every chart has a plain-words title that states the finding, a source line, and a table version for anyone who needs it.

## 4. Type

| Use | Typeface | Notes |
|---|---|---|
| Headings, titles, pull quotes | **Literata** (Google Fonts), 600; 400 italic for quotes | A serif made for reading on screens: bookish, sturdy, warm. Tight (−0.01em), sentence case |
| **Every number 22px and larger**: stats, KPIs, hero numbers | **Literata** 600, `font-variant-numeric: lining-nums tabular-nums` | Atkinson's zero is slashed and looks like code at large sizes |
| Body, UI, tables, labels, chart axes | **Atkinson Hyperlegible Next** (Google Fonts), 400 and 700 | Designed so letters can't be confused (Il1, O0). Chosen because many of our members are over 65 |
| Labels and eyebrows | Atkinson Hyperlegible Next 700, uppercase, +0.14em, 14px | |
| Numbers in tables and axes (under 22px) | Atkinson Hyperlegible Next, `tabular-nums` | Figures line up; the slashed zero helps at small sizes |

**Screen scale** (18px base, ratio 1.25): 14 · 16 · **18 body** · 22 · 28 · 35 · 44 · 55 · 76. Nothing under 14px. Body line height 1.55, headings 1.2, measure about 66 characters. No leading zeros in section numbers ("1 · Idea", not "01").

**Print scale:** body 11.5pt on 16pt, minimum 9pt, H3 13pt, H2 18pt, title 28pt.

**Fallbacks and installing:** fallbacks are Georgia (Literata) and Segoe UI, then Arial (Atkinson). For office apps, install the static fonts from the Google Fonts download: Literata SemiBold for headings, Atkinson Hyperlegible Next Regular and Bold for text. For anything opened on office PCs (the dashboard), save the font files next to the page rather than relying on Google Fonts, which office networks often block. Both fonts are under the SIL Open Font License.

## 5. Logo

**Versions:** primary is the default; stacked where the space is square; reversed on dark; mono for one-ink print; the small mark when the logo would be under 160px wide.

**Size and space:** primary at least 160px / 40mm wide (where "Libraries" stays readable); stacked at least 96px / 24mm. Clear space on every side: two spine widths (about a quarter of the mark's height).

**Branch logos** (`branches/`): the branch's spine lit, a thin rule, the branch name at the size of "Libraries". Use them for one branch's posters, signs and dashboard view. Trust-wide work uses the master.

**Exceptions, on purpose:** the small mark has five spines on a pixel grid and is always the master (never branch-lit). The mono logo draws the lit spine hollow. The logo is exempt from "one lit thing per view".

**Don't:** recolour individual spines, light more than one, change the heights, widths or band, add shadows or gradients, rotate or squeeze it, set the wordmark in another font, or put it on a busy photo without a Night panel behind it.

## 6. Layout

- **Paper, not white, on screen.** Generous margins; a 12-column grid, max width 72rem.
- **Lead with the point.** Headings say the finding ("E-book loans rose every month"), not the topic ("Digital").
- **One idea per slide or panel,** one lit thing per view.
- **Thin rules (1px `#D3C9B5`) and space separate content,** not boxes and shadows. Cards only for genuinely separate objects.
- **Big numbers** in Literata with a plain-words label, never a number alone.
- **Missing data is shown as missing** (a gap or hatched spine labelled "no data"), never as zero.

## 7. Imagery and motion

- **The spine field** is the main graphic: rows of spines, often real data, with one lit. For covers, section openers and quiet backgrounds.
- **The river line:** the band through the mark, used as a thin horizontal rule in footers and dividers.
- **Photography,** if used: real branches, documentary, natural light, ideally dusk with windows lit. Real members only with consent; **no photographs of young people.** No stock photos of smiling people, clip-art books, owls or lightbulbs.
- **Motion is "pages settling":** spines rise from the baseline one after another (60ms stagger, 420ms, `--hl-ease-settle`), a number counts up once, then stillness. Nothing bounces, loops or flashes. The resting state must be complete without animation (screenshots, print, `prefers-reduced-motion`).

## 8. Recipes

**Board slides**
- Canvas 1920×1080, margins 96px.
- Theme: **Night** for evening meetings and dim rooms; **Paper** for daylit rooms.
- Type: title Literata 56–64px; body and labels at least 28px; chart labels at least 24px; one hero number per slide in Literata at 120–160px.
- Logo: reversed (or primary on Paper), 200px wide, bottom-left. A slide number bottom-right.
- Charts are focus and context with direct labels. Motion as in section 7, once per slide.

**Report (screen and A4)**
- Paper on screen, white stock in print.
- Cover: spine field and the primary logo.
- Every chart has a finding title, a source line and an appendix table.
- Use the print scale for A4. Quotes from members in Literata italic, anonymised.

**One-pager (A4, print)**
- Margins 15–20mm. Primary logo 40mm wide, top-left.
- Title 26–30pt Literata; body 10.5–11.5pt; at most three numbers, each in Literata with a label. One small chart at most.
- Partner logos sit bottom-right after "With support from", at the height of our mark, separated by a 1px rule.
- Fits on one side; prints well in greyscale.

**Dashboard (internal, office PCs)**
- Paper theme, designed for 1366×768; UI text 16px.
- Fonts saved locally; no count-up animations (the numbers refresh).
- **KPI tile:** eyebrow label, Literata number (36–44px), and a comparison line with an arrow and a word ("up 4% on last year").
- Branch filter in one row above the charts; the branch logo when one branch is selected.
- "Data to week ending … · updated …" always visible. Missing weeks shown as missing. A table view for every chart.

## 9. Accessibility (not optional)

- Text contrast at least 4.5:1 (AA); large text and chart marks at least 3:1. The tokens pass on Paper and Night, except Lamplight as text on Paper and the context grey, which is deliberately recessive (2.9:1) and so always carries labels.
- Never colour alone: direct labels, icons and words with status, a table behind every chart.
- 18px body (11.5pt print), 14px (9pt) minimum, visible focus (River outline, Lamplight halo), headings in order, alt text that says what a chart shows.

## 10. Do and don't

| Do | Don't |
|---|---|
| One lit thing per view | Lamplight scattered across a page |
| River headings, Ink body, Paper ground | Pure white screens, pure black text |
| Spines with 2px gaps, grey context, one River focus | Rainbow charts, 3D, gradients, dual axes |
| Big numbers in Literata | Big numbers with slashed zeros |
| Real branch names and real numbers | "Our community hubs" |
| Literata and Atkinson only | A third typeface |
| Calm motion that settles, complete without it | Bouncing, spinning, loops |

---

*Checked in October 2026 against published library and public-sector identities. The nearest found, a US city library's 250th-anniversary mark of a few stacked books against a skyline, differs in form, count and colour. Bars of varying height are common in generic logo templates; what makes this mark ours is the river band, the varied spine widths, the single lit spine and the branch system.*
