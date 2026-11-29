# What you need

## To start

- **Claude Code.** Workflow Coach is a Claude Code plugin. Question cards and the app's next-step box appear where the app supports them; otherwise Claude asks with numbered options or a card.
- **A folder of your files.** Notes, exports, emails, anything. Claude reads them itself.

## Tools it uses when they're there

Each of these is optional. When one is missing, Claude uses the alternative in the last column.

| Tool | What it's for | Without it |
|---|---|---|
| Question cards | Answering by picking options | Numbered options in chat |
| Claude Docs | The plan you comment on | A Markdown file, `plan.md`, with comments as `>> note` lines |
| Design canvas | The two or three design directions | No alternative is set out; guide expects it for visual work |
| Whiteboard | Shaping a plan on a canvas | A page on the Design canvas |
| Slides | Presentations you need as PowerPoint | An interactive HTML deck |
| Motion | Short videos | An HTML animation |
| Dashboard | Dashboards | A script-built HTML page |
| Artifacts | `/workflow-coach:publish` | Publish says it isn't available and stops |

## On your computer

| What | Used for | Without it |
|---|---|---|
| Python 3 | Publish's page check, the deck's checks and some setup templates | On a Mac without the developer tools, publish checks the files by reading them. The deck's checks and the database and citation checks don't run |
| Git | Snapshots as guide works | On a Mac without the developer tools, no snapshots |
| Chrome, Edge or Chromium | Rendering pages to check them, such as at phone width | Publish's phone-width check becomes a note, and the deck's checks don't run. Set `CHROME=` to point at a browser in another place |
| Node 22 or later | Only the interactive deck's two-window check | That one check doesn't run |
| macOS | Only the deck's `present.sh`, which opens a deck for presenting | Open the deck's page in a browser yourself |

## For people you share with

Pages made with `/workflow-coach:publish` are private claude.ai pages. People you share one with sign in to claude.ai to view it.

## Not stated

The plugin doesn't say which Claude plan you need, and doesn't claim Windows support or test on it.
