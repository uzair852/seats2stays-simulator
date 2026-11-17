# Review notes: independent re-derivation

## How to reproduce

Run `cd work && python3 review.py`. It writes `../results.json` with all 114 keys, plus `work/alt_results.json`, which holds the diagnostics and alternative readings quoted below.

- **Run time.** About 42 s from a cold start: 16 s to read the Excel files into `work/cache/*.pkl`, then about 25 s of computation, mostly the 2,000-draw bootstrap. A warm run takes about 25 s.
- **Determinism.** The bootstrap seed is fixed at 20261010, so repeated runs give identical output. I re-ran everything from scratch (deleting the cache) and got a byte-identical `results.json`.
- **`check.py` (about 1 s).** This recomputes 31 of the keys from the raw files through a separate code path. It uses no grid machinery, uses explicit month-dummy OLS instead of demeaning, and joins the forecast files with dicts. All 31 agree to 1e-6.
- **`robust.py` (about 25 s).** This produces the robustness variants quoted below and saves them to `work/robust_results.json`.

**Formats:**
- Dates are `YYYY-MM-DD`.
- The month keys `eps_first_month` / `eps_last_month` are written `YYYY-MM` (`"2024-01"`, `"2025-05"`). As full dates they would be 2024-01-01 and 2025-05-01.
- claims.md gives no key for "that month" in Q13, so I added `rooms_month` = `"2026-03-01"`.

## Data checks and surprises (all files)

**Hotel files**
- **International train file.** 58,622 rows, 45 nationalities, 1 Jan 2022 – 31 Jul 2025. There are no duplicate (nationality, date) pairs. `Guests` is always reported (minimum 10, never blank), so every train-file row is a target row. Check-ins are never 0. There are 5,202 values in 1–9 and 262 blanks. Guests ≥ check-ins on every row.
- **International test file.** 9,202 rows, the same 45 nationalities, 1 Aug 2025 – 28 Feb 2026. It has no values in 1–9 and only 2 blanks. Small values seem to have been dropped as missing rows (338 absent cells) rather than blanked. Suppression therefore looks different between train and test. The fill value of 6 covers both cases, as the rule intends.
- **Domestic files.** One row a day, 1,308 + 212 days, no gaps.

**Data dictionary**
- It does not match the files:
  - It lists `Guests` in the international test file, but there is none.
  - It says the flight data is monthly with `Average Weekly Frequency` mostly `*`. In fact the rows are daily from 1 Jan 2023, and that field is populated on every daily row. Only the 1,213 monthly rows dated before 2023 are blank.

**Flight file**
- **Shape.** 117,608 rows: 1,213 monthly rows (2022, all dated the 1st) and 116,395 daily rows covering all 1,155 days from 1 Jan 2023 to 28 Feb 2026. There are no duplicate (date, country, city, airline) rows.
- **Identities that hold:**
  - `Total PAX = Total P2P + Total Transfer + Total Transit` holds on every daily row.
  - `Load Factor = Total PAX / Total Seats` holds to 1e-16.
  - Class seat capacities sum exactly to `Total Seats`.
- **Identity that fails.** The class-level P2P counts fall short of `Total P2P` by 0–28 passengers on 83,375 rows, and are never higher. Infants or unassigned passengers are a likely explanation.
- **Over-capacity rows.** On 9,883 daily rows PAX exceeds seats (load factor above 100%).
- **Flights per row (R5).** It is an integer on every daily row, with a maximum deviation of 9e-16.
- **Coverage.** Only 33 departure countries appear, and all match a hotel nationality. Pakistan (a large source market) has no flights at all, so the extract is a curated subset of routes.

## Q1 – hotel data handling

- The fill value is 6.0: the median of the 5,202 train values in 1–9.
- The 68,400 grid cells (45 × 1,520) split as follows. These are exact counts, and they sum to the grid size.

  | Status | Cells |
  |---|---|
  | Observed | 67,560 |
  | Blank in train file | 262 |
  | Absent from train file | 238 |
  | Absent from test file | 338 |
  | Blank in test file | 2 |

- There are 58,622 target rows: every train-file row.
- Two of the absent train cells fall in back-test period A (DENMARK on 2024-08-14 and 08-15) and two in period B (DENMARK on 2025-06-13 and 06-19).

## Q2 – busiest night

61,233 guests on 2025-06-06 (Eid al-Adha 2025). The next highest are 2025-06-07 (58,973) and 2024-04-11 (58,897, Eid al-Fitr). A cross-check computed straight from the raw files agrees.

## Q3 – who checks in (Aug 2024 – Jul 2025)

