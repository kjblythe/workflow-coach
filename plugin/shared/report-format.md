# Report format

**A quick review** (the default) reports in a few lines:

```
Quick review · [what was reviewed] · [n] findings
1. [Blocking | Should fix] [where]: [what is seen, with its evidence]. Fix: [one line].
...
Not checked: [one line: what it didn't look at, and why]
```

At most five findings, only Blocking or Should fix; small polish stays out. With none: "Quick review of
[target]: nothing that needs fixing." plus the Not checked line. For a user who isn't a developer, the
words are plain: no code, file internals or tool names.

**A thorough review** (only when the user chose one) reports in the full shape below. A review that looked
at little reads exactly like a review that found little, so its coverage lines are not optional.

## The shape

```
Thorough review · [what was reviewed] · [n] findings ([a] blocking, [b] should fix, [c] minor)
Checked: [what this review actually looked at: sections, sizes smallest to largest, frames, checks run]
Not checked: [what it didn't look at, most important first, and why]

1. [Blocking] [where: unit, size, moment]: [what is seen]. [Evidence.]
   Cause: [why it happens]. Fix: [one line].
2. [Should fix] ...
3. [Minor] ...

Coverage of earlier findings: [x] applied · [y] partly applied · [z] deliberately left
Keep: [what works and must survive the fixes]
Questions: [only what the user alone can settle; optional, not counted as findings]
Proposed check: [only when a defect class recurred; see below]
```

Keep Checked and Not checked to one line each. The method lives in the evidence, not the report. Keep the
lines in this order; at most one Proposed check line per kind of defect, and only last. A finding whose
cause isn't known says "Cause: not established" rather than leaving the line out.

## Severity

- **Blocking:** stops a reader understanding or using the work, is untrue, breaks a logged decision, or
  fails a gate. Nothing ships with one open.
- **Should fix:** a reader would clearly notice it, and it lowers trust or quality.
- **Minor:** polish.

Rank findings by severity, most severe first. Rate what the evidence shows, not what might happen.

## Every finding carries three things

- **Evidence:** the frame, measurement, quote or check output that shows it. Name the file, size and
  moment.
- **Cause:** why it happens, as far as you can show.
- **Fix:** one line the maker can act on.

## What counts as a finding

A finding must pass all of these:
1. It is observable in a frame, a measurement or the text.
2. A reader would notice it or be misled by it.
3. It doesn't re-argue a decision in the log. If a logged decision causes a measurable failure, report
   the failure and cite the decision; don't argue the taste.
4. It isn't a request to add a caveat, disclaimer or "Illustrative" tag nobody would need (when a tag
   is needed: see `ethos.md`, principle 10).
5. It comes from the work and its stated intent, not from outside knowledge the maker can't check.
   For a visual piece, `ethos.md` and `craft.md` are part of its stated standard.

Too much counts: something to cut (a caption narrating the motion, a second visual, everything lit,
motion past about 6 s) is a finding like anything wrong, when it fails a test in `craft.md`.

A concern that rests on an assumption the work doesn't make goes under Questions, not Findings.

## Restraint

- No padding. There is no quota. Three real findings beat ten padded ones.
- A caveat nobody would raise stays out of the report.
- On solid work, the correct thorough report is short: the header with zero findings, the two
  coverage lines and the Keep line.
- No generic praise. The Keep line is where strengths go, and only ones that passed the checks.

## The Keep line

Name the specific things a fix must not touch: a move, a layer, a passage, a check. A "cleanup" that
strips depth along with the noise makes the work worse; the Keep line prevents that. Something that
renders well but says nothing is a finding, not a keep.

## Counts, never "everything else"

When reporting on a fix pass or on earlier findings, give counts of applied, partly applied and
deliberately left, with a reason for each one left. Never write "everything else is done" or "all other
issues addressed". Claim only what you opened and checked.

## Recurring defects become checks

When the same class of defect appears a second time (in this review or across reviews), add a Proposed
check line: a check script with one rule for that defect class, what it tests, and the fault you will
plant to prove it catches it. One rule per defect class. Write it only once the user approves, then list
it in the deliverable's README (or under Checks in `CLAUDE.md` for a one-off).

## Where the report goes

Post the report in chat, inside the current turn. For a Doc under review, keep findings in chat unless
the user asks for them as comments in the Doc.
