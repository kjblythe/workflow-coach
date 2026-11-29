# Synthesis beta: support tickets, weeks 1–10

*Jonah Pell, Support Operations · Thu Oct 15, 2026 · tickets tagged `synthesis-beta`, Aug 3 – Oct 11. Customer accounts only (internal and QA tickets removed). Categories are our standard support taxonomy.*

## Headlines

- **187 tickets** from 61 of the 104 beta accounts. Median first response 3h 10m; median resolution 1.9 days.
- **Top category: Setup / connecting sources (34).** Mostly Team and smaller Business accounts that didn't realise Synthesis only reads what's in the workspace, or couldn't connect their support or call tool.
- **One Sev-1:** Tarrow Freight. Ticket filed Aug 20, raised to Sev-1 on Aug 27. A brief merged feedback from two of their customers and attributed quotes to the wrong one; a number from it ("34% of enterprise carriers") ended up in their exec planning deck. Escalated to Amara and Tobias the same day. Root cause: theme merging across accounts with near-identical names. Fix in progress (target: before GA). Tarrow turned Synthesis off on Sep 3.
- Volume peaked in weeks 2–3 (setup) and again in week 5 (after the "connect your sources" nudge email on Aug 31).

## By category

| Category | Tickets | Team | Business | Enterprise | Notes |
|---|---:|---:|---:|---:|---|
| Setup / connecting sources | 34 | 13 | 16 | 5 | "Where does it get its data from?" Support tool and call-recorder connectors most asked about |
| Accuracy – wrong or misattributed citation | 31 | 1 | 15 | 15 | Quote linked to the wrong item or the wrong customer; citation points to the top of a long transcript |
| Accuracy – other | 27 | 2 | 12 | 13 | Invented or unsupported numbers ("34%", "most customers"); paraphrase shown as a quote; sarcasm read literally |
| Sharing with viewers / permissions | 22 | 1 | 9 | 12 | Viewers can't comment; briefs shared outside the workspace show "no access" |
| Performance / timeouts | 19 | 0 | 6 | 13 | Runs over large workspaces (5,000+ items) take 2–4 minutes or time out |
| Data privacy, legal, DPA | 18 | 1 | 9 | 8 | Which model provider, where data is processed, retention. 11 of 18 from EMEA |
| Feature requests | 16 | 3 | 7 | 6 | Export to slides/PDF, scheduled runs, segment filters |
| Pricing / billing questions | 11 | 3 | 6 | 2 | "Will this cost extra?" Mostly after the pricing test went live for non-beta accounts |
| Bug – UI | 9 | 0 | 5 | 4 | |
| **Total** | **187** | **24** | **85** | **78** | |

## By week

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Tickets | 14 | 26 | 25 | 17 | 27 | 19 | 16 | 15 | 14 | 14 |

## Things worth knowing

- Accounts with a CSM file tickets through their CSM, so Enterprise numbers above undercount what CSMs handled directly. Bree estimates "another 20 or so" accuracy conversations that never became tickets.
- "Accuracy – other" includes a cluster of **paraphrases shown inside quote marks.** Customers find these more upsetting than a wrong link, because they look like evidence.
- Several Business admins asked whether they could **turn Synthesis on for only some editors.** Not possible in beta.
- Four EMEA accounts asked for the AI subprocessor list in writing. Legal (Dev) is drafting an addendum; not ready yet.

*Raw ticket export: support tool › Saved views › "synthesis-beta all". Ask me if you want it as a CSV.*
