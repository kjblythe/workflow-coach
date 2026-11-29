<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/hero-dark.webp">
  <img alt="Workflow Coach, a Claude Code plugin. Claude works best with you. You work best with Claude. A terraced terrain with a rough dotted path across it and a smooth path lifted above, marked at Plan, Design and Build." src="docs/images/hero-light.webp">
</picture>

**Optimize your Claude Code workflow, and work with your agents to produce the best output possible.**

A Claude Code plugin for polished, production-ready decks, reports, surveys, one-pagers, sites, dashboards and short videos, whatever your skill level.

Claude isn't short on ability. It's short on what you know. Left to guess, it lands near the average of everything it has seen, and more rounds of feedback move a draft ***around that average***, rarely away from it.

Workflow Coach changes where Claude starts from. Before anything is made, it reads your files and asks what a good colleague would ask: who the work is for, what it has to do, what "good" looks like to you. When two of your sources disagree, it asks which to trust. These are often the ambiguities that lead to contradictions, drift and headaches later.

Every piece then gets a plan in a Claude Doc you can comment on line by line, a design you pick before anything is built, and a fresh review at each stage. Claude brings the craft and the execution. You bring your knowledge, your opinions and the final call.

It **is not** for quick answers. It's built to slow you down a little, because the detail that comes from that patience is what makes the best work. It needs a paid Claude plan. New to Claude Code? [Install it first](https://code.claude.com/docs/en/setup).

## Quick start

1. **Install it.** In Claude Code:

   ```
   /plugin marketplace add kjblythe/workflow-coach
   /plugin install workflow-coach@workflow-coach
   ```
2. **Make a folder and drop in whatever you're working from:** notes, data, briefs, transcripts, past decks.
3. **Open Claude Code in that folder and run `/guide` with what you need to make.** If the folder isn't set up yet, it sets it up first, after your yes.
4. **Already have a `CLAUDE.md` and a folder structure?** Run `/setup` to audit them. It changes only what you approve.

If another plugin has taken a short name, use the long form, such as `/workflow-coach:guide`.

## What it does

<table>
<tr>
<td width="33%" align="center" valign="top">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/mark-setup-dark.webp"><img alt="" src="docs/images/mark-setup-light.webp" width="240"></picture><br>
<b>Setup</b><br>
Sets up your folder for you and your work.
</td>
<td width="33%" align="center" valign="top">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/mark-questions-dark.webp"><img alt="" src="docs/images/mark-questions-light.webp" width="240"></picture><br>
<b>Questions</b><br>
Asks what a good colleague would ask.
</td>
<td width="33%" align="center" valign="top">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/mark-plan-dark.webp"><img alt="" src="docs/images/mark-plan-light.webp" width="240"></picture><br>
<b>Plan</b><br>
Plans in a Doc you comment on.
</td>
</tr>
<tr>
<td width="33%" align="center" valign="top">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/mark-design-dark.webp"><img alt="" src="docs/images/mark-design-light.webp" width="240"></picture><br>
<b>Design</b><br>
Designs before it builds.
</td>
<td width="33%" align="center" valign="top">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/mark-build-dark.webp"><img alt="" src="docs/images/mark-build-light.webp" width="240"></picture><br>
<b>Build</b><br>
Builds with helper agents and checks every number.
</td>
<td width="33%" align="center" valign="top">
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/mark-review-dark.webp"><img alt="" src="docs/images/mark-review-light.webp" width="240"></picture><br>
<b>Review</b><br>
A fresh review at every stage.
</td>
</tr>
</table>

## What working with it looks like

<img alt="A session in the Claude desktop app: the user answers a question card, Claude replies with a short recap under a bold lead, and the next question card appears on its own." src="docs/images/recap-then-card.gif">

After each answer, a short recap, then the next question comes by itself. The grey "Stop hook feedback" line between them is the plugin moving you on, not an error.

## What it makes

Samples made with Workflow Coach. Each began as a fictional brief and a folder of messy source files.

<a href="https://kjblythe.github.io/workflow-coach/samples/lamelle-launch-review/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/tile-lamelle-dark.webp"><img alt="A slide from the Lamelle launch review: a beam of light stopped by a wall of plates. Play live." src="docs/images/tile-lamelle-light.webp"></picture></a>

