# Independent re-derivation: quantities to compute

A team built a model that links flights into Abu Dhabi to hotel guests. They report the numbers below. **You have not
seen their code or their values.** Your job: compute each quantity yourself from the files in `inputs/`, with your own
code, following the definitions here exactly. Where a definition looks wrong or unreasonable to you, compute it as
defined anyway, then say in `notes.md` what you would do instead and what value that gives.

## Files (all in `inputs/`)

| File | What it is |
|---|---|
| `raw/flight_data.xlsx` | Flights into Abu Dhabi (AUH) by departure country, city, airline and date |
| `raw/data_international_train.xlsx`, `raw/data_international_test.xlsx` | Hotel data, international guests by nationality and day. Test file: no Guests column |
| `raw/data_domestic_train.xlsx`, `raw/data_domestic_test.xlsx` | Hotel data, UAE residents ("domestic"), one row a day |
| `Data_Dictionary.pdf` | The organiser's field descriptions |
| `SCAD_Hotel_Master_Database_2022_2026.xlsx` | Public monthly hotel statistics for Abu Dhabi (SCAD), sheet `T1_Emirate_Key_Indicators` |
| `forecast_test_window.csv` | The team's check-in forecast for 1 Aug 2025 – 28 Feb 2026 (`series` = nationality or `DOMESTIC`) |
| `backtest_endtoend_{A,B}.csv` | The team's back-test guest predictions (`market`, `date`, `pred_guests`), 45 nationalities + `DOMESTIC` |
| `backtest_stageb_{A,B}.csv` | The team's guest predictions given the actual check-ins (45 nationalities only) |

