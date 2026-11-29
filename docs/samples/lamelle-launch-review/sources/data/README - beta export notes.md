# Synthesis beta exports: notes

*Ana Lucía Ferreira, Data · Wed Oct 14, 2026. Pulled from the warehouse this morning (export ran 06:00 ET). Ping me in #data-help if anything looks off.*

Everything here covers **every account with the Synthesis beta flag on**, Mon Aug 3 to the time of the export. Weeks run Monday to Sunday, Eastern time, and are labelled by their Monday.

## Files

**`synthesis_beta_accounts.csv`**: one row per account with the flag.
- `editor_seats`, `viewer_seats`: from billing at opt-in. Viewers are free.
- `csm_owner`: blank means no CSM (self-serve).
- `synthesis_turned_off`: date an admin switched Synthesis off, if they did. `notes` is copied from the CS tracker.

**`synthesis_beta_weekly_by_workspace_2026-08-03_to_2026-10-13.csv`**: one row per workspace per week.
- `editor_seats`: paid editor seats in the workspace that week. `synthesis_enabled_seats`: editor seats with Synthesis on (0 after an admin turns it off).
- `sources_connected`: number of connected evidence sources (support tool, call recorder, CRM notes, app reviews, survey tool, in-app feedback) at the end of the week.
- `active_users`: editors who ran Synthesis at least once that week.
- `runs`: Synthesis runs started.
- `briefs_created`, `briefs_shared`: briefs saved, and briefs shared with at least one other person.
- `brief_views_by_viewers`, `unique_viewers`: opens of shared briefs by viewer seats (not editors).
- `citation_flags`: briefs where someone clicked "this citation is wrong" at least once. One per brief, however many clicks.
- `inference_cost_usd`: our model-provider spend, allocated to workspaces by tokens used (Tobias's method).

**`synthesis_beta_user_weekly_runs.csv`**: one row per person who has ever run Synthesis. Runs per week, columns `runs_wk01_aug03` to `runs_wk11_oct12`. `job_title` is free text from profiles; some people never filled it in. People who never ran it aren't in this file (count them from `synthesis_enabled_seats`).

**`BI export - Synthesis retention by first-use week.csv`**: straight from the "Synthesis Beta" BI dashboard. Rows are cohorts by the week of someone's first run; `week_0` is always 100%; `week_n` is the share of the cohort who ran it again *n* weeks later. It's the same data as the user file, just pre-cut.

## Known issues
- The Corvantis "Merchant Experience" workspace was renamed "Merchant Experience (MX)" in September. Same workspace ID.
- A pipeline retry on Sep 21 may have written a couple of rows twice. I haven't had time to check. Dedupe on `week_start` + `workspace_id` if totals look high.
- Job titles are messy. Don't trust them for anything precise.
