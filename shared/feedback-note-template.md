# Feedback on Workflow Coach /{{skill}}

| | |
|---|---|
| Skill | workflow-coach:{{skill}} |
| Version | {{version or "unknown"}} |
| Mode used | {{mode or "default"}} |
| Date | {{Month D, YYYY}} |
| Runs this session | {{N}} |

## Answers

1. **How useful was it this time?** {{answer}}
2. **Where did it feel slow?** {{answer(s)}}
3. **Did anything break or act oddly?** {{answer(s)}}
4. **Would you run it again for your next piece of work?** {{answer}}
5. **Was any question confusing?** {{answer(s)}}
6. **{{skill-specific Q6 as asked}}** {{answer, or "Not asked: no gate or review fired"}}
7. **{{skill-specific Q7 as asked}}** {{answer}}
8. **What one thing would you change?** {{option chosen, or "Other (see comment)"}}

## Process facts (filled in by Claude from the session)

- **Where it ran:** {{surface}} · permission mode {{mode}} · model {{model}}
- **Stages reached:** {{stage names in order}}. Ended on **{{stage}}**: {{finished / user stopped / error / session ended}}.
- **Turns per stage:** {{stage: N turns, ...}} · Minutes: {{figures, or "not measured"}}
- **Gates:** {{gate name: outcome, ... or "None fired"}}
- **Reviews:** {{ran / cancelled by user / cancelled by skill / not offered}} · findings {{N blocking, N should fix, N minor}} · user accepted {{N}}, rejected {{N}}, left open {{N}}
- **Stuck points:** {{question or step name: signal, ... or "None seen"}}
- **Errors:** {{tool: kind of error, ... or "None"}}
- **Fallbacks:** {{missing tool: what was used instead, ... or "None"}}

## Comment

{{The user's own words from Q8 "Other", after the self-check, or "None"}}

---

*This note does not contain any project content, file names, data, or names of people or clients. It
describes how the skill behaved, and the user read it before it was saved.*