- Domestic check-ins are 2,533,320 and international check-ins are 2,622,129 (R1, including fill values). The domestic share is 49.14%.
- 12 nationalities have no flight country: Australia, Brazil, Czechia, Denmark, Finland, Mexico, Morocco, Norway, Pakistan, Romania, South Africa and Sweden. They account for 6.59% of international check-ins.

## Q4 – flight data, coverage and closures

**Low-coverage days (R4):** 2025-06-24 and 2026-02-28.
- The ratios to the 28-day median are 0.774 and 0.698. The next lowest day is at 0.879, so the flags are robust to small changes in the threshold.
- 2026-02-28 is the last day of the file and is probably an incomplete extract.
- 2025-06-24 falls inside the June 2025 regional airspace closures.
- Days 1–14 Jan 2023 cannot be evaluated (fewer than 14 previous days). Even with fewer days required, none of them would be flagged; the lowest is 2023-01-11 at 0.90.

**Closures (window 1 Aug 2024 – 28 Feb 2026):**

| Country | First day | Last day | Days |
|---|---|---|---|
| ISRAEL | 2025-06-14 | 2025-06-26 | 13 |
| ARMENIA | 2025-06-24 | 2025-06-26 | 3 |
| AZERBAIJAN | 2025-06-23 | 2025-06-26 | 4 |

- These are 20 country-days in total, with zero seats on every one.
- Each country has only one run in the window, so the `{country: [first, last]}` format holds.
- Outside the window there is one more run: ISRAEL 2023-10-08 to 2023-10-10.
- No run crosses a window edge, so there was no clipping question.

## Q5 – seat elasticity ε

**Panel.** I used the full country × month grid: 33 flight countries, Jan 2023 – Jul 2025. Days excluded by R4 were removed from seats, P2P and check-ins alike.
- 627 year-on-year rows (33 × 19 months, Jan 2024 – Jul 2025) all have a `d_seats` value; no country-month has zero seats.
- The trusted range is [−0.3464, 0.7369] in log points, or [−29.3%, +108.9%].
- The estimation sample has 563 rows.

**Estimates.**

| Specification | ε | Rows | Notes |
|---|---|---|---|
| Plain | 0.4430 | 563 | |
| Lead-controlled | 0.3117 | 505 | 33 countries, months 2024-01 to 2025-05 |

- Leads need m + 2 ≤ Jul 2025, so the lead spec has no rows after May 2025.
- The default (the smaller of the two) is the lead spec: ε = 0.3117.
- `eps1_final` = 0.9900. It is d_p2p on d_seats with month effects, on the same 505 rows. If the two lead regressors are also included, it is 1.0359.
- Month fixed effects are one per panel month, such as "Mar 2024". `check.py` confirms that demeaning gives the same result as explicit month dummies.

**Bootstrap 95% CI: [0.045, 0.572].**
- This keeps the default specification fixed (the lead spec) in every draw.
- Re-running with three other seeds gives a lower bound of 0.042–0.065 and an upper bound of 0.564–0.578.
- *Alternative reading:* if each draw re-applies the "smaller of plain and lead" rule, the interval is [0.045, 0.556].

**Leave one country out** (lead spec, trusted range not recomputed):
- The minimum is 0.2716 without ARMENIA; the maximum is 0.3682 without OMAN.
- The min-of-two rule gives the same values.

**Concerns with the definition:**
1. **Choosing the smaller estimate.** Taking the smaller of two estimates is a data-dependent choice. It biases ε downwards, and a fixed-spec bootstrap does not reflect that choice. The lead spec is the better-founded one, so I would pre-commit to it: same value, 0.312.
2. **Sensitivity to trimming.** The result depends heavily on the 5/95 trimming of `d_seats`.
   - Without trimming, the plain spec gives 0.607 (627 rows) and the lead spec 0.540 (561 rows), against 0.443 / 0.312 with trimming.
   - That is, the trimmed-out large seat changes (new or relaunched routes) imply a higher elasticity.
   - The bootstrap CI does not include this trimming choice, so it understates the real uncertainty.
3. **Other robustness checks.**
   - Without the R4 exclusion: plain 0.4434, lead 0.3117.
   - Also excluding the Q4 closure days: plain 0.4401, lead 0.3117.
   - Lead spec with only an intercept (no month effects): 0.358.

## Q6 – ε in the back-test periods

The panel is cut before the year-on-year changes and leads are computed, and the trusted range is recomputed from each window.

| Period | Plain ε (rows) | Lead ε (rows) | Trusted range (log points) | Default |
|---|---|---|---|---|
| A (to Jul 2024) | 0.5579 (207) | 0.6021 (143) | [−0.197, 0.841] | plain 0.5579, n = 207 |
| B (to Dec 2024) | 0.5220 (356) | 0.5067 (299) | [−0.289, 0.766] | lead 0.5067, n = 299 |

