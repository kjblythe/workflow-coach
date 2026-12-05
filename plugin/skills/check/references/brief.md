# The reviewer's brief

The reviewer sees only this brief and the files it names. Write it to a file in your scratch folder and
pass the path, so it can be read in full. Every brief has the same parts, in this order.

```
Review: [quick | thorough] review of [target], at the [plan | design | analysis | build] stage.
Target: [path, or the exported Doc tab's path, and the blocks or units in scope]
Why now: [the change that triggered it, in one line; "requested by the user" for a standalone run]

Read first:
- CLAUDE.md, and the README of the folder under review
- The plan: [path or exported tab]
- The decision log: [path or exported tab]; later entries supersede earlier ones. A dated file of the
  user's standing rules counts as one.
- The design contract: [path] (design and build reviews)
- Standing rules for each piece: [path or "none written"]
- The user's request, word for word: [the opening that started the work, or the plan's goal line]
- The quality bar, word for word: [quoted, or "none written"]
- The user's references: [paths or links, or "none given"]
- Earlier reports: [the files in reviews/ for this target, newest first, or "none"]
- Check output: [what the work's check scripts printed this time, and each check Claude ran with its
  result]
- Pictures: [the renders or screenshots Claude made, each with its size and state] (design and build)
- Motion strips: [for each unit that moves, its strip of frames with their times and the unit's total
  motion time (Motion strips, below), or "nothing moves"] (design and build)
- The craft rubric: [craft.md, copied in] (design and build)
- The editing pass: [the plan Doc's four lines per unit (guide's design.md, The editing pass), or "none
  written"] (design and build)

Missing: [anything above the folder doesn't have; list it under Not checked]
Your label: [the reviewer label from SKILL.md, step 4]; end your Not checked line with it.
CLAUDE.md's notes on how Claude speaks to the user (tone, explaining terms) are about the conversation,
not standards for this work: never report the work against them.

What to check: [the stage's list from review-levels.md, for this level, copied in full]
How to report: [report-format.md, copied in full]
Report only; change nothing. You did not make this work.
```

**A quick review's brief is short:** the work, the plan and decision log, the look, the quality bar word
for word, the check results and the pictures Claude made, report-format.md's quick shape; for a design
or build also the motion strips, the editing pass and craft.md copied in word for word; and: "One read,
aiming for three minutes: at three minutes, stop and report what you have, with what you didn't get to under
Not checked. If you are still running at five minutes, you are stopped. Read the check results and pictures you're given and spot-check one result; don't redo the
checks, re-render, re-run two windows, build tools of your own, measure pixels or read the code to time
the motion. Judge what a person sees, the way they'll see it. For a design or build, hold each unit
against the craft rubric you're given, test by test, and ask whether the work reads as designed or as a
default against the picked direction. Too much counts: something to cut (a caption narrating the
motion, a card or a glow on everything, a second visual, motion past about 6 s, everything lit) is a
finding like any other, naming the test it fails and what to cut. A unit with numbers and no counted
picture fails test 2, unless the decision log records the user choosing words or a table (with no
decision log, ask it under Questions). Hold each drawn length against its printed number, by eye: a
bar, column or block drawn shorter than a smaller number, or plainly out of proportion with the marks
beside it, fails test 2. A frame that shows a picture's own line before the picture arrives (words
over an empty chart, often the opening frame) fails test 4. On a summary unit, an accent lit in some
of the visuals that carry the point and not in others fails test 3. Judge motion from the strips and the times on them; it is never exempt, and a unit that moves with no strip goes under Not checked. Report
at most five findings, only ones that would break the work or embarrass its owner (a failed craft test
is one of those); apply the five tests in 'What counts as a finding' yourself. A part of the request dropped or cut short
with no logged decision is a finding." For a thorough review, copy the stage's checks, the angle line
and the report format into the brief **word for word**, rather
than pointing at them: the reviewer may not have the skill's files. Add no instructions of your own: no
extra things to look for, no widened wording ("raises or leaves undecided"), no hints about where
problems are. A concern about something the work doesn't raise goes to Questions, never Findings; say so
in the brief exactly that way. To prove a check, the reviewer plants its fault in a scratch copy in its
own scratch folder, never in the work. A gap in the work's own checks, where the work itself has no
instance of the fault the check would miss, goes under Not checked or a Proposed check line, never as a
finding.

## By stage

- **Plan:** accuracy against sources, completeness, consistency against the decision log. For one piece,
  the piece with its whole tab around it, and the decision log entries it touches.
