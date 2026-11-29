# What it writes

Everything Workflow Coach creates or changes, when, and whether you're asked first.

## In your folder

| What | When | Asked first? |
|---|---|---|
| `CLAUDE.md` | Setup, after you approve the proposed setup. If `/init` already wrote one, setup keeps it and adds to it | Yes |
| The marker at the end of `CLAUDE.md` | With `CLAUDE.md`. Guide looks for it to know the folder is set up | Yes, as part of setup |
| An inbox folder (`raw/<source>/`) and a folder per area, each with a README | Setup, only for a home of ongoing work | Yes. Files move into the inbox only if the setup you approved said so, and each is checked to arrive unchanged |
| A folder for the deliverable, with a README holding its Plan, Canvas and Stage lines, and a row for it in the project README | Guide, when the plan is written. A one-off keeps those lines in `CLAUDE.md` instead | Part of the guide run |
| `design/contract.md` | Guide, for big work, recording the chosen design | Part of the guide run |
| Font files | Guide, when a design uses a font that has to be downloaded | Yes |
| How you like to plan | Guide, after you choose talk-it-through or canvas the first time, recorded in `CLAUDE.md` | You make the choice |
| `plan.md` | Guide, only when Claude Docs isn't available | Part of the guide run |
| A numbers check | Guide's build stage, only for work with numbers | Part of the guide run |
| `reviews/<date>-<quick or thorough>-<target>.md` | Check, when you run it on its own, and for every thorough review. Not for a quick review at a guide gate | No |
| `notes/people.md`, kept out of git | Only when you talk about the people around the work | Part of the conversation |
| `feedback/workflow-coach-<skill>-feedback-<date>.md`, and an `.html` copy if you want one | Only when you run `feedback` and choose to save the note | Yes |
| `.publish-copy/<page>/` | Publish's working copy, when it isn't kept in Claude's scratch space. Your originals are never edited | Part of the publish run |

## Git snapshots

Guide saves snapshots as it goes, without asking, starting with the first file it writes.

- **Outside a git repository**, guide runs `git init` in the deliverable's folder, or in your project folder for a one-off, with a `.gitignore` that keeps your source files out.
- **Inside a repository**, one card asks whether to work on a separate branch or "the way I already work", which means no commits. A separate branch is merged back into yours after you sign off. In a worktree the app made, guide uses that worktree's branch without asking.
- **On a Mac without the developer tools**, there are no snapshots.

Guide never pushes without asking and never rewrites history.

## Only if you approve a proposal for it

When setup reviews an existing folder, it writes its proposals in a Claude Doc, or in `setup-proposal.md` without Docs. It can propose these, and each is added only on its own yes, or when you ask for it.

- Agent files in `.claude/agents/`: a planner, a builder and a reviewer
- A quiet hook in `.claude/settings.json` that reports a check in one line
- `checks/check.sh`, with `checks/known.txt` for problems you've already accepted
- A research database, a sources list with a citation check, or a data-health dashboard, when your kind of work calls for them

## Outside your folder

| What | When |
|---|---|
| A Claude Doc, "<Deliverable> · Plan", with Plan and Decision log tabs | Guide's plan stage. Work that isn't visual gets its design in a tab here |
| A Design canvas, "<Deliverable> · Design" | Guide's design stage. A plan you shape on a canvas goes on a Whiteboard or a page of the Design canvas |
| A private Artifact on claude.ai | Publish, after your yes. Its link is recorded in the deliverable's README or `CLAUDE.md` |

## What it never does

- Move, rename or reorganize your files unasked
- Edit the originals when it publishes
- Commit or send a feedback note. It offers to add `feedback/` to `.gitignore`, only on your yes
- Share a published page or change who can see it

## In Claude Code itself

Installing adds the plugin's four skills and one hook that runs when Claude finishes each reply. See [How it works](how-it-works.md#after-each-answer-a-recap-then-the-next-card) for what the hook does, and [Install, update, remove](install.md) for where the files go.
