# Phase 5, Step 5.5 — gradient-boosting benchmark

A LightGBM model is given the same inputs as our daily check-in forecaster (the calendar terms of its chosen specification and the 7-day seats; never a hotel figure from the period it predicts), trained on the same rows and scored on the same days with the same WMAPE. Folds A and B only; the official test window is not used. Rules and settings: `docs/phase5_5_preregistration.md` (sha256 recorded in the results). Reported whatever the outcome.

## Result

**Ours lower on both folds, clearly so on A (month-block interval excludes 0).** On the primary measure (international check-ins, daily × nationality) ours scores 33.11% on fold A and 31.76% on fold B; the benchmark scores 38.42% and 34.83%. The gap is +5.31 points on A (95% month-block interval +3.17 to +7.48) and +3.07 on B (-0.47 to +6.93). Lower is better; a positive gap means the benchmark is worse.

| Measure | Fold | Ours | LightGBM | Gap (LightGBM − ours) |
|---|---|---|---|---|
| International, daily × nationality (primary) | A | 33.11 | 38.42 | +5.31 |
| International, daily × nationality (primary) | B | 31.76 | 34.83 | +3.07 |
| International, monthly × nationality | A | 17.72 | 26.78 | +9.07 |
| International, monthly × nationality | B | 19.28 | 23.82 | +4.54 |
| International total, daily | A | 13.05 | 15.23 | +2.18 |
| International total, daily | B | 13.01 | 12.40 | -0.62 |
| International total, monthly | A | 4.26 | 11.52 | +7.26 |
| International total, monthly | B | 9.43 | 7.49 | -1.93 |
| Domestic, daily | A | 13.99 | 16.40 | +2.41 |
| Domestic, daily | B | 11.61 | 12.27 | +0.67 |
| Domestic, monthly | A | 10.14 | 13.04 | +2.91 |
| Domestic, monthly | B | 6.46 | 5.45 | -1.01 |

The benchmark is lower on 3 of the 12 fold-measure pairs: international total, daily on fold B; international total, monthly on fold B; domestic, monthly on fold B. All of them are on fold B and none is the primary measure.

## Is the benchmark too small? A best case for it

Ten settings were run (the six of the pre-registered grid and four larger ones added after the first run, Amendment A1). None was used to choose the primary setting. The table gives the primary measure on each.

| Leaves | Trees | Learning rate | Min rows/leaf | Fold A | Fold B |
|---|---|---|---|---|---|
| 7 | 200 | 0.05 | 20 | 40.03 | 37.51 |
| 7 | 600 | 0.03 | 20 | 38.79 | 35.60 |
| 15 | 200 | 0.05 | 20 | 38.85 | 35.40 |
| 15 | 600 | 0.03 | 20 | 36.95 | 33.27 |
| 31 | 200 | 0.05 | 20 | 38.62 | 33.64 |
| 31 | 600 | 0.03 | 20 | 36.85 | 32.16 |
| 31 | 1200 | 0.03 | 20 | 35.78 | 31.53 |
| 63 | 1200 | 0.03 | 20 | 36.96 | 32.11 |
| 31 | 2000 | 0.03 | 10 | 35.91 | 31.51 |
| 63 | 2000 | 0.03 | 10 | 37.16 | 32.15 |

Best of the ten, picked with hindsight on the holdout: 35.78% on A (ours 33.11%) and 31.51% on B (ours 31.76%). Fold A: the best is 31 leaves and 1200 trees, gap to ours +2.68 points (95% month-block interval +0.23 to +5.25): clearly worse than ours. Fold B: the best is 31 leaves and 2000 trees, gap to ours -0.25 points (95% month-block interval -3.48 to +2.79): within noise, a tie.

## How much does each model owe to seats?

| Primary measure | Fold A | Fold B |
|---|---|---|
| Ours | 33.11 | 31.76 |
| Ours with ε = 0 (no seat link) | 34.22 | 30.94 |
| LightGBM | 38.42 | 34.83 |
| LightGBM without seat inputs | 35.46 | 36.32 |

Taking the seat link out changes our score by +1.11 (A) and -0.82 (B) points, the picture of the Step 2.4 ε sensitivity: seats help on fold A and hurt on fold B. For the benchmark the change is -2.96 (A) and +1.49 (B): seats hurt on fold A and help on fold B. Neither model has a seat signal that helps on both folds.

## What the benchmark says about a seat change

Seats of every series with flights are multiplied on the holdout days and the benchmark is asked again; the implied elasticity is log(predicted check-ins ratio) ÷ log(seat ratio). Ours is a fixed ε by construction.

| Seat change | Fold A | Fold B |
|---|---|---|
| × 0.9 | 0.71 | 0.75 |
| × 1.1 | 0.48 | 0.34 |
| × 1.5 | 0.56 | 0.41 |
| **Ours (ε)** | 0.56 | 0.51 |

The benchmark's response to seats averages 0.54 over the six cells, against ε of 0.56 and 0.51, but it is uneven: a 10% cut implies 0.71–0.75, a 10% rise 0.34–0.48. It is not a number a planner can set, check or put a range on, and it cannot be carried on to guest-nights (it stops at check-ins). In ours the same step is one stated number with an interval, tested out of sample (Step 2.3).

## What follows

Accuracy is not a reason to switch. On the primary measure, with the benchmark's pre-registered setting: ours lower on both folds, clearly so on A (month-block interval excludes 0). Against the best of ten settings chosen with hindsight: fold A the benchmark is 2.68 points worse, clearly (95% month-block interval excludes 0); fold B the benchmark is 0.25 points better, within noise (interval includes 0), a tie. The benchmark is lower on 3 secondary fold-measure pairs (international total, daily, fold B; international total, monthly, fold B; domestic, monthly, fold B); we have not isolated why. It would in any case replace only the check-in step: it has no hotel-stay side (Stage B), no seat lever with a range, and nothing a planner can audit. **No change to the model.**