Both back-test periods therefore used an ε well above the final 0.31. The estimate falls as more 2025 data comes in, which says it is not stable over time.

## Q7 – new routes

- **Window.** 1 Aug 2024 – 31 Jul 2025, minus the low-coverage day 2025-06-24 and the 20 closure country-days. Excluding closures does not change the median: the median country is SAUDI ARABIA, which had no closure.
- **Check-ins per seat.** The median over 33 countries is 0.15320. The range runs from TURKEY at 0.073 to CHINA at 1.823.
  - CHINA has more Chinese check-ins than seats from China. This is the country-definition problem (departure country is not nationality) showing up directly.
  - RUSSIA (0.56) and POLAND (0.44) are also high.
- **New route per seat.** ε × median = 0.3117 × 0.1532 = 0.04776.
- **Error band.**
  - The leave-one-out "median of the others" log errors give f80 = 2.1466.
  - The lower bound is 0.02225.
  - The upper bound is min(0.10252, local) = 0.10252. The cap is not binding: local P2P per seat is 0.33748.
- **Concern.** ε is a constant elasticity, d ln(check-ins) / d ln(seats). Multiplied by the average check-ins per seat, it gives the marginal check-ins per additional seat on an existing route. For a country with no flights, the base is zero and the elasticity is undefined. So this is an extrapolation, not something estimated from new-route events. The ±f80 band reflects variation between countries in the ratio, not uncertainty in ε. Adding the ε CI ([0.045, 0.572]) would widen the band to roughly 0.003–0.19 per seat.

## Q8 – Etihad seats per flight

- **Window.** 1 Mar 2025 – 28 Feb 2026, minus the two low-coverage days and the closure days (June 2025 for ISRAEL, ARMENIA and AZERBAIJAN).
- **Days per country-month.** The divisor counts each country's included days, so for Israel in June 2025 it is 17. The "per-day flights > 0" filter changes nothing, because every daily row has at least one flight.
- **Result.** 65 Etihad (country, city) routes. The best split is at k = 29:

  | Class | Routes | Range (seats per flight) | Median |
  |---|---|---|---|
  | Narrowbody | 29 | 142.8 (Gassim) – 223.6 (Geneva) | 173.44 |
  | Widebody | 36 | 251.3 (Mumbai) – 449.6 (Toronto) | 302.26 |

- **Odd routes.** GERMANY|Finkenwerder at 160 seats is Airbus's Hamburg delivery field, so these are probably ferry or delivery flights rather than a commercial route. EGYPT|Dabah is another oddity. City names are inconsistently cased ("MIlan").
- **Mixed-fleet routes.** Routes near the boundary (Dusseldorf 217.6, Bengaluru 220.5, Geneva 223.6, Mumbai 251.3) carry both aircraft types, so the class split is approximate there.

## Q9 – official test window (check-ins)

- The forecast file has 9,752 rows: 46 series × 212 days, all matched.

| Measure | Team forecast | Same day last year (364 days earlier) |
|---|---|---|
| International, daily by nationality (WMAPE) | 30.54% | 34.94% |
| International, monthly total (WMAPE) | 4.45% | 7.69% |
| Domestic, daily (WMAPE) | 14.86% | 11.64% |
| International bias | −1.04% | |

- **Notable.** On domestic daily check-ins the team's forecast loses to the naive last-year benchmark (14.9% against 11.6%). It wins on the international measures.
- **Actuals.** Actuals include 340 test cells set to the fill value of 6. The last-year values come from train-period R1 values (blank → 0, absent → 6).

## Q10 – end-to-end back-test (guests)

- **Row matching.**
  - Each prediction file has 9,750 rows, which exactly equals the target rows (9,538 nationality-days + 212 domestic days).
  - Matched rows: 9,750. Predictions without an actual: 0. Actuals without a prediction: 0.
  - The 2 grid cells per period with no prediction are the absent DENMARK rows listed under Q1, which are not target rows.
  - Pandas ≥ 3 `stack()` keeps NaN; an early version of my code counted those 2 cells as "actual without prediction" until I fixed it.

**Results:**

| Measure | Period A | Period B |
|---|---|---|
| Daily by nationality | 27.58 | 26.37 |
| Monthly by nationality | 18.48 | 18.30 |
| Monthly total | 3.38 | 6.75 |
| Domestic monthly | 8.74 | 7.06 |
| Worst month bias | 8.39 (Oct 2024, over-prediction) | 16.14 (Mar 2025 / Ramadan, over-prediction) |

