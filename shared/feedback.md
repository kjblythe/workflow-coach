# Feedback mode (shared by every Workflow Coach skill)

Follow this file when the user runs `/<skill> feedback` (or the long form, `/workflow-coach:<skill> feedback`) for any
Workflow Coach skill.
The calling skill is "the skill" below; `<skill>` is its short name (`setup`, `guide`, `check` or `publish`).

**What this mode makes:** a short note, about two minutes of the user's time, that tells the skill's
author how the skill behaved: what helped, what was slow, what broke. The user reads it, saves it in
their project folder and posts it as an issue on the plugin's public page (step 7). Claude never sends
it.

**The one rule that overrides everything else:** the note describes the skill, never the user's work.
No project content, file names or contents, data, people, clients, products or topics. When in doubt,
leave it out.

## Words to explain to the user

Use plain language. If you use one of these words, explain it in one sentence the first time:

- **Stage:** one of the named steps the skill moves through, in order.
- **Gate:** a check the skill runs that can stop the work until something is fixed or you say go ahead.
- **Review:** a second look at the work by a separate Claude helper that did not do the work itself.
- **Fallback:** what the skill does when a tool it prefers is not available.

## Steps

1. **Collect process facts silently** from this session (below). Do not ask the user for them.
2. **Round 1:** four shared questions in one call.
3. **Round 2:** up to three skill-specific questions plus the closing question, in one call.
4. **Draft the note** from `feedback-note-template.md` (same folder as this file).
5. **Self-check** the draft and remove anything that describes the user's work.
6. **Show the user the whole note** and ask how to save it. Save only after they say yes.
7. **Tell them where it is** and how to post it as an issue.

Open with one line, no more: "Two quick rounds of questions, about two minutes. I'll fill in what
happened from this session, and you'll see the whole note before it's saved."

## 1. Process facts (filled by Claude from the session)

Read back through this session for the most recent run of the skill. If it ran more than once, use the
latest run and say "Runs this session: N". If the conversation was compacted and you cannot see the
whole run, write "partial (session was compacted)" next to the facts you could not see.