Field meanings: hotel `Guests` = guests in-house that night (so a month's guest nights = the sum of daily Guests);
`New Arrivals` = check-ins that day. Flights: `Total Seats`, `Total P2P` (point-to-point passengers, i.e. passengers whose
trip ends in Abu Dhabi), `Average Weekly Frequency`. "Check-ins" below always means `New Arrivals`.

## Common rules (use them everywhere)

**Dates.** Hotel data: 1 Jan 2022 – 28 Feb 2026. Training period ends 31 Jul 2025 (train files); test period 1 Aug 2025 –
28 Feb 2026 (test files). WMAPE = Σ|actual − predicted| / Σ actual × 100.

**R1 International hotel grid.** Build a complete nationality × day grid (every nationality in the train file × every day
1 Jan 2022 – 28 Feb 2026). Values below 10 are suppressed in the files:
- a row present in the train file with a blank / `*` check-in value → check-ins = 0 (the train file has no literal zeros
  but does have values 1–9, so a blank there means zero);
- a row absent from the train file, an absent row in the test file, and a blank / `*` check-in value in the test file →
  check-ins = the **fill value**: the median of all train-file check-in values between 1 and 9 inclusive;
- guests: a blank / `*` or absent Guests value is *missing* (never imputed). An international row is a **target row** if it
  is in the training period and its Guests value is reported.

**R2 Domestic.** One row a day, no suppression: use the values as they are.

**R3 Flights.** Rows dated before 1 Jan 2023 are monthly totals (dated the 1st); from 1 Jan 2023 rows are daily. Use only
daily rows. A flight row's country is its departure country; it joins the hotel data by **upper-case country name =
nationality** (e.g. `India` → `INDIA`). A missing country-day (no row) means 0 seats.

**R4 Low-coverage flight days.** For each day from 1 Jan 2023, count the daily flight rows. Flag the day if its count is
below 80% of the median count of the previous 28 days (days t−28…t−1; require at least 14 of them). Flagged days are
dropped (for every country, from both the flight and the hotel side) wherever a rule below says "excluding low-coverage
days".

**R5 Flights per row** = `Average Weekly Frequency` × days in that month / 7 (rounds to an integer on daily rows).

## Quantities

Write every value to `results.json` under the key shown in `code` (numbers as plain floats; percentages in percent).

### Q1 — hotel data handling
- `fill_value`; and the number of grid cells in each status: `n_observed` (check-in value present), `n_blank_train`
  (present train row, blank value → 0), `n_absent_train`, `n_absent_test`, `n_blank_test`; `n_target_rows` (R1).

### Q2 — busiest night
- `peak_guests`, `peak_date`: for each night 1 Jan 2022 – 31 Jul 2025, total guests = Σ Guests over international target
  rows + domestic Guests. The maximum and its date.

### Q3 — who checks in (last 12 training months, 1 Aug 2024 – 31 Jul 2025, all days, R1 check-ins)
- `domestic_share_pct` = domestic check-ins / (domestic + international check-ins) × 100.
- `n_noflight_nationalities` = hotel nationalities with no matching flight country (R3);
  `noflight_share_pct` = their check-ins / all international check-ins × 100.

### Q4 — flight data
- `n_flight_countries`; `low_coverage_days` (list of dates, R4, over 1 Jan 2023 – 28 Feb 2026).
- `closure_days`: country-days between 1 Aug 2024 and 28 Feb 2026 inside an airspace **closure**. Using daily seats by
  country on a complete grid (1 Jan 2023 – 28 Feb 2026, missing = 0): a day is *low* if its seats are below 5% of a
  reference, reference = min(median seats of the same weekday in the 4 preceding weeks, median of the same weekday in
  the 4 following weeks), and the reference is > 0. Near the ends of the grid each median uses only the weeks inside
  the grid; a side with no week inside the grid makes the day never low.
  A closure is a run of ≥ 3 consecutive low days of one country. Report as `{country: [first day, last day], …}` per run.

### Q5 — the seat elasticity ε (the model's central parameter)
Country × month panel, months Jan 2023 – Jul 2025, from daily data **excluding low-coverage days**: `seats` = Σ Total
Seats, `p2p` = Σ Total P2P, `checkins` = Σ R1 check-ins of the same-named nationality over the same (non-excluded) days.
1. Year-on-year log changes per country: `d_x = ln(x[m]) − ln(x[m − 12 months])` for x in seats, p2p, checkins (missing
   if either value is 0 or absent). Keep rows whose base month m − 12 is ≥ Jan 2023 (so m = Jan 2024 … Jul 2025).
   Leads: `d_seats_lead1`, `d_seats_lead2` = the same country's d_seats at m + 1 and m + 2 months (missing beyond Jul 2025).
2. **Trusted range**: the 5th and 95th percentiles (linear interpolation) of d_seats over all rows of step 1 with a
   d_seats value. Keep only rows with lo ≤ d_seats ≤ hi (the *estimation sample*).
3. Regressions with month fixed effects (one effect per calendar month, e.g. Mar 2024; equivalently subtract each month's
   mean from every variable within the sample used, then OLS without intercept). Drop rows with any variable missing.
   - plain: d_checkins on d_seats → `eps_plain_final`, `eps_plain_n` (rows)
   - lead-controlled: d_checkins on d_seats, d_seats_lead1, d_seats_lead2 → coefficient on d_seats `eps_lead_final`,
     rows `eps_n_obs`, countries `countries_estimated`, first and last month `eps_first_month`, `eps_last_month`
   - the default ε is the **smaller** of the two: `eps`.
   - `eps1_final`: d_p2p on d_seats, on exactly the rows used by the default specification.
4. Report the trusted range in log points (`trusted_lo_log`, `trusted_hi_log`) and as fractions exp(·) − 1 (`trusted_lo`,
   `trusted_hi`).
5. `eps_ci95_lo`, `eps_ci95_hi`: country-cluster bootstrap of the default ε — 2,000 draws, each resampling the countries
   of the estimation sample with replacement (all rows of a drawn country, duplicates allowed), month effects re-estimated
   in each draw; 2.5th and 97.5th percentiles. (Your random draws will differ; agreement within a few hundredths is
   expected.)
6. Leave one country out: re-estimate the default specification on the estimation sample without each country in turn
   (trusted range not recomputed): `eps_loo_min`, `eps_loo_min_country`, `eps_loo_max`, `eps_loo_max_country`.

### Q6 — ε in the two back-test periods
Same procedure as Q5 but with the panel cut at an earlier end month (panel months ≤ end month, *before* computing the
year-on-year changes and leads, so leads past the end are missing; trusted range recomputed from that window):
period A end Jul 2024, period B end Dec 2024. Default rule as in Q5 (smaller of plain and lead-controlled).
- `eps_fold_A`, `eps_fold_A_spec` ("plain" or "lead"), `eps_fold_A_n`; `eps_fold_B`, `eps_fold_B_spec`, `eps_fold_B_n`.

### Q7 — new routes from countries with no flight history
Window 1 Aug 2024 – 31 Jul 2025, excluding low-coverage days and the Q4 closure country-days (from both seats and
check-ins of that country). For each flight country: check-ins per seat = Σ check-ins / Σ seats.
- `ratio_median` = the median over flight countries; `new_route_per_seat` = ε (Q5 default) × `ratio_median`.
- Error band: for each country, predict its ratio by the median of the *other* countries' ratios; log error
  = |ln(ratio / predicted)|; f80 = exp(80th percentile of the log errors). `local_per_seat` = median over countries of
  Σ p2p / Σ seats in the same window. `new_route_per_seat_lo` = new_route_per_seat / f80;
  `new_route_per_seat_hi` = min(new_route_per_seat × f80, local_per_seat).

### Q8 — seats per flight by aircraft class (Etihad Airways)
Window 1 Mar 2025 – 28 Feb 2026, excluding low-coverage days and Q4-rule closure country-days in that window.
1. For each route (country, city, airline) and calendar month: per-day seats = Σ seats ÷ the number of included days of
   that country in that month; per-day flights likewise (R5). Only route-months with at least one row.
2. Keep Etihad Airways route-months with per-day flights > 0. For each (country, city): seats per flight = Σ over months of
   per-day seats ÷ Σ over months of per-day flights.
3. Sort the route values v (n routes). Split into two classes at the k (2 ≤ k ≤ n − 2) minimising
   k·var(v[:k]) + (n − k)·var(v[k:]) (population variance). Lower class = narrowbody, upper = widebody.
- `narrowbody_seats`, `widebody_seats` (median per class), `narrowbody_routes`, `widebody_routes`.

### Q9 — the official test window (1 Aug 2025 – 28 Feb 2026), check-ins
Score `forecast_test_window.csv` against the actual check-ins (R1 for nationalities, R2 for DOMESTIC), all days.
- `test_intl_daily_nat`: WMAPE over all nationality-days; `test_intl_monthly_total`: WMAPE of the monthly totals over all
  45 nationalities (7 months); `test_dom_daily`: WMAPE over DOMESTIC days; `test_bias_intl` = (Σ forecast / Σ actual − 1)
  × 100 over nationality rows.
- Benchmark "same day last year": prediction = the actual check-ins of the same series 364 days earlier (R1/R2):
  `test_last_year_intl_daily_nat`, `test_last_year_intl_monthly_total`, `test_last_year_dom_daily`.

### Q10 — back-test, guests (period A: 1 Aug 2024 – 28 Feb 2025; period B: 1 Jan 2025 – 31 Jul 2025)
Score `backtest_endtoend_{A,B}.csv` against actual Guests on target rows (international target rows, R1; domestic days).
First report `rows_matched_{A,B}`, `rows_pred_without_actual_{A,B}`, `rows_actual_without_pred_{A,B}`. Then, per period X:
- `backtest_X_daily_market`: WMAPE over nationality-days; `backtest_X_monthly_market`: over nationality-months (sum days
  first); `backtest_X_monthly_total`: over the monthly totals of all nationalities; `backtest_X_domestic_monthly`: over
  DOMESTIC months; `worst_month_bias_X` = the largest |Σ pred / Σ actual − 1| × 100 over the months of the nationality total.
- `e2e_lead_X_h` for h = 1…7: daily × nationality WMAPE within the h-th month of the period.
- Benchmark "same day last year" on the same rows: prediction = actual Guests of the same market 364 days earlier; if that
  value is missing or zero, use that day's check-ins × (Σ Guests / Σ check-ins of that market over the training rows of
  the same calendar month, training = 1 Jan 2023 to the day before the period starts, rows with Guests > 0).
  `benchmark_X_monthly_total`, `benchmark_X_monthly_market`, `benchmark_X_daily_market`, and
  `daily_gap_vs_last_year_X` = benchmark_X_daily_market − backtest_X_daily_market.

