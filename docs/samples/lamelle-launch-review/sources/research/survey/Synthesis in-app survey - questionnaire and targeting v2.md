# Synthesis in-app survey: questionnaire and targeting

**v2 · Theo Marchetti and Mei Tanaka · signed off by Amara Sep 9, 2026**
Live **Mon Sep 14 – Sun Oct 4** (beta weeks 7–9). Export pulled Fri Oct 9.

## Why

Hear from people who have used Synthesis enough to have a view: what it's good for, how much they trust it, what they'd change, and whether they think it's worth paying for. Feeds the launch review and the GA backlog.

## Targeting

- **Who sees it:** anyone in a workspace with the beta flag who has **run Synthesis at least 3 times in the last 14 days** (property `synthesis_runs_14d ≥ 3`). We picked engaged users on purpose, so answers come from people who know the feature.
- **Where:** a slide-in panel the next time they open a brief. Shown once per person; dismissing counts as seen.
- **Accounts:** all accounts with the beta flag (same audience as the beta).
- **Expected volume:** ~400–600 responses.
- No incentive. Anonymous to the team except for the account and workspace properties the survey tool attaches.

## Questions

**Q1. What best describes your role?** *(single choice)*
Product manager · Product designer · UX researcher · Engineer · Product marketing · Data / analytics · Customer success · Other

**Q2. How often have you used Synthesis in the last two weeks?** *(single choice)*
Every day · A few times a week · About once a week

**Q3. Overall, how satisfied are you with Synthesis?** *(1 = very dissatisfied, 5 = very satisfied)*

**Q4. Roughly how much time did Synthesis save you last week?** *(single choice)*
None · Less than 1 hour · 1–2 hours · 2–4 hours · 4–8 hours · More than 8 hours

**Q5. Before sharing a Synthesis brief, how often did you need to correct it?** *(single choice)*
Never · Rarely · Sometimes · Often · Always · I haven't shared a brief yet

**Q6. What do you use Synthesis for?** *(select all that apply)*
Summarize interviews or calls · Find themes in feedback · Draft opportunity briefs · Prepare for roadmap or planning · Answer a stakeholder's question · Compare customer segments · Other

**Q7. How would you feel if you could no longer use Synthesis?** *(single choice)*
Very disappointed · Somewhat disappointed · Not disappointed

**Q8. Which comes closest to your view?** *(single choice)*
Should be included in our current plan · Worth paying extra for · Not worth paying extra for · Not sure

**Q9. How likely are you to recommend Synthesis to a colleague?** *(0–10)*

**Q10. What's the one thing you would change about Synthesis?** *(open text, optional)*

**Q11. Anything else you'd like the team to know?** *(open text, optional)*

## Export columns added by the survey tool
`Response ID`, `Submitted (ET)`, `user_id`, `account_id`, `account_name`, `workspace_id`, `plan`, `region`, `synthesis_runs_14d` (at the moment the survey was shown).

## Change log
- **v1 (Sep 2):** first draft, 14 questions.
- **v2 (Sep 9):** cut "Which other tools do you use?", "How did you hear about Synthesis?" and a second NPS-style question about Lamelle overall. Q8 wording softened (was "Would you pay $X for this?"; Kieran asked us not to show prices while his test is running).
- **Sep 10–11:** QA tested the panel in production from the QA workspace. *Those test responses need deleting from the export (RQ).*
