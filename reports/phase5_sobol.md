# Phase 5, Step 5.6 — global sensitivity (Sobol)

Sobol indices on the scenario engine itself, in an exact vectorised form. Rules and settings: `docs/phase5_6_preregistration.md` (sha256 recorded in the results).

## Gate: the fast form is the engine

30 cases (the ten Tab 2 runs, eight random combinations of all five levers within ±10%, eight within ±25% (Amendment A1), and both reference results at both ends of ε's 80% interval): largest relative difference from `Engine.run` 4.2e-09 (limit 1e-06, on the total and on every market). **Passed.** The small differences come from the stay lever's root-finding tolerance.

## Part 1 — levers

Each lever drawn uniformly within ±10% over the year, all five together (98,304 engine runs). Output: the change in guest nights. S1 = the share of the spread a lever explains alone; ST = with all its interactions (95% intervals from 1,000 bootstrap resamples).

| Lever | S1 | ST | ST, half the runs |
|---|---|---|---|
| stay length | 0.442 ± 0.020 | 0.444 ± 0.014 | 0.444 |
| non-flight demand | 0.442 ± 0.019 | 0.444 ± 0.013 | 0.444 |
| transfer share | 0.086 ± 0.008 | 0.087 ± 0.003 | 0.087 |
| seats | 0.016 ± 0.004 | 0.016 ± 0.000 | 0.016 |
| load factor | 0.013 ± 0.003 | 0.013 ± 0.000 | 0.013 |

Interactions: 1 − ΣS1 = 0.0023; the largest pairs (S2): non-flight demand × stay length 0.0015 ± 0.0327; transfer share × non-flight demand 0.0003 ± 0.0151; transfer share × stay length 0.0003 ± 0.0148.

**Ranking: confirmed.** Tab 2's order (non-flight demand, stay length, transfer share, seats, load factor) against the Sobol order by ST (stay length, non-flight demand, transfer share, seats, load factor); no lever ranked lower in Tab 2 has a clearly larger ST. Demand and stay length are tied (they act identically: one for one on guest nights).

**Interactions: do not matter** (largest interaction share 0.0023, largest ST − S1 0.0019; the threshold was 0.05). The one-at-a-time ranking is enough, and the effects of several levers add up with little error.

**Flight levers only (1b)**, ±10%: transfer share S1 0.752, ST 0.753, seats S1 0.135, ST 0.136, load factor S1 0.111, ST 0.112; 1 − ΣS1 = 0.0009.

**Size check (1c)**, ±25%: non-flight demand ST 0.458, stay length ST 0.458, transfer share ST 0.071, seats ST 0.016, load factor ST 0.011; 1 − ΣS1 = 0.0140. Larger moves bring in the caps (full planes, 99% connecting) and the straight line beyond the trusted range: transfer share's ST goes from 0.087 to 0.071 and interactions from 0.0023 to 0.0140; the order is the same (Tab 2's order is confirmed at ±25% too).

## Part 2 — which uncertainty dominates

ε drawn from its out-of-sample interval (normal, 80% interval exactly the app's 0.197–0.426). Baseline level: each market's ratio from its size tier's 80% guest-night band, independent between markets (log-normal, one group); and, for R1, one ratio shared by every market from the all-market 80% band (Amendment A1). The two are the ends of how market errors can be related.

| Reference result | Level model | Central (guest nights) | App's 80% range | ε: S1 / ST | Baseline level: S1 / ST | App's split (lever share) |
|---|---|---|---|---|---|---|
| All flight markets +10% seats, Nov 2026–Feb 2027 | independent markets | 98,197 | 61,031 to 135,016 | 0.957 / 0.960 | 0.039 / 0.043 | 0.94 |
| All flight markets +10% seats, Nov 2026–Feb 2027 | shared (all-market band) | 98,197 | 61,031 to 135,016 | 0.931 / 0.936 | 0.064 / 0.069 | 0.94 |
| India +10% seats, Nov 2026–Feb 2027 | independent markets | 14,610 | 8,058 to 21,116 | 0.663 / 0.690 | 0.311 / 0.338 | 0.70 |

**The check-in response (ε) dominates** every run (ST 0.96 and 0.94 for R1 with independent and shared levels, 0.69 for India; the threshold is 0.5).

How the app's own range splits: for R1 the app's level part is the all-market floor (±9,330 guest nights, against ±7,196 if market errors were independent), giving the level 6% of the variance. The Sobol runs put it at 4% (independent) to 7% (shared), so the app's split sits inside the range the two ends give. For India alone the app's level part is its own market band and the split matches the Sobol run (0.70 against ST 0.69). A single market's level matters more because its error does not average out across markets, but ε still dominates.

## What follows

- Tab 2's ranking stands; no change to the app's order.
- The levers act almost independently, so the simulator's per-lever effects can be read one at a time and added with little error.
- For flight decisions, the uncertainty worth reducing is ε: more countries or months of seat changes with known outcomes would narrow it; a better baseline forecast would move the range far less.
- Tab 3 shows a small block with these numbers.

**Deck line:** A Sobol check (98,304 engine runs) confirms the lever ranking — demand and stay length 44% each, connecting passengers 9%, seats 2%, load factor 1%, interactions 0.2% — and shows the check-in response, not the baseline forecast, drives most of a flight result's uncertainty (93%–96% network-wide, 66% for India alone).