- **WMAPE by month (h = 1…7):**
  - Period A: 20.4, 23.7, 29.7, 26.5, 34.2, 30.0, 26.1
  - Period B: 26.1, 25.5, 28.3, 31.0, 28.5, 24.7, 19.2

  The error does not grow steadily with the horizon; it follows the season.

**Benchmark (same day last year, falling back to check-ins × the month's guests-per-check-in ratio):**

| Measure | Period A | Period B |
|---|---|---|
| Monthly total | 17.71 | 12.15 |
| Monthly by nationality | 22.81 | 19.54 |
| Daily by nationality | 29.79 | 27.69 |
| Gap vs team, daily | 2.21 | 1.32 |

- The fallback is used on 0 rows in A and 1 row in B (NORWAY on 2025-06-17, because 2024-06-18 is absent).
- **Ambiguity: which day's check-ins the fallback uses.** I used the check-ins of the day being predicted. The other reading (check-ins of the day 364 earlier) changes B daily to 27.6889, a difference of 6e-5.
- For reference (not requested), the benchmark's domestic monthly WMAPE is 19.07 (A) and 10.62 (B).
- **Reading.** The model beats "same day last year" clearly on monthly totals but only by 1–2 WMAPE points on daily nationality detail.

## Q11 – Stage B (guests given actual check-ins)

- The Stage-B files have 9,538 rows, exactly the nationality target rows in each period.
- `stageb_final`: A 10.77, B 10.56.
- The seasonal-naive comparison values (`benchmark_X_daily_market`, reported again as asked) are 29.79 and 27.69.
- Caveat: that benchmark does not use the actual check-ins except on the 0–1 fallback rows. Stage B does use them, so this comparison flatters Stage B. A fairer naive benchmark for "given check-ins" would be check-ins × the guests-per-check-in ratio.

## Q12 – coverage of uncertainty ranges

- **Tiers.** Total check-ins over A plus B, with Jan–Feb 2025 counted twice.
  - Tier 1: DOMESTIC, INDIA, CHINA, UNITED KINGDOM, RUSSIAN FEDERATION, SAUDI ARABIA, UNITED STATES OF AMERICA, GERMANY, KUWAIT, FRANCE.
  - Tier 2: ranks 11–25. Tier 3: the remaining 21 markets.
  - Each period has 322 market-months.
- **Market-month search.** It stops at q = 0.09, with coverage A→B 0.8075 and B→A 0.8043.
  - This is on a knife edge. At q = 0.095 both directions are 0.7981 (257 of 322), one market-month short of 0.80.
  - Small numerical differences, for example in quantile interpolation or boundary handling, could move q to 0.095 or 0.085.
  - Bounds are inclusive (lo ≤ r ≤ hi).
- **Monthly totals.** No q in 0.100…0.005 reaches 0.80 in both directions. A→B never exceeds 3/7 (0.4286), while B→A is 1.0. So the rule falls back to q = 0 (the min–max range): coverage A→B 0.4286, B→A 1.0.
  - Period A ratios (actual / predicted) run 0.919–1.040.
  - Period B ratios run 0.908–1.098: Jun and Jul 2025 are under-predicted by 7–10%.
- **Own-market bands.** Each market's own [10%, 90%] band covers 0.4317 (A→B) and 0.5000 (B→A) of the other period's market-months.
- **Concerns.**
  - q is chosen by looking at the test-period coverage in both directions, so ≥ 80% coverage is achieved by construction rather than shown out of sample.
  - The own-market and total-level results, at 43–50% and a 43% minimum, show the ranges are not reliable at the level a planner would read them.

## Q13 – SCAD

- **Rooms.** The latest SCAD month is Mar 2026, with 34,526 rooms. Jan and Feb 2026 have the same count.
  - Mar 2026 itself looks abnormal (occupancy 54%, guests 273k), but it is used only for the room count.
- **Guests per occupied room**, Mar 2025 – Feb 2026 (12 months): minimum 1.4971 (Sep 2025), maximum 1.7212 (Aug 2025).
- **DCT ÷ SCAD guest nights.**
  - SCAD has no Dec 2023 row, so 27 months overlap: Apr 2023 – Jul 2025, excluding Dec 2023.
  - Minimum 0.9014 (Jan 2024), maximum 1.0320 (Aug 2023), mean 0.9480. The pooled ratio is 0.9447.
- **Surprises.**
  - In 4 months of 2023 the DCT figure (45 nationalities + domestic only) is above SCAD's all-guest total.
  - There is a clear level shift between 2023 (0.97–1.03) and 2024 onwards (0.90–0.95).
  - SCAD guests per room shifts up at the same point (1.44–1.56 in 2023, 1.47–1.72 from 2024).
  - So one of the sources likely changed definition or coverage around Jan 2024. The ratio is not a clean "coverage share", and a single mean (0.948) hides this.
