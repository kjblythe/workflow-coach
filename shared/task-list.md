# The stages, in the task list (shared by the setup and guide skills)

Claude Code shows a task list in the chat as you work (the plan or to-do list the app draws above your
replies). The skills put their stage list there: three to five short items in plain words, never the
work's content, never a to-do list the user asks for.

- **Start it** once the skill knows its stages: setup's stages, or guide's stages once it knows
  what's being made.
- **Mark each item** in progress when it starts and done when it finishes (for guide, when its gate
  passes). Keep the order and wording.
- **Finish it** when the flow ends: everything done, or, when the flow stops early (a one-off switching
  to setup's light mode, the user stops), cleared.
- **Resuming** in a new session: write it again with the done items marked.

In chat, don't repeat the list or announce each tick; the list shows it. Nothing is written to a file for
it.
