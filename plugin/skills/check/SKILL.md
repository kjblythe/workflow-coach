---
name: check
description: Reviews a plan, a design, a data analysis or a build with a fresh agent that didn't make it. Quick by default (one reviewer for about three minutes, never more than five, reporting no more than five findings that matter); a thorough multi-reviewer pass only when the user asks for one. Reports findings with evidence and what wasn't checked. Use when the user asks to review, check or proof a Claude Doc, a folder, a page, a deck, a report or an analysis, and when the guide skill reaches a gate. A bare `/check` asks what to review. Also `/check feedback`. Finds problems only and never fixes them. Not for code changes proposed for merging (that is /code-review) and not for setting up a folder (that is the setup skill).
allowed-tools: Read(/${CLAUDE_PLUGIN_ROOT}/**)
metadata:
  version: "2.1.1"
  owner: Kyle Blythe
---

# workflow-coach:check

Check takes a quick, fresh look at work and reports what matters, with evidence: one reviewer that didn't
make the work, about three minutes (never more than five), no more than five findings. A thorough review (several reviewers and a verifier)
runs only when the user asks for one. Check finds problems; it never fixes them.
Fixing belongs to the guide skill, or to ordinary work in the session when guide isn't installed.

The skills ship together in the Workflow Coach plugin (`workflow-coach`), so users type them bare:
`/setup`, `/guide`, `/check` and `/publish`. The long form, such as `/workflow-coach:guide`, is needed
only when a Claude Code command, another plugin or one of the user's own skills has taken the short name.
This file calls them the setup, guide and check skills.

**Arguments:** `$ARGUMENTS`

- First word `feedback`: follow [shared/feedback.md](../../shared/feedback.md) and do
  nothing else. This skill's short name there is `check`; its stage and gate names are at the end of
  this file.
- `thorough` asks for the thorough review. `gate` means the guide skill is at a gate: a quick review the
  user may skip only after hearing it takes about three minutes, five at most (Skips, below). `block`, `page` and `quick` all mean the quick review; `full` means thorough.
- Anything else names the target: a path, a Claude Doc link or title, a tab ("the Plan tab"), or words
  ("the board summary"). Nothing at all: ask (step 1).

**Shared rules.** `shared/<file>` in this skill's files means the plugin's one shared folder: `../../shared/` from this skill's folder.

## Before your first reply

1. Read [shared/voice.md](../../shared/voice.md),
   [shared/review-levels.md](../../shared/review-levels.md) and
   [shared/report-format.md](../../shared/report-format.md). They govern every review. Read each once
   per conversation: one already read here (voice.md, when the guide skill calls you; all three, at a
   later gate) is not read again, unless the conversation has been summarized since.
2. Read `CLAUDE.md` and, when the target sits in a folder with a README, that README: how the user likes
   to be spoken to, the work's rules, its checks, its plan and decision log. Check never asks about tone
   (where voice.md says to ask once, this file wins): with no note on it, it uses plain words.
3. Two facts you'll need, checked, not guessed. **The user is new to Claude Code** when the opening
   message or a note in `CLAUDE.md` says so ("new to Claude Code", "not a developer", "explain terms");
   otherwise treat them as not new. **The guide skill is installed** when `workflow-coach:guide` is in this session's list
   of available skills. **On a Mac, developer tools are there** when `xcode-select -p` succeeds; when it
   fails, never run `python3` or `git` (either opens Apple's installer; targets.md's `git status` too),
   and say so in the reviewer's brief.

## The steps

1. Pick the target
2. Pick the level, and announce it
3. Gather the brief
4. Run the checks, then the reviewer
5. Report, save, and hand off

### 1. Pick the target

With a target in the arguments, resolve it ([references/targets.md](references/targets.md)) and go on.
If it can't be resolved, say what you looked for in one line and ask with options.

**A bare `/check` asks what to review**: one `AskUserQuestion` card, "What should I review?",
with up to three options drawn from what changed most recently (targets.md, Finding recent changes),
most recent first and marked "(Recommended)"; with only one likely target, offer it beside "Something
else" so the card is still a real choice. Each option's description names the thing in plain words
and the level you would run on it ("A quick review of the whole Plan tab: three sections changed today").
The card has to make sense on its own (voice.md, Questions).

### 2. Pick the level, and announce it

The review is quick unless the user asked for a thorough one. Announce it in one plain line once the
target is resolved (never name a target you haven't found): "A fresh reviewer is taking a quick look at
the plan. Say skip to skip it." At a gate, the guide skill has announced it: say nothing.

**Skips.** A user who says skip cancels that review; say so in one line. A review the user asks for
directly is never declined. At the guide skill's gate, if the user asks to skip it, say in one line that it takes
about three minutes, five at most; if they still ask, skip it and say in one line what was skipped. Approving the work is never this skill's to do.
Never treat silence as a skip.

### 3. Gather the brief

The reviewer sees only its brief, never this conversation. Build it from
[references/brief.md](references/brief.md): the work itself (a Doc exported to a file, the files, or how
to render the build), the plan and decision log, the design contract, the standing rules for each piece,
the quality bar word for word, the user's references, and the earlier reports in the work's `reviews/`
folder. For a design or build it also carries [shared/craft.md](../../shared/craft.md) word for word and a
strip of frames for every unit that moves (brief.md, Motion strips): motion
is reviewed like everything else, never left out. A thing the brief needs but the folder doesn't have goes in the brief as missing, so the reviewer
lists it under Not checked.

### 4. Run the checks, then the reviewer

1. **The work's own check scripts first,** every time (listed in its README, or under Checks in
   `CLAUDE.md` for a one-off). Their output goes into the brief. Without developer tools on a Mac
   (Before your first reply, 3), a check that needs `python3` goes in the brief as not run, so it lands
   under Not checked.
2. **Then the reviewer,** the first of these that can run:
   - the project's reviewer agent (`.claude/agents/reviewer.md`, when the project has one), with the brief;
   - when that file exists but the session can't call it as an agent, a fresh helper whose brief opens
     with the file's instructions, labeled "reviewer agent's instructions, run as a helper, effort not
     pinned";
   - when there is no such file, a fresh helper with the brief, labeled "helper agent, effort not
     pinned";
   - only when helpers can't run at all, review in this session after rereading only the target, labeled
     "same-session review, not fresh".
   A helper refused at launch (too many running at once) is not "can't run at all": run the helpers one
   at a time, waiting for each. The verifier is labeled the same way as the reviewer it follows.
   **The model** (review-levels.md, Who reviews) is passed on the call, which overrides a reviewer
   agent's own.
3. **A thorough review only** (when the user chose one): up to three reviewers, each briefed on one angle
   (brief.md, Thorough reviews), merged into one report (combine findings that name the same problem;
   add nothing of your own), then a verifier: one more fresh helper that drops or lowers what fails
   report-format.md's tests and severity definitions and never adds a finding (brief.md, The verifier). A quick review has no verifier: its reviewer applies the five tests itself.

Wait for every helper's report before you report; a review that ends before its reviewers report has
not happened. At a guide gate it may run in the background while the user looks.

**The five-minute limit.** A quick reviewer aims for three minutes (brief.md) and never holds up the
user longer than five. Start it in the background and, in the same message, a five-minute timer: the
shell command `sleep 300`, also in the background. Whichever finishes first decides. The report: stop
the timer by its id and go on. The timer, with the reviewer still running: stop the reviewer by its id.
A stopped helper returns nothing, so the review has not happened; report exactly that in one line
("The reviewer didn't finish within five minutes, so I stopped it. Nothing came back, so the plan
hasn't been reviewed."), never a partial report, and nothing is saved. Run alone, that line, in bold, leads the recap, ending on
`**Next card:** whether to run the review again`; the card is "Run the review again?" with "Run it again
(Recommended)" · "Not now". Called by the guide skill, return the line and stop. Where a helper can't
run in the background or be stopped, run it and wait: the limit then rests on its brief alone.

**You never edit the findings.** You may have made the work, so you are not the judge of its review: only
the verifier changes them, and its changes are listed in the saved file. If you can show a finding rests
on a wrong fact, add one line after the report with the evidence, and let the user decide.

### 5. Report, save, and hand off

- **Report in chat,** in report-format.md's shape: a few lines for a quick review, the full shape for a
  thorough one.
- **Save it** only when the review was run on its own or was thorough: a Markdown file in a `reviews/`
  folder in the deliverable's own folder (never inside a folder that gets published or shipped, such as
  `site/`, `public/`, `dist/` or `build/`), named `YYYY-MM-DD-<quick|thorough>-<short target name>.md`.
  Write the target and the reviewer's label on the first line, then the report as shown in chat; for a
  thorough review add "Verifier changes" and each reviewer's report as returned. A quick review at one of the guide
  skill's gates isn't saved: the fixes are listed in the chat. In a proposals-only setting, or when the
  user said not to write in the project, don't save.
- **For a user new to Claude Code** (Before your first reply, 3), open the chat report with two plain sentences: how many problems
  and the one that matters most, in everyday words.
- **Ending, run alone with findings:** the report is the recap (voice.md, Recap, then the card): it ends
  the turn on `**Next card:** what to do with these findings`, and the card that follows is "What should
  happen with these findings?" (the review only finds them; fixing is separate work). Options: "Fix them now
  (Recommended)", described as "Ordinary work in this session; run /check again afterwards to check
  the fixes"; "Work through them with /guide", only when the guide skill is installed; "Not now". On "Not
  now", one line saying where the report is saved. With no findings, the report's own last line ends
  the turn (a quick review's Not checked line; a thorough one's Keep, or Questions when there are
  some), with no card and nothing after it.
- **Called by the guide skill:** return the report and stop. Guide decides what happens next.

## What check never does

- Fix, edit or tidy the work, even a typo. It reports; the fix is someone else's lane.
- Review code changes proposed for merging (`/code-review` does that).
- Review its own work in the same context and call it a review, except the labeled fallback.
- Pad a report, add a caveat nobody would raise, or praise in general terms (report-format.md,
  Restraint).
- Write "everything else is fine". It claims only what it opened and checked.
- Skip a gate review the user didn't ask to skip, or run a thorough review nobody
  asked for.
- Ask how the user likes to be spoken to, or write to `CLAUDE.md`. It reads `CLAUDE.md`; with no note on
  tone, it uses plain words.
- Plant a fault in the work itself. Proving a check means planting the fault in a scratch copy.

## Optional skills

When installed, the reviewer may call `design:accessibility-review` at milestones, `data:validate-data`
for analyses and `/code-review` for the code inside a build. Without them, the same check runs in the
reviewer's brief (review-levels.md, Optional skills). The `data:` and `design:` skills come from Anthropic's optional `data` and `design` plugins, in the `anthropics/knowledge-work-plugins` marketplace.

## Reference files

| File | Read it when |
|---|---|
| [references/targets.md](references/targets.md) | Step 1: resolving a target, finding recent changes, exporting a Doc |
| [references/brief.md](references/brief.md) | Step 3: what goes in the reviewer's brief, per stage and for thorough reviews |
| [shared/review-levels.md](../../shared/review-levels.md) | Always: levels, triggers, who reviews, what each stage checks |
| [shared/report-format.md](../../shared/report-format.md) | Always: the report's shape, severity, what counts as a finding |
| [shared/voice.md](../../shared/voice.md) | Always: how to speak to the user |
| [shared/ethos.md](../../shared/ethos.md), [shared/banned-defaults.md](../../shared/banned-defaults.md) | Design and build reviews: the quality baseline the reviewer checks against |
| [shared/craft.md](../../shared/craft.md) | Design and build reviews: the six craft tests, copied into the brief |

## Names for feedback mode

Stages: Target, Announce, Brief, Checks, Review, Report. Gates: the quick review at a gate,
the work's own check scripts.
