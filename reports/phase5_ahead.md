# Phase 5, Step 5.7 — accuracy by months ahead

Months ahead = months since the training end: months 1–7 of each held-out period (fold A: Aug 2024–Feb 2025; fold B: Jan–Jul 2025). Rules: `docs/phase5_7_preregistration.md` (sha256 recorded in the results). The monthly guest nights used are the ones Tab 3 shows (`backtest_monthly.csv`; largest difference 1e-11). As in every back-test, the forecast is given the seats that actually flew.

## By nationality: monthly guest nights (WMAPE %, 45 nationalities)

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Fold A | 12.8 | 13.7 | 18.5 | 17.7 | 23.4 | 22.1 | 18.7 |
| Fold B | 14.9 | 19.9 | 20.5 | 20.7 | 21.4 | 16.3 | 14.3 |
| **Both** | 13.9 | 17.1 | 19.5 | 19.3 | 22.4 | 19.7 | 16.6 |

95% interval of each fold's value (nationality bootstrap, 2,000 draws): A month 1: 9–17; A month 4: 11–26; A month 7: 10–28; B month 1: 8–24; B month 4: 14–28; B month 7: 11–18 (months 1, 4, 7 shown; all in the results file).

By market-size tier, both periods together:

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| top 10 | 12.0 | 15.5 | 15.2 | 18.0 | 21.8 | 17.8 | 16.2 |
| 11–25 | 15.6 | 17.9 | 23.8 | 20.0 | 25.3 | 21.3 | 17.0 |
| 26–46 | 19.4 | 22.3 | 30.9 | 23.9 | 20.3 | 25.2 | 17.7 |

## International total: monthly guest nights (absolute error %, one month per cell)

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Fold A | 5.0 | 1.9 | 8.4 | 2.1 | 0.5 | 3.6 | 2.2 |
| Fold B | 3.9 | 12.3 | 16.1 | 0.4 | 8.8 | 1.3 | 6.0 |
| Mean of both | 4.4 | 7.1 | 12.3 | 1.2 | 4.6 | 2.4 | 4.1 |

Signed error (forecast ÷ actual − 1, %):

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Fold A | -5.0 | 1.9 | 8.4 | 2.1 | -0.5 | -3.6 | 2.2 |
| Fold B | -3.9 | 12.3 | 16.1 | 0.4 | 8.8 | -1.3 | -6.0 |

One month per distance in each period: shown, not tested. The largest total error is fold B, month 3 (2025-03): +16%, not at the longest distance.

## Check-ins alone (Stage A, WMAPE %, 45 nationalities)

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Fold A | 15.1 | 15.6 | 15.7 | 17.7 | 18.6 | 23.4 | 15.7 |
| Fold B | 19.0 | 16.5 | 19.8 | 23.2 | 23.5 | 16.9 | 15.8 |
| **Both** | 17.4 | 16.1 | 17.6 | 20.6 | 20.7 | 20.8 | 15.7 |

## Does the error grow with lead? (pre-registered rule)

| Fold | Slope (points per month ahead) | 95% interval | Above 0? |
|---|---|---|---|
| A | +1.40 | -0.21 to +3.14 | no |
| B | -0.28 | -1.23 to +0.69 | no |

**No detectable growth with lead in months 1–7.** The rule needed both intervals above 0; both include it, and fold B's slope is negative. Check-ins alone: slopes A +0.72 (-0.42 to +1.87), B -0.19 (-1.15 to +1.16).

Not a steady rise: pooled, the error is lowest in month 1 (13.9%), highest at month 5 (22.4%) and 16.6% at month 7. Both folds peak at month 5, in different calendar months (2024-12 and 2025-05), and each fold has one month of each distance, so distance and the particular months cannot be separated. This is a statement about 1–7 months only.

**Added after the first run (Amendment A1; descriptive, not a decision rule):** month 1 is the lowest pooled, so the average of months 2–7 against month 1, with the same nationality bootstrap: fold A +6.2 points (-1.0 to +14.2); fold B +4.0 points (-3.9 to +11.1). Both intervals include zero: even the step up from month 1 is within the noise of 45 nationalities.

## Coverage of the 80% range by months ahead (descriptive)

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Fold A | 88.9 | 91.1 | 73.3 | 77.8 | 71.1 | 77.8 | 80.0 |
| Fold B | 88.9 | 82.2 | 75.6 | 71.1 | 77.8 | 75.6 | 91.1 |

Share of nationality-months inside their size tier's 80% range learned on the other fold (Step 3.5's cross-fold rule; 45 per cell, so each cell moves 2 points per country). Over all markets it is 80.4% (fold A) and 80.7% (fold B), Step 3.5's own figures. By distance: months 1–2 82–91%, months 3–6 71–78%, month 7 80–91%: the nearest months are covered best, and the range is a little short in the middle months, not progressively worse.

## What follows

- The app's flag after 7 months stays where it is: the folds show no growth within 1–7 months, and nothing is known beyond.
- Months 8–12 of the normal year (the last five of the 12-month horizon) remain an untested limitation (Step 5.9).
- Tab 3 shows the chart and the numbers behind it.

**Deck line:** By months ahead, one country at a time is off 14% in month 1 and 17%–22% in months 2–7, peaking mid-range, with no detectable growth in distance; the international total is off 3.4% and 6.8% on average in the two periods, at most 16% in any month. Months 8–12 are untested and flagged.
