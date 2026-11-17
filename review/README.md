# Independent review (Phase 5, Step 5.3)

A reviewer with no access to the project's code, reports or reasoning re-derived the project's key numbers from the raw
data with its own code. This folder is its complete record; the comparison with our numbers is
`reports/phase5_review.md`.

| File | What it is |
|---|---|
| `claims.md` | The brief: 13 groups of quantities with exact definitions and **no values**, the data rules, the input files |
| `work/` | The reviewer's own code: `review.py` (writes `results.json`), `check.py` (a second code path for 31 of the keys), `robust.py` (the robustness variants quoted in the notes), `common.py`, `load_data.py` |
| `results.json` | Its 114 values |
| `notes.md` | Everything it found ambiguous, surprising or questionable, with alternative values |
| `work/alt_results.json`, `work/robust_results.json` | Diagnostics and alternative readings behind the notes |

What the reviewer was given (`inputs/`, rebuilt by `python -m atp.phase5 review-inputs`, never kept): the five raw
competition files, the data dictionary, the public SCAD workbook, the scored test-window forecast and the back-test guest
predictions **without their actuals** (it rebuilt every actual from the raw files).

Rerun everything: `make review` (builds `inputs/`, runs `work/review.py`, then compares with our outputs and rewrites
`reports/phase5_review.md`). About a minute.
