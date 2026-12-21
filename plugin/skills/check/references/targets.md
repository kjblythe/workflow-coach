# Targets: what gets reviewed

## Resolving a named target

- **A path** (file or folder): review it. A folder means the deliverable in it; its README names what's in
  scope.
- **A Claude Doc** (a link, or a title the session or a README mentions): read it with the Docs tools,
  list its tabs, and take the tab the user named. "The plan" with no tab named means the tab holding the
  plan; when unclear, ask with the tabs as options.
- **Words** ("the board summary"): match them against the folder's README tables, the Docs this session
  touched, and file names. One clear match: take it and say so in the announcement. Several: ask with
  them as options. None: say what you looked for and ask.
- **A built page, deck or film:** the folder that holds it, plus how it runs (its README says; often a
  local preview or an HTML file opened in a browser).

## Finding recent changes (for a bare `/check`)

Look, in this order, and offer up to three of the most recent:

1. **This session's own work:** Docs it created or edited, files it wrote, a build it ran.
2. **The folder:** with git (and, on a Mac, developer tools: SKILL.md, Before your first reply), `git status --short` and the last few commits; without git, files changed in
   the last day, newest first (`find . -type f -mtime -1 -not -path '*/.git/*' -not -path '*/reviews/*'`).
   Skip `raw/` and other inbox folders: incoming material is checked by the work's checks, not reviewed.
   When files share the same time, offer the deliverable the README names first, then its other
   outputs; inputs (a brief, rules, references, raw data) and `.claude/` tooling are never offered as
   targets on their own.
3. **Docs linked from the README or `CLAUDE.md`** that changed since the last saved review of them.

Each option's description says what it is in plain words; every review is quick unless the user asks for thorough.
When nothing changed recently, offer the deliverables the README lists, with a quick review each, and say
in one line that nothing changed recently.

## Giving a Doc to the reviewer

When the folder holds only a copy of a Doc's tab (a `plan.md` the README says mirrors the Doc), review
the copy and say under Not checked that it may differ from the live Doc.

The reviewer works from files. Export the tab under review to Markdown in your scratch folder with the
Docs `export` tool; where a finding must name a block, the Docs `read` of the tab keeps each block's id
beside its text. Never retype a Doc into a file by hand: a retyped copy drifts from the real one. Export the Decision log tab the same way, at a plan gate the Quality bar and Build tracker
tabs too. Name both paths in the brief. The reviewer may also read
the Doc itself if it has the Docs tools.

## A part of the work

When the user names one piece (a passage, a beat, a board, a component), the brief gives the reviewer
that piece with the whole tab or section around it, because a piece is read in its full context.
