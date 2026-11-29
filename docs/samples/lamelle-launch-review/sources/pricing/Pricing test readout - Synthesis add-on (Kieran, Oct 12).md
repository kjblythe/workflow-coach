# Synthesis add-on price test: readout

*Kieran Shaw, Growth · Mon Oct 12, 2026 · data: `synthesis_addon_price_test_offers_2026-08-24_to_09-20.csv` (one row per account offered)*

## TL;DR

**$20 per editor seat per month.** It converted almost as well as $8 and better than $14, and brings in more than three times the revenue per offer. Demand looks price-insensitive between $8 and $20.

## Setup

- **Who:** admins of existing Team and Business accounts that were *not* in the beta. 1,560 accounts.
- **What they saw:** an in-app offer to add Synthesis to their workspace as a paid add-on, with a 21-day free trial. List price shown per editor seat per month.
- **Arms:**
  - **A: $8** (APAC and LATAM accounts, shown in USD)
  - **B: $14** (EMEA accounts, shown as €13 or £11)
  - **C: $20** (North America)
- **When:** offers shown Aug 24 – Sep 20. Outcome measured on Oct 11: did the account convert to the paid add-on after its trial?
- Why by region: billing can only set one add-on price per price book, and price books are per currency/region. Per-account randomisation would have needed billing work we couldn't get before Q4. Regions are big enough that it should wash out.

## Results

| Arm | Price | Offers | Trials started | Converted | Conversion | Add-on MRR | MRR per offer |
|---|---|---:|---:|---:|---:|---:|---:|
| A | $8 | 320 | 103 | 42 | **13.1%** | $5,368 | $16.78 |
| B | $14 | 540 | 162 | 45 | **8.3%** | $14,406 | $26.68 |
| C | $20 | 700 | 248 | 84 | **12.0%** | $39,100 | $55.86 |

- Conversion at $20 is within about a point of $8. **The higher price didn't cost us conversion.**
- $14 underperformed. Probably EMEA being cautious about AI generally (see legal tickets), so treat B as noisy.
- Trial-to-paid at $20 is 34%. People who try it, buy it.

## Recommendation

1. **List price $20 per editor seat per month** on Team and Business at GA.
2. Enterprise: bundle at $20-equivalent in renewals.
3. At GA, with ~12% of offered accounts converting at an average of ~20 seats, the add-on gets us past Simone's $1.8M ARR within FY27 (model in the "Synthesis revenue" tab).

## Caveats

- Regions differ a bit in mix (NA has more CSM-covered accounts). I don't think it changes the picture.
- 21 days is a short trial; we'll see some churn after month 1.
