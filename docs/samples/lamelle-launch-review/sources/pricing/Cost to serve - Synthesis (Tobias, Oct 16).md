# Synthesis: cost to serve

*Tobias Brandt, Staff Engineer, ML Platform · Fri Oct 16, 2026 · for Simone, Helena, Amara, Kieran, Theo*

Short version: **beta inference cost was about $2.16 per enabled seat per month, against a guardrail of $4.** At $14 or $20 per seat, gross margin on the add-on is comfortably above 80%. A few caveats below that matter more than the average.

## What we spent

| | 10 weeks (Aug 3 – Oct 11) |
|---|---:|
| Model provider invoices, Synthesis project | **$24,804** |
| Runs | 92,020 |
| Cost per run (blended) | $0.27 |
| Enabled seats (average across the 10 weeks) | 4,983 |
| **Cost per enabled seat per month** | **$2.16** |

*Cost per seat per month = total ÷ (seat-weeks) × 52 ÷ 12. Seat-weeks are summed from the weekly export. Same numbers as `inference_cost_usd` in the export, which Ana Lucía allocates from our invoice by tokens used.*

Cost per run depends almost entirely on **how much evidence is in scope.** A run over a small workspace with one source costs a few cents. A run over a year of call transcripts and tickets can cost $2–3.

## Caveats (please read these)

1. **Cost follows usage, not seats.** The average hides a long tail. A handful of research-heavy workspaces with few editors run Synthesis over very large corpora many times a day. Per editor seat, those cost far more than any of the prices we tested. A flat per-seat price means our heaviest users are our least profitable, and the beta was too small to say how many of them there will be at GA.
2. **Beta usage is not GA usage.** Only about a third of enabled seats ever ran Synthesis. If GA onboarding works and that doubles, cost per seat roughly doubles too. Still under $4 on average, but closer than it looks.
3. **We didn't enforce limits.** The beta had a soft cap of 60 runs per person per day. Nobody came close. The heaviest user by far is our own QA workspace, which runs regression suites every night (that's nearly half of the 92,020 runs; the cost is small because the test fixtures are tiny).
4. **Model pricing.** In Q1 we plan to move routine runs to a smaller model. On our evals that cuts cost per run by about 35% with a small drop in citation accuracy, which given the Tarrow incident I don't want to trade without a decision. I've assumed today's prices throughout.

## What I'd want at GA

- A **fair-use limit** (runs or tokens per workspace per month) whatever the price model, with a clear upgrade path.
- **Per-workspace cost visibility** for us, so we can see the tail building before it shows up on the invoice.
- If we go per seat, a minimum or a usage-based component for workspaces with very few editors.

Happy to go through the per-workspace breakdown with anyone. It's all in the weekly export.
