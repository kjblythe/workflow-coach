# Synthesis: PRD (excerpt)

**Owner:** Amara Osei (PM, Synthesis) · **Design:** Theo Marchetti · **Eng lead:** Rafael Quintero · **ML platform:** Tobias Brandt
**Status:** v1.4, approved for beta · last edited Jul 9, 2026
*Excerpt: sections 1–3 and 6–8. Full doc on the wiki (Product › Synthesis › PRD).*

---

## 1. Problem

Product teams collect more evidence than they can read. A typical Business workspace takes in 300–900 new feedback items a month (support tickets, call notes, in-app feedback, app reviews, survey verbatims) on top of interview notes and research. Today our customers tag it by hand, if at all. In our 2025 customer research, PMs said the hardest part of their week was "turning a pile of feedback into something I can take into a planning meeting" (14 of 19 interviews).

Inbox and auto-tagging (shipped 2025) help people *sort* evidence. Nothing helps them *make sense of it*.

## 2. What Synthesis does

Synthesis reads the evidence in a workspace and drafts:
- **Themes:** clusters of related evidence, each with a name, a short description, a count and the source items behind it.
- **Opportunity briefs:** a one-page write-up of a theme (who is affected, what they said, how often, what it might be worth) with a citation on every claim, linking back to the source item.

People run it on demand (a "run") over a scope they choose: a time window, a set of sources, a tag or a customer segment. Briefs can be edited, saved and shared with anyone in the workspace, including viewers.

**Non-goals for v1:** writing roadmaps or making prioritization calls; reading anything outside the workspace; automatic runs on a schedule (v2).

## 3. Who it's for

Primary: PMs and researchers in workspaces with a steady flow of evidence. Secondary: designers and PMMs who prep for critiques and launches. Readers: the stakeholders who receive briefs (often viewers, who don't pay for a seat).

---

## 6. Beta plan

- **Who:** 150 customer accounts invited (mix of Team, Business and Enterprise; NA, EMEA, APAC). Opt-in by an account admin. Synthesis is switched on for every editor seat in the opted-in workspaces. Plus our own workspaces for dogfooding.
- **When:** 10 weeks, Mon Aug 3 – Sun Oct 11, 2026.
- **Price during beta:** free.
- **Research:** in-app survey in weeks 7–9; 6–8 customer interviews (Theo, Mei); support tickets tagged `synthesis-beta`.
- **Pricing:** a separate add-on price test with non-beta accounts (owner: Kieran Shaw, Growth). See section 8.

## 7. Success metrics

All metrics are measured on **customer workspaces only** (exclude Lamelle-internal, QA and demo workspaces).

| Metric | Definition | Target | When |
|---|---|---|---|
| **Weekly active rate** (primary) | Editor seats with Synthesis enabled that ran it at least once in the week ÷ editor seats with Synthesis enabled | **≥ 30%** | Beta week 8 (Sep 21–27) |
| 4th-week retention | Of people who ran Synthesis for the first time, the share who ran it again in their 4th week | ≥ 40% | Rolling |
| **Citation accuracy** (guardrail) | Briefs with at least one citation flagged as wrong by a user ÷ briefs created | **< 2%** | Every week |
| Cost to serve (guardrail) | Inference cost ÷ enabled editor seats, per month | ≤ $4 per seat per month | End of beta |
| Reach | Viewers who opened a shared brief | Tracked, no target | |

**Launch bar (agreed with Helena, Jul 8):** we launch broadly only if the primary metric and the guardrails are met. If not, we come back with a recommendation to change or narrow the launch.

## 8. Pricing hypothesis

Synthesis becomes a **paid add-on per editor seat** on Team and Business at general availability (GA). Enterprise: negotiated, probably bundled. Viewers stay free.

The price test (Aug 24 – Sep 20) will compare three list prices: **$8, $14 and $20 per editor seat per month**. Pick the price that maximizes add-on revenue without hurting conversion.

**Open questions (as of Jul 9):**
1. Per seat or per workspace? Value may accrue to viewers, who don't pay.
2. What do we do about very heavy use (e.g. a two-person research team running Synthesis all day)?
3. Do we need an AI data-processing addendum for EU customers before GA? (Legal: Dev Raman)
4. GA date: tied to FY27 pricing changes (Feb 1). Earliest realistic GA: late January 2027.