### Q11 — back-test, guests given actual check-ins
- `stageb_final_X`: WMAPE of `backtest_stageb_X.csv` over nationality-days (target rows of period X).
- `stageb_seasonal_naive_X` = `benchmark_X_daily_market` from Q10 (same quantity; report it again for clarity).

### Q12 — do the uncertainty ranges cover what happened?
Per period, per market (45 nationalities + DOMESTIC) and month: r = Σ actual Guests / Σ pred_guests from
`backtest_endtoend_X.csv` (target rows).
- Size tiers: rank the 46 markets by total actual check-ins (R1/R2) over all days of both periods (Jan–Feb 2025 counted in
  both), largest first: ranks 1–10, 11–25, 26–46.
- For q = 0.100, 0.095, …, 0.005 (in that order): the band of each tier, learned on one period = [q-quantile,
  (1 − q)-quantile] (linear interpolation) of that period's r in that tier; coverage learn→test = share of the other
  period's market-months whose r lies inside its tier's band. Pick the first q for which both A→B and B→A are ≥ 0.80.
  Report `q_market_month`, `coverage_A_to_B`, `coverage_B_to_A`.
- Monthly totals (all 46 markets): r per month; same search over q on the 7 monthly ratios of each period (no tiers);
  if no q reaches 0.80 both ways, use q = 0 (the full min–max range). `q_total`, `total_cov_A_to_B`, `total_cov_B_to_A`.
- Each market's own band: [10%, 90%] quantiles of its r in the learning period: `own_market_cov_A_to_B`,
  `own_market_cov_B_to_A`.

### Q13 — public hotel statistics (SCAD)
From `T1_Emirate_Key_Indicators`: per month, guests per occupied room = guest nights / (rooms × occupancy rate × days
in month). DCT guest nights per month = Σ Guests of international target rows + Σ domestic Guests (to Jul 2025).
- `rooms` (the latest month's room count) and that month; `guests_per_room_lo`, `guests_per_room_hi` (min and max over
  Mar 2025 – Feb 2026); `dct_over_scad_lo`, `dct_over_scad_hi`, `dct_over_scad_mean` (DCT ÷ SCAD guest nights over every
  month both have) and `dct_over_scad_n` (months).

## What to hand back
- `results.json` — every key above.
- `notes.md` — for each Q: anything ambiguous and how you resolved it; anything in the data that surprised you; any
  definition you think is wrong and the alternative value.
- your code in `work/` (it must run from `work/` with `python3` and reproduce `results.json`).
