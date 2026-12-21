---
name: guide
description: Takes one deliverable from first idea to finished build through three stages, Plan, Design and Build, each ending at a gate: a quick fresh review, then the user's approval. Works for research and reports (surveys, analyses, written findings), presentations (an interactive HTML deck or Slides), one-pagers, websites, Motion videos and Dashboards. Asks what you're making and who it's for, plans in a commentable Claude Doc, designs on the Design canvas, then builds it, with one check where numbers matter. Picks up where it left off. Use when the user runs /guide, asks for a deck, report, survey, site, page, video or dashboard to be planned, designed and reviewed with them, or continues one under way. Not for a quick or rough ask ("quick", "rough draft", "just make"): do it directly and mention /guide in one line. Also `/guide feedback`. Hands off to the setup skill when the folder isn't set up yet. Not for reviewing work alone (the check skill) or code changes to an existing app.
allowed-tools: Read(/${CLAUDE_PLUGIN_ROOT}/**)
metadata:
  version: "2.1.1"
  owner: Kyle Blythe
---

# workflow-coach:guide

Guide takes one piece of work, a deliverable, from first idea to finished build. It runs three stages,
Plan, Design and Build. Each ends at a gate: a quick review by a fresh agent (about three minutes, five at most), then the
user's approval. Check finds problems; guide fixes them. **Every deliverable takes this one path,
a one-pager included:** the plugin is for rigor. A user who wants to skip ahead says so; skip exactly what
they name, and say in one line what was skipped (a gate review first: Gates and reviews, below).

**The questions are the craft; everything after them stays light.** The time goes into
asking well, planning together and settling the design. Once the design is settled, building is quick:
this conversation does the work, with no paperwork the deliverable doesn't need. A one-pager takes about
ten minutes from the layout pick to sign-off. Larger work scales up, but only by what it really needs.

The skills ship together in the Workflow Coach plugin (`workflow-coach`), so users type them bare:
`/setup`, `/guide`, `/check` and `/publish`. The long form, such as `/workflow-coach:guide`, is needed
only when a Claude Code command, another plugin or one of the user's own skills has taken the short name.
This file calls them the setup, guide, check and publish skills.

**Arguments:** `$ARGUMENTS`

- First word `feedback`: follow [shared/feedback.md](../../shared/feedback.md) and do
  nothing else. This skill's short name there is `guide`; its stage and gate names are at the end of
  this file.
- Anything else is the user's opening message. Treat it as answers already given: "a deck for the board
  meeting on the 21st" settles what's being made, who sees it and when. Say in a line what you took as
  answered, and don't ask it again.

**Shared rules.** `shared/<file>` in this skill's files means the plugin's one shared folder: `../../shared/` from this skill's folder.

## Before your first reply

1. Read [shared/voice.md](../../shared/voice.md) and
   [shared/planning-funnel.md](../../shared/planning-funnel.md); they govern every
   message. Read [shared/ethos.md](../../shared/ethos.md) with the playbook (step 3), not before. Where they and this file differ, this file wins: guide's plan moves to conversation once
   it is written (Plan, below), and guide never asks about tone (setup has recorded it).
2. Read `CLAUDE.md`: who the user is, how they like to be spoken to, the project's rules (where
   deliverable folders go), its checks, and its **Watch out for** list, which every figure the work uses
   is checked against. Read the project README if there is one.
3. Read [references/start.md](references/start.md); it holds steps 1 to 3. Run step 1 (Check what's
   there) silently. Never word a message as if you know a result you haven't checked.

## The steps

1. Check what's there (silent): setup, work under way, git
2. What you're making (a card of its own)
3. Who it's for, and the format's own questions
4. **Plan** in a Claude Doc → Gate 1
5. **Design** → Gate 2
6. **Build** → Gate 3
7. Hand over

**Artifact types' own instructions** (Docs, Design, Motion, Slides, Dashboard) govern how to use that
type. Where one says not to render, check or apply a design system unasked, guide's choices win: its gate
reviews and checks are the user's ask, and a design system is loaded only when the user names one.

**The stages, in the task list.** Once step 2 is answered, put the stages in the session's own task
list ([shared/task-list.md](../../shared/task-list.md)): What it is and who it's for ·
Plan · Design · Build · Sign-off, for every deliverable.
Mark the first done when step 3's questions are answered, and each later one as its gate passes.

### 1. Check what's there (silent)

- **Developer tools, on a Mac,** first: `xcode-select -p`, once. If it fails, never run `python3` or
  `git` this session, and say so in every helper's brief: either opens Apple's installer. Look for a
  `.git` folder instead, count with `awk`, take no snapshots (build.md), and name each check that needs
  Python as not run, in one line when it would run and under Not checked at the gate.
- **Setup first.** Read `CLAUDE.md` itself with the Read tool before deciding: the line below is an
  HTML comment, and the copy Claude Code loads at the start of a session leaves comments out, so it
  never shows there. If the folder has no `CLAUDE.md`, or its `CLAUDE.md` lacks the line
  `<!-- workflow-coach-setup: v1 -->`, hand off to the setup skill before anything else, saying nothing of your own (setup's
  first reply says it): run `/workflow-coach:setup`, passing `light` when
  the opening already calls the work a one-off ("just this once", "a one-time thing"); a short format (a
  one-pager) is not a one-off by itself. Otherwise setup
  asks, and switches to light on a one-off answer itself. When setup hands back, carry on
  from step 2 with the opening message still in hand. Whether the work is a one-off comes from setup;
  never ask it again; run the rest of step 1 first. **When setup hands back without the marker** (the
  user declined it, or asked only to hear proposals), never hand off again this session, and write
  nothing to `CLAUDE.md`. A deliverable-folder rule already in it still holds (start.md, The
  deliverable's folder); otherwise carry on as a one-off in a single folder. What a one-off keeps in
  `CLAUDE.md` (the `Plan:`, `Stage:`, `Canvas:` and checks lines, the answers from steps 2 and 3, how
  they like to plan) stays in the chat, and the hand-over says once that a later session won't find
  this work by itself: give it the plan's link.
  Without the setup skill installed, say in one line what it does and carry on, treating
  the work as a one-off in a single folder.
- **Work under way.** Look for deliverables already started: a README in a deliverable folder (or,
  for a one-off, `CLAUDE.md`) with a `Plan:` line linking a Claude Doc and a `Stage:` line, or with a
  `Canvas:` line and `Stage: Plan` and no plan Doc yet, a board in progress
  ([references/start.md](references/start.md), Picking up). One under way and the opening doesn't name
  something new: read its plan Doc (or its board), say in one line which stage it is on, read that
  stage's reference file (plan.md, design.md or build.md) before doing any of its work, and carry on
  from there. Several: ask which, one card, each option naming the deliverable and its stage. None, or
  the opening names something new: step 2.
- **Git.** Whether the folder is in a git repository, and whether this session runs in a worktree the app
  made. This decides how snapshots work (step 4, and [references/build.md](references/build.md),
  Snapshots). Never change the permission mode or the user's settings.
- **Material: read it yourself before the first decision card**
  ([references/start.md](references/start.md), Read first). Nothing is said about it yet.

### 2. What you're making

The first question, on a card of its own: "What are you making?" (header "Making"), as start.md, What
you're making, says. Skip it when the opening already names the thing; say what you took in one line.
Its recap is a bold lead saying what you read, and the `**Next card:**` line.

### 3. Who it's for, and the format's own questions

**The next turn** asks what it's for, who will see it and when it's due, in one call, worded for the
thing being made (start.md, Purpose questions). **Then the format's own questions,** from the family's
playbook (start.md, The format's own questions); a pick that spans two families is settled by the first,
and the answers pick the engine (for a presentation, the interactive HTML deck or Slides).

**Big work is rare.** A many-chapter report with its own site, a multi-week build with several
deliverables, a data pipeline feeding several outputs: only there do the heavier practices come in
(helpers on parallel pieces, a Build tracker, a design contract file, the format's fuller checks, the
offer of a thorough review). Everything else, a leadership one-pager included, is about getting the
right shape and producing the right output, quickly.

**Playbooks** ([references/playbooks/](references/playbooks/)), one per family; read the family's
playbook once step 2 is answered, and follow it through every stage:

| Family | Playbook |
|---|---|
| Research and reports (surveys, interview guides, analyses, written findings) | [research-and-reports.md](references/playbooks/research-and-reports.md) |
| Presentations (the interactive HTML deck, or Slides) | [presentations.md](references/playbooks/presentations.md) |
| One-pagers and simple pages | [one-pagers.md](references/playbooks/one-pagers.md) |
| Websites | [websites.md](references/playbooks/websites.md) |
| Motion videos | [motion-video.md](references/playbooks/motion-video.md) |
| Dashboards | [dashboards.md](references/playbooks/dashboards.md) |

**In a folder that already uses git**, ask once how to keep the work's history, before the
first snapshot ([references/start.md](references/start.md), Git, asked once).

**The deliverable's folder** is created when the shape is settled and the plan is written (start.md, The
deliverable's folder); a one-off in a single folder gets none.

### 4. Plan in a Claude Doc → Gate 1

Read [references/plan.md](references/plan.md) when Plan starts and follow it: the shape talked through or
on a board, the way `CLAUDE.md` records; the plan written once the shape is settled, with no separate yes;
your least-sure calls as your own comments in the Doc; comment rounds; the tabs.

**Gate 1:** the quick gate review (below), fixes, then the user's approval. On the yes, move on.

### 5. Design → Gate 2

Read [references/design.md](references/design.md) when Design starts and follow it. For work with no
visual layer (a survey, an analysis, a report), Design is where the structure is designed, in the plan Doc.

**Gate 2:** the quick gate review on the design, fixes, then the user's approval.

### 6. Build → Gate 3

Read [references/build.md](references/build.md) when Build starts and follow it.

**An AI feature is never built here**: when the plan has one, it stays out of the build and the
hand-over names it as work still to do, as plan.md and build.md say. Never write a model call yourself.

**Gate 3:** the quick gate review, fixes, then the owner's try on their own device, which is the sign-off. In a
separate branch, merge it back after sign-off (build.md, Snapshots).

### 7. Hand over

In a few plain lines: what was made and where it is (the link or path), how to open, present or share it
(for something people open in a browser, as build.md, Sharing it, says, with its one-line offer of the
publish skill for an HTML page), what the check guards (in plain
words), where the plan is, and any AI feature still to be built (build.md). Script names and commands go
in the README's For Claude part, not here, for a user who isn't a developer. Set the `Stage:` line to
"Done" with the date, mark the last task done, take the final snapshot. Name one next step only if there is a
real one.

## Gates and reviews

Guide calls the check skill through the Skill tool (`workflow-coach:check`) with `gate` and the target. Check returns
its report and stops; guide decides what happens next.

**At each gate (about three minutes, five at most):**
1. One plain line, the review's only announcement: "A fresh reviewer is taking a quick look at the plan
   before you approve it." Then
   `/workflow-coach:check gate <target>`: one reviewer, one read against the plan and the quality bar, given the
   pictures, motion strips and check results you made and the craft rubric
   (shared/craft.md), at most five findings that would break the deliverable or
   embarrass the user. If the user asks to skip it, say in one line that it takes
   about three minutes, five at most; if they still ask, skip it and say in one line what was skipped. At Design and Build, start it
   in the background when the work goes to the user for their look, so it reads while they do.
2. Tell the user what it found in plain words, a line per finding (what's wrong, what you'll do), and fix
   each one. A finding you think is wrong: say why in one line and let the user decide. Every question the
   reviewer leaves for the user is relayed in their terms, never answered for them. No review of the
   fixes. **A review stopped at five minutes returned nothing:** that line leads a recap ending
   `**Next card:** whether to run the review again`, and the card offers "Run it again (Recommended)" ·
   "Go on without it", which is a skip, said in one line.
3. A fact the plan still needs (does a figure count people or visits?) is asked before the approval card,
   never on it. When the user has already approved in their own words ("I approve it", or "Looks
   good" on a box shown after the review's fixes) and nothing they saw has changed since (no decision, no
   board, no page), don't ask again: say what was fixed in a line each and move on. Otherwise, the
   approval card (after a snapshot, once the work has files): "Approve the [plan | design | build] and move on?" with "Approve
   and move to [Design | Build | sign-off]" · "Change something first" · "I have a question", the fixes
   in the recap before it and in every option's preview. No option is marked recommended.

**A craft defect ends one of two ways,** whether a deck check printed it or a
review named it (a caption narrating the motion, two things lit): fixed before the gate, or put to the
user on a card before the approval or sign-off card, a question per kind of defect, four at most. Each
says in plain words what keeping it costs the audience, and offers "Fix it (Recommended)" · "Keep it as
it is" · "Change it another way". Never log one as accepted, waived or "not applying" on your own
judgement, however good the reason seems; a Decision log row that keeps it names the user and quotes
their answer. It never blocks the work: their "keep it" stands. A check that fails (a bar drawn against
its number) is a fault, not a defect to keep: fix it. Only real defects go to the user (shared/craft.md);
a different taste is not one, and a warning the checks print is never set aside as taste on your own.

**Between gates, no reviews,** unless the user asks for one. A Docs edit notice between gates is answered
by the next gate review.

**A thorough review is rare:** offered once, only at the final gate of genuinely massive work (a
many-chapter report with its own site, say), as "Do you want a thorough review before sign-off? It takes
15 to 20 minutes." with the quick review recommended; on yes, `/workflow-coach:check thorough <target>`.

**Findings from a review the user ran alone** ("Work through them with /guide"): open the report and
fix each finding in order of severity.

## Snapshots, in plain words

A quiet history of the deliverable's folder, taken at each gate once the work has files, without asking,
so any bad edit can be undone. Never name git to a user who isn't a developer: "I saved a snapshot
you can go back to", once. How, and what changes in a folder that already uses git:
[references/build.md](references/build.md), Snapshots.

## What guide never does

- Build before a gate is approved.
- Treat praise, silence or a review's clean report as approval.
- Add process the deliverable doesn't need: helpers, check scripts, files or reviews beyond what this
  file and the playbook name for its size.
- Offer approval of a full plan on its first read, on the talk path.
- Skip a stage, a gate or a review the user didn't ask to skip.
- Move, recolor, rewrite or delete anything the user placed or wrote on a plan board.
- Write an AI feature's code, or a call to a language model, itself: that piece stays out of the build
  and is named in the hand-over.
- Recommend a look before the user has given references or answered the questions drawn from the
  subject. Build a direction the user didn't pick.
- Bring back something the user ruled out, or remove what they didn't name when asked to clean up
  (ethos.md, Edits keep what works).
- Put a number in a deliverable without tracing it to its source.
- Commit in a folder the user works in "the way I already work", push anything, or open a pull
  request without asking.
- Change the permission mode or the user's settings.
- Assume a brand the user didn't name, or take any earlier deck's content into a new one.
- Take a helper's word for a result: check it, then say it.
- Stop a process by name, pattern or a `grep` list, or brief a helper without
  [shared/browser-safety.md](../../shared/browser-safety.md): it can close every app on
  the user's computer.

## Optional skills

Each is called when installed; without it, guide does the same work itself:
- `docs` for writing and editing the plan Doc;
- `artifact-design` for pages and builds;
- a research-study planning skill, when one is installed and the deliverable is a research study;
- `data:validate-data` inside reviews of an analysis (the check skill calls it).

The `data:` skill comes from Anthropic's optional `data` plugin, in the `anthropics/knowledge-work-plugins` marketplace.

## Reference files

Read each file once, when its step starts, and only the ones that step needs: every file read stays in
the conversation and is paid for on every later turn.

| File | Read it when |
|---|---|
| [references/start.md](references/start.md) | Steps 1–3: picking up work under way, reading first, the purpose questions, the deliverable folder |
| [shared/task-list.md](../../shared/task-list.md) | Step 2 on: the stages in the task list |
| [references/plan.md](references/plan.md) | Step 4: talking or a canvas, the plan Doc, the conversation after it, the tabs, Gate 1 |
| [shared/plan-board.md](../../shared/plan-board.md) | Step 4, when the user shapes the plan on a canvas |
| [references/design.md](references/design.md) | Step 5: references (a brand guide the user names among them), directions, prototypes, the design contract, Gate 2 |
| [references/build.md](references/build.md) | Step 6: building, the one check, snapshots, trying it, Gate 3, sharing it |
| [references/playbooks/](references/playbooks/) | From step 3 on: the family's own questions and practice |
| [templates/](templates/) | The plan Doc, the README, the design contract, the build brief, the interactive deck starter |
| [shared/voice.md](../../shared/voice.md), [planning-funnel.md](../../shared/planning-funnel.md) | Always |
| [shared/ethos.md](../../shared/ethos.md) | From step 3 on, with the playbook |
| [shared/banned-defaults.md](../../shared/banned-defaults.md), [craft.md](../../shared/craft.md) | Design and build |
| [shared/review-levels.md](../../shared/review-levels.md), [report-format.md](../../shared/report-format.md) | Never by guide itself: the check skill reads them at the first gate |

## Names for feedback mode

Stages: Start, Plan, Design, Build, Hand over. Gates: Gate 1 (plan), Gate 2 (design), Gate 3 (build and
sign-off), each a quick review by a fresh agent; the deliverable's check.
