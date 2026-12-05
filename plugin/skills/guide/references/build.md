# Build (step 6)

Explain the stage in one sentence when it starts: "Now I build it from the approved design; you'll try it
the way it will really be used before it's done."

Building is quick once the design is settled. The questions, the plan and the design are where the care
went; don't spend it again here on process.

## This conversation builds it

- **Build from the approved design, in place.** The picked layout, board or draft becomes the deliverable:
  finish it, don't rebuild it from scratch. A one-pager takes about ten minutes from the pick.
- **Helpers only for big or parallel work:** a site's separate sections, a deck's many slides, a
  heavy render at many sizes. Starting a helper costs a minute or more (it re-reads everything), so small
  jobs are faster here. A helper gets a short brief: what to build, the files it may touch, the design
  notes, the user's quality bar word for word, and [shared/browser-safety.md](../../../shared/browser-safety.md)
  word for word when it renders anything. Check what it made before you say it's done.
- **An AI feature is not built here.** When the plan names one (a chat, a summary, questions answered
  from the work's data), it stays out of this build, as the plan and its Decision log record (plan.md):
  build everything else, with nothing standing in for it (no placeholder, no made-up answers). Never
  write a model call yourself, and never ask for or handle AI keys or credentials. The hand-over names it
  as work still to do, in plain words: what the plan says the feature does and what data it may see.
- **Re-read before quoting or changing,** not before every step: with a few small files, keep
  them in mind; with a large body of material, re-read the source for each section as you write it.

## Checks: one where it matters

- **The watch-out list first.** Every figure the work uses is checked against `CLAUDE.md`'s Watch out for
  list: a figure from a file the list names is worked out with that problem handled (the repeat removed,
  the smaller base used), and the check below proves it.
- **Where the deliverable has numbers, one check:** every number, count word and comparison on it ("none", "twice", "up from") traced to its source file (a small
  table of figure, source file and the exact text it comes from, read against the built deliverable).
  Prove it once: change one number in a scratch copy, see the check fail, put it back. The fault you plant
  changes a small count (a "4" or a "twice"), since small numbers are the easiest to miss. List it under
  the README's checks (or `CLAUDE.md`'s `## Checks` for a one-off), in plain words.
- **The check computes; it never takes your word.** Every expected value is worked out from the source
  file by the check itself, never typed into it, and no allow-list of numbers it skips may hold a value
  a figure on the deliverable takes. A check that only passes because it was told the answer claims more
  than it checks.
- **Full-depth work adds the format's one or two essential checks** named in its playbook (a deck played
  in two windows, a site at phone and wide sizes), not a ladder of scripts.
- **Everything else is checked by eye in a render:** the print fits, nothing clips, the motion ends where
  the still page does. Look, fix, move on.
- A check that flags something wrongly is fixed in the check, never dodged by changing the work.

## Snapshots

A quiet local history, so any bad edit can be undone. Taken without asking at each gate and at the
hand-over.

| The folder | How |
|---|---|
| Not in a git repository | `git init` in the deliverable's folder (the project folder for a one-off), with a `.gitignore` for system files and scratch output that also names the user's sources so they stay out: in a one-off, each file that was in the folder before guide started (`CLAUDE.md` excepted); in a deliverable folder, any data or source file the work only reads. Each snapshot is a commit "Snapshot: <what just passed>" |
| In a git repository, "On a separate branch" | A branch named for the deliverable; snapshots are commits on it; after sign-off, merge it back the way the repository expects (a local merge, or, where the default branch only takes pull requests, push the branch and give the user the link, asking first) |
| In a git repository, "The way I already work" | No commits of guide's own. Say once, in one line: "Your own history is the record here; I won't make commits." |
| In a worktree the app made | Snapshots are commits on its branch; bringing it back follows the app's flow |

**No developer tools on the Mac.** Before the first snapshot, check `xcode-select -p`. If it fails, take no
snapshots (running `git` would open Apple's installer) and say once, in one line, that undo isn't
available in this folder.

**Before any push** (merging a branch back, or anything else that publishes this history), list the files in
the commits that push would add: for a history guide started, all of it (`git log --name-only --format=`);
on a branch, only what's new on it (`git log <default branch>..HEAD --name-only --format=`). If any is a
source the work only reads or sits outside the deliverable, stop and say so plainly; push nothing until the
user decides.

**Undo.** "Undo that" or "go back" restores the files from the snapshot the user means; name it in one
line and ask when it's unclear which. Never discard work the user made themselves; snapshot it first.

For a user who isn't a developer, never name git, commits or branches in chat or in the user's part of a
Doc beyond the start's one question. Never push without asking, never rewrite history, never delete a
snapshot.

## Try it the way it will be used

Open or play it the way its audience will (the playbook names how: printed and on a phone, presented in
two windows, played as the exported file), and say what you tried. What only the user can try (their
own device, the room's screen) is their step at Gate 3.

**Never ask whether to raise the polish.** The approved design is the floor and the build goes past it by
default (ethos.md, principle 11).

## Gate 3

1. The check passes (where there is one); the editing pass again, against the build, with each motion
   total now read from the build itself, and its cuts made (design.md, The editing pass); a snapshot.
   Every craft warning the checks print or the pass finds is fixed now, or goes to the user on a card
   before the sign-off card, never logged as accepted by you (SKILL.md, Gates and reviews: A craft
   warning ends one of two ways).
2. Look at the finished render yourself first (every page, and at phone width where it's read on one):
   hold each drawn length against its printed number (the larger number has the longer mark), check the
   opening frame shows no picture's words before the picture itself, and film each unit that moves as a strip of frames with its total motion time (the check skill's
   brief.md, Motion strips); a reviewer handed a wrong picture reports wrong findings. Then the quick gate review (SKILL.md, Gates
   and reviews): "A fresh reviewer is taking a quick look at the finished [deliverable] while you try
   it." Fix what it finds.
3. **The owner's try is the sign-off:** one card, "Try it the way it will be used, on your own device.
   How did it go?" with "It works, sign it off" · "Something's off" · "I haven't tried it yet". Something's
   off: get the detail, fix, ask again. On "It works": `Stage: Done` with the date, the last task marked
   done, the final snapshot, a separate branch merged back, then hand over (SKILL.md, step 7). No second
   sign-off card.

## Sharing it

**One line on how it reaches its audience,** in the hand-over (SKILL.md, step 7), when the output is
something people open in a browser: a website, an interactive HTML deck, a dashboard, a page built as
files. Say the share route the plan settled (for a site, websites.md, Hosting and sharing); when it
settled none, say the files in the deliverable's folder are ready for whatever hosting the user has. Guide sets up no hosting of its own, and publishing or sharing anything needs the user's explicit
yes each time. **When the output is an HTML page, offer the publish skill in one line:** "Want it as a
private claude.ai page you can share by link? Run `/publish`, or say yes and I'll start it." On
yes, run it through the Skill tool (`workflow-coach:publish`) with the page's path; it asks its own yes before
anything goes out. Not for a printed one-pager, a Slides deck, a Motion video or a Claude Doc, which are
shared as they are, and not when the plan says the piece runs from the user's own machine and goes out as
a PDF (a talk presented from a laptop).
