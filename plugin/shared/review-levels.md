# Review levels

Reviews are quick by default. Two levels, at every stage (Plan, Design, Build), and every review reports
in the format in `report-format.md`. This covers plans, designs and builds, not code changes proposed for
merging (the built-in `/code-review` does that).

| Level | Who and how long | When |
|---|---|---|
| **Quick** (the default) | One fresh reviewer, one read of the work against the plan and the quality bar, aiming for three minutes and stopped at five, with what it didn't get to under Not checked. It reads the pictures and check results Claude already made, spot-checks one result, and never re-renders, re-runs two windows, builds its own tools, measures pixels or reads code to time motion: it judges what a person sees, motion included, from the strips of frames Claude made. At most five findings, only ones that would break the work or embarrass its owner. No verifier | Every gate; any review the user asks for without saying "thorough" |
| **Thorough** (rare) | Up to three fresh reviewers, each from one angle, then a verifier that tests every finding. 15 to 20 minutes | Only when the user chooses it: at the final gate of genuinely massive work (a many-chapter report with its own site, say), offered as a question with Quick recommended, or when they ask for "a thorough review" |

A one-pager, a short deck or a leadership summary gets the quick review. Process scales with the work;
don't bring a thorough review's weight to everyday work.

## The authoring rule

Write and rewrite whole blocks, never single sentences. A block is a paragraph, list, table row, board,
beat or component. Patching one sentence breaks the text around it and leaves nothing checkable on its
own.

## When reviews run

- **At each gate,** a quick review of about three minutes (five at most), run unless the user asks to skip it (Announce, then run).
- **Between gates, none,** unless the user asks. A notice after a Docs edit is answered by the next gate.
- **The user asks:** a quick review, or a thorough one if they say so.

## Announce, then run

- Before any review, say in one plain line what's happening: "A fresh reviewer is taking a quick look at
  the plan. Say skip to skip it." No level names or reviewer labels in the chat; labels like "helper
  agent, effort not pinned" belong in a saved report.
- The user can cancel any review. At a gate, leave out "Say skip to skip it"; if the user asks to skip
  it, say in one line that it takes about three minutes, five at most; if they still ask, skip it and say in one line
  what was skipped.

## Who reviews

- The reviewer is a fresh agent that did not make the work: the project's reviewer agent (written by
  the setup skill) if there is one, otherwise a fresh helper agent, labeled "helper agent, effort not pinned".
- A plan review's reviewer runs on Sonnet; a design or build review's on the session's model.
- If helper agents aren't available at all, review in the main session after rereading only the target,
  labeled "same-session review, not fresh".
- The reviewer doesn't see the conversation, so its brief carries the work (or its rendered frames), the
  plan, the decision log, the look, and the quality bar word for word.
- Run the deliverable's check (listed in its README, or under Checks in `CLAUDE.md`) every time.
- Apart from the no-helper fallback, never review your own work in the same context and call it a review.

## What each stage checks

A quick reviewer reads with these lists in mind and reports only what most matters; a thorough review
works through them.

### Plan
- **Accuracy:** every claim matches its source.
- **Completeness:** every question the plan raises has an answer or an open-question entry.
- **Consistency against the decision log:** contradictions, stale text, leftover "(proposed)" markers,
  counts that don't add up, one concept described two ways. Later log entries supersede earlier ones.

### Design
- **Brief and quality bar:** each unit carries one idea, and its visual says something the unit needs.
- **Ethos and banned defaults** (`ethos.md`, `banned-defaults.md`): clip art, genre looks, readable fake
  text, overlays that float in uninvited, and the rest of the list.
- **Craft, against `craft.md` and the picked direction:** each unit against the six tests (one claim,
  marks that count the real thing, one lit thing, motion that lands within about 6 s, no captions
  narrating it, air), and whether the work reads as designed or as a default. Too much is a finding:
  something to cut, naming the test it fails. Numbers present with no counted picture is a finding
  (test 2), unless the decision log records the user choosing words or a table; with no decision log
  to read, it goes to Questions. Each drawn length is held against its printed number, by eye: a bar,
  column or block drawn shorter than a smaller number, or plainly out of proportion with the marks
  beside it, fails test 2. An opening frame (or any frame) that shows a picture's own line before
  the picture arrives, words over an empty chart, fails test 4. On a summary unit, an accent lit in
  some of the visuals that carry the point and not in others fails test 3.
- **Side by side with the user's references.**
- **Standing rules per piece:** nothing the user ruled out comes back.
- **Designs with no visual layer** (survey instrument, analysis plan, outline): checked against the
  plan's objectives; every question or section earns its place. For a survey or interview instrument,
  also each item: two questions in one, leading wording, overlapping or unbalanced options, a question
  shown to only some people with no planned base, and anything that breaks a promise made to
  respondents (anonymity, length).
- **Motion studies,** judged from their strips of frames (never exempt): each hold lands, the final
  settle is clean (see `ethos.md`, principle 8), the unit's motion ends within about 6 s with nothing
  narrating it (`craft.md`, tests 4 and 5), and the plan's look is kept over the motion tool's own
  defaults.
- Design notes come back before anything is built.

### Build

**Quick:** Claude runs the deliverable's check and renders it the way it will be used (the format's
essential condition: printed and on a phone, two windows for a deck, the exported file for a video) at
the smallest and largest size in scope, and films each unit that moves as a strip of frames with its
total motion time (the check skill's brief.md, Motion strips), before the review. The reviewer reads
those pictures, the strips and the check results, spot-checks one result, compares the pictures with
the approved design, asks the craft questions (Design, above), and reads every changed passage.

**Thorough** (only when chosen): every check, each proved to catch a planted fault; the full size and
state sweep (live resizes, reduced motion, high contrast); playback the way it will really run on real
hardware; a fresh adversarial read of every passage; coverage of earlier findings; the owner's check on
their own device.

Format-specific build checks:
- **Analyses** (a summary, report, chart or table built from data): every number traces to a script or
  source file, never typed by hand; every percentage carries its base; a question asked of only some
  people is reported on that group; open-text themes are counted by person, not by mention; test rows
  and duplicates are out of every count; claims in notes are checked against the data, not repeated.
- **Video:** the exported video file (MP4) matches the live film frame by frame where it matters (effects
  can flatten in export), and every comment on a frame or time range is resolved by the user. An open
  comment at a gate is blocking.
- **Dashboards:** exports are fresh (a check fails when stale), hold totals and summaries only (never one
  row per person), and no number on the page goes beyond what its data backs.

## Optional skills

Call these when installed; otherwise run the same check with a fresh helper agent:
- `design:accessibility-review` at milestones
- `data:validate-data` for analyses
- `/code-review` for the code inside a build

The `data:` and `design:` skills come from Anthropic's optional `data` and `design` plugins, in the `anthropics/knowledge-work-plugins` marketplace.