**If the skill did not run in this session**, write "Not available: feedback was run in a new session"
under Process facts, and in Round 1 replace the "anything break" question with "How far did you get?"
(options: the skill's stage names, up to four). Do not open old transcript files to recover the facts.

### What may go in (only these)

| Fact | Form |
|---|---|
| Skill, version, mode | Skill name; version from the calling skill's `SKILL.md` frontmatter (`metadata.version` or `version`), else "unknown"; the mode or argument used, only if it is one of the skill's own fixed words (never free text the user typed after it) |
| Where it ran | Claude Code surface if known (terminal, desktop app, IDE); permission mode (default, auto, plan); model name |
| Stages | Each stage reached, by the skill's own stage name; the stage it ended on; how it ended: finished, user stopped, error, or session ended |
| Gates | Each gate that fired, by the skill's own gate name, with its outcome: passed, blocked then fixed, overridden by the user, or skipped |
| Reviews | Each review: ran, cancelled (by whom: user or skill), or not offered. Counts of findings by severity, and how many the user accepted, rejected or left open. Counts only |
| Stuck points | The skill's own question or step where a stuck signal happened (list below), and the signal |
| Time | Turns per stage (a turn is one user message and Claude's reply). Minutes only when timestamps are visible in the session; otherwise write "not measured". Never estimate minutes from nothing |
| Errors | The tool name and the kind of error: permission denied, tool not available, timeout, failed command, unexpected output. Never the error message text, which can carry paths and names |
| Fallbacks | Which preferred tool or optional skill was missing and what was used instead (for example: "AskUserQuestion not available; numbered options in chat") |

**Stuck signals:** the user asked what a question meant; picked "Other" or answered outside the options;
Claude asked the same thing twice; the user went back to change an earlier answer; the user corrected
Claude; one step took more than three back-and-forth turns; the user said skip or stop.

### What never goes in

- Anything about the work: its topic, goal, domain, findings, wording, data, numbers from it, or what
  was built or reviewed.
- File and folder names, paths, URLs, repository or branch names, document titles.
- Names of people, teams, clients, companies, products or projects (except the skill's own name).
- The user's answers to the skill's own questions. Say only that a question was answered, skipped or
  answered with "Other".
- The text of review findings or gate messages. Their names and counts only.
- Anything about the user as a person: role, experience, intent, mood, what they "were trying to do".
  Their own ratings in this interview are the only opinions in the note.
- Quotes from the session, except the user's closing comment written for this note.

## 2. Round 1: shared questions

Ask these in one AskUserQuestion call (four questions). Where a session fact is relevant, mention it in
the question so the user doesn't have to remember (for example: "I saw one error during the review stage;
it's already in the note.").

| # | Question | Options | Multi-select |
|---|---|---|---|
| 1 | How useful was `/<skill>` this time? | Very useful · Somewhat useful · Not much · It got in the way | No |
| 2 | Where did it feel slow, if anywhere? | Pace was fine · The opening questions · The checks and reviews · Waiting on long steps | Yes |
| 3 | Did anything break or act oddly? | No · An error stopped it · It did something I didn't ask for · It lost track of where we were | Yes |
| 4 | Would you run it again for your next piece of work? | Yes, as it is · Yes, with changes · Only for some kinds of work · No | No |

For the setup skill, option 2 of question 2 reads "The setup questions"; for check, "Choosing what to
review"; for publish, "Finding the page".

## 3. Round 2: skill-specific questions and the closing question

One AskUserQuestion call, four questions: Q5 and Q6 (shared, wording per skill), Q7 (per skill), Q8
(closing). Skip Q6 if no gate or review fired, and say so in the note.

**Q5: Was any question confusing?** Build the options from the session: up to three of the skill's own
questions that showed a stuck signal, named by the skill's wording of the question (not the user's
answer), plus "None were confusing". With no stuck signals, use: "None were confusing" · "One or two
were unclear" · "The options didn't fit my case". Multi-select.

**Q6 and Q7 by skill:**

| Skill | Q6 | Options | Q7 | Options |
|---|---|---|---|---|
| setup | Did any gate or check feel like noise? (Name the gates that fired.) | None did · One or two did · Most did · I didn't notice any | Did the setup fit the way you already work? | Fits well · More structure than I need · Missing something I need · Changed things I didn't expect |
| guide | Did any checkpoint feel like noise? (Name the gates or reviews that fired.) | None did · One or two did · Most did · I didn't notice any | Was the guidance pitched right? | About right · Too basic · Too much at once · Too vague to act on |
| check | Did the review flag things that didn't matter? | No, it was focused · A few minor ones · Many minor ones · It missed what mattered | How accurate were the findings? | Mostly right · Some were wrong · Missed real problems · Hard to tell |
| publish | Did any check feel like noise? (Name the gates that fired.) | None did · One or two did · Most did · I didn't notice any | Did the published page match what you made? | It matched · Something looked different · Something was missing · I haven't opened it |

**Q8 (closing, always): What one thing would you change?** Options: "Nothing, keep it as is" · "Fewer
questions" · "Explain more as it goes". Add to the question text: "Or pick Other and say it in your own
words." The "Other" answer is the note's open comment.

### Fallback when AskUserQuestion is not available

Ask each round as one chat message with numbered questions and lettered options, and ask the user to
reply in one line (for example `1b 2a 3a 4a`). Add "e) Other: say it in your own words" to every
question. Note the fallback under Process facts.

## 4. Draft the note

Fill `feedback-note-template.md`. Answers are copied as the option text the user chose. Process facts
follow the table in section 1. Leave a section heading in place with "None" rather than deleting it, so
notes from different people line up.

## 5. Self-check before showing the note

Read the draft line by line and remove or rewrite any line that fails one of these. The rules apply
only to text filled in from the session or the user. The template's fixed text (its headings, labels,
`/<skill>`, the closing italic line) and the skill's own question wording and option labels copied
into it stay as written.

1. **Capitalized words.** Each one must be the skill's name, a stage or gate name from the skill's own
   files, a tool name (AskUserQuestion, Bash, Write), Claude, Claude Code, or a month.
   Anything else is likely a name: remove it.
2. **Paths and links.** No `/`, `\`, `~`, `http`, `@` or file extensions (`.md`, `.csv`, `.pptx`).
3. **Numbers.** Only counts, turns, minutes, version numbers and the date.
4. **The user's words.** No phrase from the user's messages in this session, except their Q8 comment.
5. **The open comment.** If the user's Q8 comment names their work, data, people or clients, don't
   change it silently. Show a version with those parts replaced by `[removed]` and ask which to keep
   during step 6.
6. **Error lines.** Tool name and kind of error only.
7. **Tool names.** Only Claude Code's own tools by name. A connector's or another plugin's tool (its name
   often carries a company or product) is written as "a connector tool".

If a line can't be fixed without losing its point, remove it. A shorter note is fine.

## 6. Show the note, then save

Print the whole note in chat, then ask (AskUserQuestion, one question): "Save this note?"

- Save it (Markdown)
- Save it as Markdown and a web page
- I want to change something first
- Don't save it

On "change something", apply the edit, run the self-check again, and show the note again. On "don't
save", stop and say nothing was written.

**Where:** `feedback/workflow-coach-<skill>-feedback-<YYYY-MM-DD>.md` in the project folder (the session's working
directory). Create `feedback/` if it doesn't exist. If the file exists, add `-2`, `-3`. The web page
version uses the same name with `.html`: one self-contained file, inline styles only, no scripts, no
links to outside files, same content as the Markdown.

**Git:** if the project folder is a git repository, don't commit the note. Say once that `feedback/` is
not tracked, and offer to add it to `.gitignore`; change `.gitignore` only if the user says yes.

## 7. Close

One short message: the file path, then "To send it, open a new issue at
https://github.com/kjblythe/workflow-coach/issues (it needs a free GitHub account) and paste the note in. It says how the skill behaved, not what
you worked on. Anyone can read issues there, so look it over once more before you post." Then stop;
don't resume the skill's own work.