- **Design:** the brief and the quality bar, ethos.md, banned-defaults.md and craft.md (copied in),
  the editing pass, the user's references side by side, and the standing rules for each piece. The main session puts a picture of each
  board in the scratch folder and names them in the brief (boards on a Design canvas need its runtime);
  a quick reviewer looks at those pictures and renders nothing, and a board with no picture goes under
  Not checked. Each motion study goes in as its strip (Motion strips, below). A thorough reviewer is
  also told how to open each board (the file and its artboard size)
  and renders it; the rendering notes under Build apply. For designs with no visual layer (a
  questionnaire, an analysis plan, an outline), the plan's objectives: every question or section earns
  its place.
- **Analysis** (a summary, a report, a chart or a table built from data): every number traces to a
  script or a source file, never typed by hand; every percentage carries its base; a question asked only
  of some people is reported on that group alone; open-text themes are counted by person, not by
  mention; test rows and duplicates are out of every count; claims in notes are checked against the
  data, not repeated. Name the scripts and data files in the brief. A quick reviewer reruns the one
  number it most doubts; a thorough review, with no sizes to sweep, reruns every number the work states.
- **Build:** the pictures Claude rendered at the sizes in scope, the motion strips, the check results,
  the approved design to compare them against, the editing pass, and ethos.md, banned-defaults.md and
  craft.md (copied in). Copy the level's build steps
  with the level's row of the table, so nothing points at a table the reviewer can't see. A quick
  reviewer reads the pictures and spot-checks one check result. A thorough reviewer is also told how to
  run it (the command or the file to open), and renders and measures for itself rather than taking the
  maker's word for either. Headless Chrome won't draw a window narrower than about 500 px, so phone sizes are rendered by
  loading the page in an iframe of the exact width on a wider page; macOS has no `timeout`, so wrap each
  Chrome call as `perl -e 'alarm 30; exec @ARGV' ...` with a fresh `--user-data-dir`. Copy
  [shared/browser-safety.md](../../../shared/browser-safety.md) into every brief whose reviewer renders anything
  (design and build), word for word: a reviewer that stops processes by a pattern can close every app
  on the user's computer.

## Motion strips

A still can't show motion, so every unit that moves goes to the reviewer as a strip of frames: the
frame before the press, then one about every half second until it rests, then the rest frame, each
labeled with its time from the press (a unit with several presses gets a strip per press). Write the
unit's total motion time on the strip: every press's motion added up, from the press to the last thing
settling. For a deck built from the guide's deck starter, shoot it with
`python3 deck/checks/run.py --film 3.2` (slide 3, beat 2; one run per press), and write its times as
"about": they come from the browser's virtual clock, close but not exact. For other work, shoot it from
the work's own time control where it has one (a scrubber, or a time in the address), or from a
recording of it playing. A strip whose times were guessed says so.

## Thorough reviews: several angles

Only when the user chose a thorough review. It runs up to three reviewers at once, each with the full brief and one angle as its first
line:

- **Plan:** (1) accuracy against sources (with no sources in the folder, the plan's own figures against
  each other, and say so under Not checked); (2) consistency against the decision log (with none, the
  plan's sections against each other); (3) completeness and
  open questions.
- **Design:** (1) the brief and quality bar; (2) ethos, banned defaults and the craft rubric; (3) the
  user's references and the standing rules.
- **Analysis:** (1) every number traced to its source; (2) bases, groups and counting; (3) claims and
  wording against what the data shows.
- **Build:** (1) the gates, each proved with a planted fault; (2) the size and state sweep, and the
  craft rubric against every unit and its motion strip; (3) a fresh adversarial read of every changed
  passage, and coverage of earlier findings.

Merge the three into one report: combine findings that name the same problem, join the Questions and the
Checked and Not checked lines, keep each Keep item, and add one Proposed check line when the same kind of
defect shows up in two or more findings. Where reviewers rate the same problem differently, list the
ratings and leave the choice to the verifier. Add nothing else. "Stop on the first blocking failure"
applies within the gates angle only.

## The verifier

A thorough review ends with one more fresh helper (a quick review has none). Its brief: the report, the work, the brief the
reviewers had, and report-format.md copied word for word. Its instructions, also word for word:

```
For each finding, apply the five tests in "What counts as a finding" and the severity definitions.
A finding that fails any of the five tests is dropped as padding, or moved to Questions when it rests
on an assumption the work doesn't make. Only a finding that passes all five may be kept or kept at a
lower severity. Give a one-line reason for every change. Where reviewers rated a problem differently, choose the severity whose
definition the evidence meets. Check each Proposed check line: keep it only for a kind of defect that
really appears twice, one rule each. Never add a finding and never raise a severity. In a finding you
keep, change nothing except a measured fact you can show is wrong (a range, a count), with the
evidence. Return the report with your changes applied, then a list of the changes and reasons, and any
notes that changed nothing.
```