**Should Lamelle launch Synthesis in January?** A launch review built from customer interviews, survey answers and beta data. [Open the live deck →](https://kjblythe.github.io/workflow-coach/samples/lamelle-launch-review/) · [See the files it started from →](https://github.com/kjblythe/workflow-coach/tree/main/docs/samples/lamelle-launch-review/sources)

<a href="https://kjblythe.github.io/workflow-coach/samples/halvercombe-dashboard/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/tile-dashboard-dark.webp"><img alt="The Halvercombe branch dashboard: a summary sentence beside five figures. Play live." src="docs/images/tile-dashboard-light.webp"></picture></a>

**How are Halvercombe's eight branches doing?** A branch dashboard built from a year of weekly exports. [Open the live dashboard →](https://kjblythe.github.io/workflow-coach/samples/halvercombe-dashboard/) · [See the files it started from →](https://github.com/kjblythe/workflow-coach/tree/main/docs/samples/halvercombe-dashboard/sources)

<a href="https://kjblythe.github.io/workflow-coach/samples/halvercombe-board-pack/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/tile-board-pack-dark.webp"><img alt="A slide from the Halvercombe board pack: Saturday visitors as spheres in glass tubes. Play live." src="docs/images/tile-board-pack-light.webp"></picture></a>

**What should Halvercombe's trustees decide?** A board pack from the same library service: the year in review and four decisions. [Open the live deck →](https://kjblythe.github.io/workflow-coach/samples/halvercombe-board-pack/) · [See the files it started from →](https://github.com/kjblythe/workflow-coach/tree/main/docs/samples/halvercombe-board-pack/sources)

## Who it's for

Designers, researchers, product managers, analysts: anyone whose work ends in something people will read, open or sit through. You don't need to be a developer. It explains technical terms as they come up and asks mostly multiple-choice questions.

It's not for changing an app's code.

## How it works

All work, a one-pager included, goes through three stages. Each ends with a review by an independent agent, then your yes.

1. **Plan:** a short plan in a Claude Doc you comment on.
2. **Design:** two or three directions on a canvas. You pick one.
3. **Build:** every number traced to its source. You try it yourself, and that's the sign-off.

## The four skills

| Command | What it does |
| --- | --- |
| `/setup` | Gets your folder ready: reads your files, asks about you, and writes a `CLAUDE.md` that lists what to watch out for in them. |
| `/guide` | Takes one piece from first idea to sign-off, or picks up one under way. |
| `/check` | A fresh review of any plan, design or build: at most five findings that matter, each with evidence. |
| `/publish` | Puts a finished page on a private claude.ai link. A deck plays as a real presentation from that link, presenter view included. |

## Good to know

- **You need** a paid Claude plan (Pro, Max, Team or Enterprise), signed in with your Claude account. The design stage uses Claude's Design canvas, which an admin on a Team or Enterprise plan can turn off.
- **It costs** more time and more of your plan's usage than asking Claude directly, because it asks questions and reviews every stage.
- **It leaves** a `CLAUDE.md`, a folder for each piece of work, and snapshots so a bad edit can be undone. Plans and designs are private pages in your Claude account. It never shares, pushes or changes your settings without asking.
- **It runs** in Claude Code only.
- **On your machine,** one script runs without being asked: a Stop hook, after each of Claude's replies. If the reply ends on a "Next card" line, it tells Claude Code to carry on; otherwise it does nothing. It reads only that reply and the end of the session's log, writes nothing and makes no network calls.
- **It reads** your folder, and `/setup` also reads your `~/.claude/CLAUDE.md` and the names of your agents and skills. `/guide` starts with about 8,000 words of instructions, and up to about 12,000 once it has read the playbook for your kind of work. Anything else a skill runs goes through your Claude Code permissions.
- **Feedback:** run any skill with `feedback` (such as `/guide feedback`) for a ready-made note to paste into a [GitHub issue](https://github.com/kjblythe/workflow-coach/issues).
- **License:** MIT. Not affiliated with or endorsed by Anthropic.
