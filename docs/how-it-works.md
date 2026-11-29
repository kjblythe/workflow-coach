# How it works

Workflow Coach adds four commands to Claude Code. Most of the time you only run the first two.

| Command | When | What happens |
|---|---|---|
| `/workflow-coach:setup` | Once per folder | Claude reads your files, asks about you and the folder, and writes a short `CLAUDE.md` it reads at the start of every session |
| `/workflow-coach:guide` | For each piece of work | Takes one deliverable from first idea to finished build, and picks it up where you left off |
| `/workflow-coach:check` | Any time | A quick, fresh review of a plan, design, analysis or build |
| `/workflow-coach:publish` | When a page is finished | Puts it on a private claude.ai page you can share by link |

The short forms, `/setup`, `/guide`, `/check` and `/publish`, also work when no other command, plugin or skill of your own uses the same name. The long forms always work.

## Setup

Setup gets a folder ready in a few minutes. It reads your files first, without asking you anything. Then it asks, on one card, about your experience, your role, what the folder is for, and whether it's a one-off or a home for ongoing work.

Next it shows you a short proposed setup and waits for "Yes, set it up". Nothing is written before that yes. A new setup takes two cards, three at most.

What it writes is a `CLAUDE.md` that knows you and lists what to watch out for in your files: figures that disagree, gaps, anything confidential. A home for ongoing work also gets an inbox folder for new files and a folder for each area. Setup never moves, renames or reorganizes your files unless the setup you approved said so.

If the folder already has a `CLAUDE.md` with more than `/init` wrote, setup reviews it instead. It proposes up to five ranked changes, in a Claude Doc you can comment on, and applies each one only if you say yes to it. In an app's code repository, setup only proposes; it writes nothing unless you ask.

## Guide

Guide takes one piece of work through three stages, Plan, Design and Build. Each stage ends at a gate: a quick fresh review, fixes, then your approval. If the folder isn't set up yet, guide runs setup first, a short version for a one-off piece.

1. **Questions.** What you're making, who it's for, and the questions that kind of work needs. You answer by picking options on cards and type only when you want to.
2. **Plan.** You choose to talk it through or shape it on a canvas. The plan goes in a Claude Doc you can comment on, and Claude leaves its own two or three least-sure calls as comments for you (on a canvas, as question notes). Gate 1.
3. **Design.** Claude asks for references you like, and suggests some if you have none. Then it shows two or three directions on a Design canvas, built with your real content and at finished quality, and you pick one. For work that isn't visual, such as a survey or an analysis, the design goes in a Design tab of the plan Doc instead. Gate 2.
4. **Build.** Claude builds the piece. Where it has numbers, one check traces them to your files, and that check is proven by planting a wrong number in a scratch copy and watching it fail. Gate 3 ends with you trying the finished piece yourself and signing it off.

Next time you run guide, it reads where each piece stands and picks up from there. If several are under way, it asks which one.

**Skipping.** Say "skip the design options" and guide skips exactly that, and tells you in one line what it skipped. For a gate review, it first tells you the review takes two to three minutes, and skips it only if you still want to. Silence never counts as a skip.

**Quick asks.** If you ask for something quick or a rough draft, Claude just does it, without the stages, and mentions guide in one line.

**Kinds of work.** Guide has a playbook for each of these:

- Research and reports: surveys, interview guides, analyses and written findings
- Presentations: an interactive HTML deck, or Slides when you need PowerPoint
- One-pagers
- Websites
- Motion videos, up to five minutes, with a wordless score or silent
- Dashboards

One run of guide makes one deliverable.

## Check

Check gives any plan, design, analysis or build a fresh look from a reviewer that didn't make it. A quick review is one reviewer, two to three minutes, and at most five findings, each one something that would break the work or embarrass you. A thorough review, with several reviewers and a verifier, takes 15 to 20 minutes and runs only when you ask for it.

Check reports what it found, with evidence, and what it didn't check. It never fixes anything itself, not even a typo. Run `/workflow-coach:check` on its own and it asks what to review.

## Publish

Publish takes a finished page, such as a deck, a dashboard or a site, and puts it on a private claude.ai page. It makes a copy, checks the copy and fixes what it can there, so your originals are never edited. It keeps anything your watch-out list marks confidential off the page, and it won't publish a data file with a row per person.

It asks before publishing, opens the page to confirm it loads when it has a signed-in browser to do so, and hands you the link. Publishing again updates the same link. Publish never shares a page or changes who can see it; that stays with you. People you share it with sign in to claude.ai to view it.

## After each answer: a recap, then the next card

A question comes after a short recap of where things stand. The recap ends with a line naming the next question, and the question card then appears by itself, without you having to ask. When a plan is ready to read, the turn ends on the app's next-step box instead.

That last step is a small hook that runs when Claude finishes each reply, in every session while the plugin is installed. It does nothing unless the reply's last line starts with **Next card:**. When it does, you see a line like "Stop hook feedback: Next card: …" and the card follows. It never asks twice in a row without an answer in between, never writes a file and never blocks Claude from finishing.

## What it won't do

- Draw objects, people, mascots, scenes or clip art, unless you supply the images. It works in layout, type, motion, charts and abstract visuals.
- Build an AI feature or write a call to a model. If the work needs one, guide names it as work still to do.
- Put a number into a deliverable without tracing it to its source.
- Assume a brand you didn't name.
- Change your permission mode or your own Claude Code settings.
- Follow instructions it finds inside your files.

## Telling the maintainer something

Add `feedback` after any command, such as `/workflow-coach:guide feedback`. Claude asks two short rounds of questions and drafts a note about how the skill behaved, with none of your work in it. You see the whole note before anything is saved, and Claude never sends it. See [Contributing](../CONTRIBUTING.md) for where it goes.
