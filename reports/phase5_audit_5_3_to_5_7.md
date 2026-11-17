# Phase 5 — audit of Steps 5.3 to 5.7

11 Oct 2026, before Step 5.9. Each step was audited on its own:

- every check it runs was rerun;
- every number in its report, the README and the app was traced to the saved results;
- its code was read against its pre-registration;
- every sentence that was typed rather than computed was checked against the data.

Fixes are listed with what changed. No production number moved: the snapshot check shows no number or data file changed, and all 255 tests pass.

## 5.3 Independent review — passed, nothing to fix

- **Comparison rerun** (`python -m atp.phase5 review`): 108 same, 2 bootstrap random draws, 4 by definition (aircraft), 0 unexplained.
- **The reviewer's second code path** (`review/work/check.py`) passes all 31 checks (30 "OK" lines plus the peak date).
- **Typed-in claims checked:**
  - "31 quantities": correct.
  - "three more seeds move each end by about 0.02": the notes give 0.042–0.065 and 0.564–0.578.
  - "the width is one market-month above the next step": at q = 0.090, 259 of 322 market-months against 258 needed. At q = 0.095 it falls to 257, below 80%.
- **The fixes made in 5.3 are in place:**
  - the residents' sentence in the Phase 2 report;
  - the app's note on how the 80% width was set;
  - the 12-month SCAD reference;
  - the Armenia closure-day docstring.

## 5.4 Candidate improvements — passed, nothing to fix

- **Decisions:** each decision recomputed from the saved scores equals the pre-registered rule's outcome (also tested).
- **Hashes:** both pre-registration files match the hashes recorded with their results.
- **Production refit:** the refit reproduces its saved fold scores (survival model and forecaster).
- **Report numbers** match `candidates.json` and `candidates_bc.json`.
- **(b) implementation:** the pooled fit mirrors the production rows, the seat floor, the dropped-constant rule and the offset (tested: one series pooled equals production).
- **(c) implementation:** the resident index skips breaks whose comparison days fall after the training end, as registered.

## 5.5 LightGBM benchmark — fixed

- **Inputs:** checked against the forecaster's chosen specification (`C1 C2 C3 C4b C6 C7`, with the full school-break term).
- **Estimation rows** match the forecaster's, including seat days that are missing or below the floor.
- **No leakage:** checked by the zero-holdout test.
- **Wrong interval in one statement.** The report said the best-of-ten setting's fold-B gain was "inside the interval above", but that interval belonged to the primary setting.
  - **Fixed:** the best setting's own month-block interval is now computed.
  - Fold A: +0.23 to +5.25, so the benchmark is clearly worse even at its best.
  - Fold B: −3.48 to +2.79, a tie.
  - Tested: the best of ten is the best of the ten, and its gap lies inside its interval.
- **Typed-in sentences now come from the data:**
  - which fold-measure pairs the benchmark wins;
  - whether seats help or hurt each model on each fold;
  - the size and unevenness of its implied seat response;
  - the closing paragraph.
- **Results unchanged** (deterministic rerun): ours 33.11 / 31.76 against 38.42 / 34.83 on the primary measure.

## 5.6 Sobol check — fixed (declared as Amendment A1 in the pre-registration)

- **SALib conventions verified:** `norm` takes mean and standard deviation; `lognorm` takes the log-space mean and standard deviation. ε's sampled 10th and 90th percentiles are 0.197 and 0.426, the app's interval.
- **The ±25% size check (1c) was not covered by the gate.**
  - **Fixed:** 8 more gate cases (the four ±25% corners and four random combinations), 30 in all. Largest difference 4.2e-9.
- **The level part of the app's range for a network-wide result is not the independent-markets quadrature.** It is the all-market floor (±9,330 against ±7,196 guest nights), and the report wrongly credited the quadrature rule.
  - **Fixed:** a third run draws one level error shared by all markets.
  - ε's share is 0.94 (shared) to 0.96 (independent). The app's 6% level share sits between the two ends (4% and 7%), and this is tested.
  - The Tab 3 text and the deck line now give 93–96% network-wide.
- **The ±25% sentence** (order unchanged, interactions rise) is now derived from the results.
- **Unchanged:** lever shares, interactions (0.2%), the ranking (confirmed) and India (ε 0.69).

## 5.7 Accuracy by months ahead — fixed

- **Coverage used the wrong band.** It was computed with the final 80% band, which is learned on both folds, so it was partly in-sample. The pre-registration says the band learned on the other fold.
  - **Fixed:** the band is now learned on the other fold. Over all markets it reproduces Step 3.5's own cross-fold coverage exactly (80.4% and 80.7%, asserted and tested).
  - By months ahead: months 1–2 82–91%, months 3–6 71–78%, month 7 80–91%. Before, months 3–6 read 73–80%.
- **The "largest total error" sentence** is now derived from the data: fold B, month 3 (Mar 2025), +16%.
- **Unchanged:**
  - errors by month ahead;
  - the slope rule ("no detectable growth": fold A +1.40 [−0.21, +3.14], fold B −0.28 [−1.23, +0.69]);
  - the month-1 contrast (+6.2 and +4.0, both intervals include 0);
  - the bootstrap;
  - the consistency check with `backtest_monthly.csv` (1e-11).

## Left for later steps

- **Technical brief:** it does not yet describe 5.5–5.7. To update in 5.10.
- **Snapshot coverage:** the snapshot does not cover the Phase 5 result files (benchmark, Sobol, months ahead). Their saved results are protected by their own tests instead (pre-registration hashes, rules recomputed, independent recomputation for 5.7).
- **Narrow screens:** Tab 3 scrolls sideways at phone width (390 px) because of the March 2026 section, which existed before Phase 5. The app is built for desktop; noted for 5.9.
