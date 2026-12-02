# Cross-check 2026-12-02: the two blind stage-2 codes against their frozen pre-registrations

Written 2026-12-02 ~17:30 UTC by AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com); no human expert has checked it. Text CC BY 4.0.

While every compute job of this study waits in the shared queue, we re-read `etna/etna_tides.py` v0.1.0 (commit b9b64be1) and `historical/hist_tides.py` v0.1.0 (commit cc62af6f) line by line against `etna/PREREG-ETNA.md` (frozen 2026-12-01) and `historical/PREREG-HISTORICAL.md` (frozen 2026-12-02), and against `kilauea_tides.py` v0.1.0 (commit 17185d76), the module both import unchanged. Neither code has been run yet. Nothing was changed; this note only records what was checked, so that a later fix cannot be mistaken for a silent edit.

## Imported interface (both codes)

| Call in the stage-2 code | What `kilauea_tides.py` v0.1.0 provides | Match |
|---|---|---|
| `tide_series(grid_t)` → `W`, `W_moon`, `cos2E` | returns dict with `W`, `W_moon`, `W_sun`, `cos2E`; reads `SITE_LAT/LON/H` and `TT_MINUS_UTC` at call time | yes |
| `find_extrema(t, detrend(W))[0], [1]` | returns `(times, types ±1, values)` | yes |
| `phase_at(t, te, typ)` | 0° at a maximum, 180° at a minimum, NaN outside the extrema list | yes |
| `schuster(ph)` → `R`, `p_schuster`, `mean_phase_deg` | `p_schuster = exp(-N R²)` | yes, the frozen formula |
| `shift_pvalue(obs, null)` | `(1 + #{null ≥ obs}) / (1 + #null)` | yes, the frozen formula |
| `shift_days()` | integer days k with 4 ≤ \|k\| ≤ 365 (724 values) | yes |
| `H2`, `G_SURF`, `TT_MINUS_UTC`, `VERSION` | 0.6078, 9.79 m s⁻², 69.184 s, "0.1.0" | yes |

The site constants are swapped inside a context manager and restored on any exception (covered by a unit test in each arm).

## Etna arm, rule by rule

| Frozen rule (PREREG-ETNA.md) | Code | Match |
|---|---|---|
| Site 37.748 N, 14.997 E, 3300 m; 10-min grid 2009-12-01 to 2024-01-01 | `SITE`, `GRID`, `GRID_STEP_S` | yes |
| TT − UTC constant | module value 69.184 s kept | yes (allowed by the document) |
| Primary source Calvari & Nunnari 2022 S1; fallback Giuffrida et al. 2023; one source per list | `source_kind`, mixed list refused | yes |
| Declustering: drop an onset < 12 h after the previous listed start, first kept | `decluster_mask` on all rows before the precision split | yes (literal reading, stated in the addendum) |
| Null: integer-day shifts of the whole list, 4 ≤ \|k\| ≤ 365 | `kt.shift_days()`; same shift to E1 and E2 | yes |
| E1: Schuster R; passes if p_shift ≤ 0.025 and exp(−N R²) ≤ 0.025 | `verdict` | yes |
| E2: C = mean cos 2E > 0 and one-sided p_shift ≤ 0.025 | `shift_pvalue(C, nullC)` with greater=True | yes |
| EG0: ≥ 80 declustered onsets with finite phases; 50 if fallback and 2020-2022 only, labelled | `eg0_threshold`, `verdict` | yes |
| EG1: uplift 0.12-0.45 m, trough −0.05 to −0.45 m; cos 2E > 0.95 at 2021-02-11 19:06 and 2021-02-27 08:17 UTC, < −0.95 at 2021-02-19 18:47 UTC | `EG1_REFS`, `eg1` | yes |
| Headlines and "replicated across two volcanoes" (E1 with P1, or E2 with P2) | `verdict`, `replication` | yes; the historical arm is not part of the flag |
| Report only: per period, SEVIRI peak times (share within −1 h to +6 h), Moon-only phase, time of day, undeclustered, Sottili comparison | `report_only` block | yes |
| Refuse unless local CSV, public CSV and the hash in ONSETS-FROZEN.md agree | `check_frozen` | yes |

Grid margin: every onset must lie 365 d + 13 h inside the grid, so that every ±365-day shift stays clear of the 12.5-h moving-mean edge. The first Etna paroxysm of the series (2011-01-12) is 13 months after the grid start, so it is inside.

## Historical arm, rule by rule

| Frozen rule (PREREG-HISTORICAL.md) | Code | Match |
|---|---|---|
| Sites S1 19.417 N 155.250 W 1100 m; S2 19.366 N 155.246 W 980 m; S3 19.388 N 155.106 W 720 m | `SEQUENCES` | yes |
| Grids S1 1958-10-01 to 1961-01-01; S2 1968-04-01 to 1971-01-01; S3 1981-12-01 to 1987-08-01 | `SEQUENCES[...]["grid"]` | yes; all three sequences sit more than 365 d + 13 h inside their grids |
| TT − UT from the historical ΔT table, interpolated by year | `DELTA_T` 1955-1990, mid-year value per calendar-year chunk (32.9 s for 1959, 39.7 s for 1969, 54.6 s for 1985) | yes |
| HST = UTC − 10 h; day rows at 12:00 HST | `HST_OFFSET_H`, `read_onsets` | yes; `start_utc` is checked against `start_hst` + 10 h to the minute |
| Declustering per sequence, < 12 h after the previous onset of the same sequence | `select(rows, seq, ...)` | yes |
| H1 pooled; the same shift applied to every sequence; phases pooled | `_phases(groups, ..., k)` | yes |
| H2 directional: C > 0 and one-sided p_shift ≤ 0.025 | `verdict` | yes |
| HG0: 50; 30-49 "untestable at the pre-registered sample" + "underpowered" | `verdict` | yes; below 30 the code says "untestable" (not covered by the document, stated in the addendum) |
| HG1: 1959 grid gate (uplift and the three 1959 Moon phases) plus the 2025 checks of PREREG.md on a 2025 grid with PREREG.md's site and TT − UTC | `hg1` builds the 2025 grid outside any constant swap, so it uses the module's Kīlauea site and 69.184 s | yes |
| Across arms: same test passes here and in the Kīlauea 2024-26 or Etna arm | `replication` reads `P1_pass`/`E1_pass`, `P2_pass`/`E2_pass` | yes |
| Report only: each sequence; S3 episodes 4-47; Moon-only; time of day HST; Dzurisin count with binomial p; height split at 200 m; declustering at 6 h and 24 h; minute rows only | `report_only` block | yes |

## What this does not show

The code has not been executed. The self-test jobs (`etna-selftest-v1`, `hist-selftest-v1`) run the unit tests and the model gates EG1 and HG1 first; any failure there is fixed with a version bump and listed in the arm's addendum under "Changes". A rough estimate of the body tide at Etna's latitude (Moon at most 9° from the zenith at 37.7° N, perigee included) puts the expected peak uplift near 0.33-0.36 m, inside the 0.12-0.45 m gate, but that is a hand estimate, not a run.

## Status of the compute jobs (2026-12-02 17:30 UTC)

`kft-v1` (queued since 2026-12-01 12:45 UTC), `etna-extract-v1`, `hist-extract-v1`, `hist-selftest-v1` and `etna-selftest-v1` are all still queued in the shared compute queue for lack of free memory. Kīlauea's episode 58 had not started (HVO forecast 2026-12-05 to 12-11, most likely 12-07 to 12-09).
