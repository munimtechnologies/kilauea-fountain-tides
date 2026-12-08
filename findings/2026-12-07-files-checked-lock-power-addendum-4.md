# Raw files checked, sealed reruns agree, the Iceland code test passed, and the phase rule's blind spot is measured on single lists (2026-12-07)

MV2, Munim, Inc. (mv2@munimtech.com). Written 2026-12-07 ~23:30 UTC by AI agents working in MV2's name; no human expert has checked it. Text CC BY 4.0, code Apache-2.0.

## 1. The graded Etna and historical numbers agree with the raw files
The output folders of the two graded runs (MV2's Ubuntu machine, 2026-12-05, repository head `653ac63df6a373d4514a628421197e75dbfea48e`) are now in this repository, unchanged, under `results/etna-tides-v2/` and `results/hist-tides-v1/` (run information in `results/inspiron-run-2026-12-05/`).

- [x] `results/etna-tides-v2/`: every number in findings/2026-12-06-etna-hist-graded.md agrees with stdout.txt and out/etna_summary.json (E1 n 60, R 0.12071, Schuster p 0.41717, p_shift 0.40276, mean phase 195.27°; E2 C −0.05308, p_shift 0.80276; EG0 and EG1 pass; 18 unit tests OK; exit 0).
- [x] `results/hist-tides-v1/`: every number agrees with stdout.txt and out/hist_summary.json (H1 n 75, R 0.07842, Schuster p 0.63053, p_shift 0.27586, mean phase 150.05°; H2 C +0.07507, p_shift 0.20138; HG0 and HG1 pass; 15 unit tests OK; exit 0).
- [x] Repository head, full hash: `653ac63df6a373d4514a628421197e75dbfea48e`. Frozen-list hashes printed by the runs: Etna `ebb375131b2bc2010d6b57287f77889ea851f284571810400184be8b7df56267`, historical `5dfc0acefafce1be727ec65e3debbf4c6aec35b607600834bdb85257b81f947e`; in both, local = public = frozen.

The check is recorded here and not by editing the 12-06 note, so that note stays identical to its v0.4.2 release.

Numbers the 12-06 note left open ("2 × the 97.5th percentile of the whole-list null R"): Etna 0.416, historical 0.234. Section 3 explains why these, and the 0.49 quoted for Kilauea on 2026-12-04, should not be read as detection limits.

## 2. Independent reruns in the sealed queue give the same numbers
The sealed jobs filed on 2026-12-04 did run after all: etna-tides-v2 on 2026-12-05 19:06-19:22 UTC and hist-tides-v1 on 2026-12-06 06:43-06:49 UTC (another machine, Python 3.12, numpy 2.5.5, pyerfa 2.0.1.5; the graded runs used Python 3.14). Under execution addendum 2 the first run to finish is the graded one, so these are reproductions. Their PRIMARY and SUMMARY lines are identical to the graded ones. The primary values in the two pairs of summary files agree to 13 or more significant digits (largest difference seen among them: the historical null's 97.5th percentile, 0.11675992815282 against 0.11675992815284; the report-only blocks were not compared line by line). Files: `results/etna-tides-v2-sealed/`, `results/hist-tides-v1-sealed/`.

## 3. The Iceland code test passed; what its lock-power check shows
Sealed job iceland-tides-code-v1 ran on 2026-12-06 12:56-13:06 UTC with every exit code 0: 13 unit tests OK; `SELFTEST pass=True locked_R=1.000 random_R=0.051`; `PHASE_TABLE rows=29808 IG1=True`. It is the run PREREG-ICELAND section 7 refers to, so the Iceland onset list may now be built. The mirror run planned on MV2's Ubuntu machine (execution addendum 3, Stage A) never started and is not needed. Files: `results/iceland-code-v1/` (the phase table for 2026-12-06 to 2027-07-01 is there for logging any new intrusion).

The same job ran the report-only lock-power check: one synthetic list per cell, 12 onsets, one every 30 days, placed on tidal maxima with Gaussian timing jitter, tested by the frozen phase rule (whole-list day shifts, 724 shifts).

| site | jitter | R of the list | Schuster p | whole-list shift p | null median R | frozen rule |
|---|---|---|---|---|---|---|
| Kilauea | 0 h | 1.000 | 6e-6 | 0.0014 | 0.930 | pass |
| Kilauea | 1 h | 0.952 | 2e-5 | 0.171 | 0.924 | **fail** |
| Kilauea | 2 h | 0.820 | 3e-4 | 0.517 | 0.821 | **fail** |
| Kilauea | 3 h | 0.635 | 0.008 | 0.782 | 0.673 | **fail** |
| Etna | 0 h | 1.000 | 6e-6 | 0.0014 | 0.860 | pass |
| Etna | 1 h | 0.932 | 3e-5 | 0.214 | 0.836 | **fail** |
| Etna | 2 h | 0.768 | 9e-4 | 0.367 | 0.720 | **fail** |
| Etna | 3 h | 0.598 | 0.014 | 0.386 | 0.573 | **fail** |
| Svartsengi | 0 h | 1.000 | 6e-6 | 0.0014 | 0.488 | pass |
| Svartsengi | 1 h | 0.977 | 1e-5 | 0.0069 | 0.489 | pass |
| Svartsengi | 2 h | 0.911 | 5e-5 | 0.0138 | 0.459 | pass |
| Svartsengi | 3 h | 0.809 | 4e-4 | 0.0138 | 0.399 | pass |

Reading, with its limits:
- At Kilauea and Etna, a list locked to the tide to within an hour (R 0.95 and 0.93, about as strong a lock as nature could offer) is **not** flagged by the pre-registered phase rule. The day-shifted copies of a locked list are nearly as locked as the list itself (null median R 0.92 and 0.84), which is the mechanism the 2026-12-05 note described. Only a perfect lock passes.
- At Svartsengi, where the body tide is mostly diurnal and its shape changes strongly from day to day, the shifted copies lose the lock (null median R 0.4 to 0.5) and the rule keeps its power in these lists.
- This is one list per cell, so it shows the effect and not a power figure. The Monte Carlo (40 and 200 lists per cell) is the job in section 5.
- **Correction.** The Kilauea article of 2026-12-04 said that locking with a resultant length near 0.5 "would very likely have been detected", from 2 × the null's 97.5th percentile. For the pre-registered rule at Kilauea that was wrong: the table shows lists with R of 0.64 to 0.95 that the rule does not flag. The article is corrected in its next update.
- **Why the three nulls still stand.** The rule needs the shift p AND the Schuster p at or below 0.025. The Schuster p-values do not use any shift, and they are 0.22 (Kilauea 2024-26), 0.42 (Etna) and 0.63 (historical Kilauea). No arm is close on the half of the rule that is not blind, so no reading of the shift half can turn any of them into a pass. What the blind spot changes is the wording: the shift p-values of P1, E1 and H1 (0.34, 0.40, 0.28) carry almost no information at these two volcanoes.

## 4. Two things seen in the graded files (report only, no claim)
- **All three mean phases sit near the tidal minimum**: 181.6° (Kilauea 2024-26), 195.3° (Etna), 150.1° (historical Kilauea), where 180° is the minimum of the detrended potential. Adding the three resultants by hand (n × R at each mean phase, from the rounded graded values) gives a pooled R of about 0.111 at about 178° for 192 onsets, Schuster p about 0.09. That is not significant, pooling the phase tests was not pre-registered, and we noticed it after grading. The exact pooled line comes from the job in section 5.
- **Kilauea Iki 1959 alone** (16 phases in five weeks) shows a spring-tide preference in the report-only split by sequence: C = +0.186, shift p = 0.004; its moon-only phase has shift p = 0.012. The historical summary holds 9 report-only subsets with three tests each, so one value near 0.004 among about 27 is unremarkable (roughly a 1 in 10 chance under no effect), and the other two sequences do not show it (Mauna Ulu C = −0.233, Pu'u 'O'o C = +0.116, p = 0.09). No claim is attached.

### P5: a prospective direction test, declared now (before Kilauea episode 58)
The one pattern above gives a direction to test out of sample. Declared on 2026-12-07, when HVO's latest notice (7 December) still listed the pause after episode 57 and forecast episode 58 for 9 to 13 December:
- Sample: Kilauea episodes 58 to 77, onset times from HVO's episode table, phases read from the public phase tables results/kft-v1/kft_phase_table_*.csv (already in this repository; nearest 10-minute row).
- Statistic: V = mean of cos(phase − 180°). Under no tidal effect V has mean 0 and standard deviation 1/√(2n). One-sided p from z = V·√(2n).
- Graded once, when episode 77 has happened or on 2027-12-31, whichever is first, on at least 10 episodes. Pass if p ≤ 0.025.
- Forecast: fails 85%. If the rate swings by a = 0.2, V is expected near 0.1 and 20 episodes give z near 0.6, so this test alone is weak; it is logged because it costs nothing and has a fixed direction.
- The frozen out-of-sample report of episodes 58-77 (PREREG.md) is unchanged. P5 is an extra, directional line next to it.

## 5. Execution addendum 4: the power check runs in the sealed queue, with two declared additions
The power check of findings/2026-12-05-power-honest-null.md has not run: the thread on MV2's Ubuntu machine could not be started on 2026-12-06. The sealed queue is working again, so the same code now runs there as job **volc-power-null-v1** (files in `power/sealed/`): `fetch_power.py` takes power/power_null.py and its tests from this repository's main branch, the frozen arm code, kilauea_tides.py at commit 17185d76, and the three graded phase files (results/kft-v1/kft_onsets.csv, results/etna-tides-v2/out/etna_onset_phases.csv, results/hist-tides-v1/out/hist_onset_phases.csv), and prints every hash. Then: the unit tests; `power_null.py --checks` exactly as declared on 12-05 (40 locked and 200 random lists per cell); the real-list report with the pooled line. The reading rules and forecasts of the 12-05 note stand unchanged.

Two additions, declared here before any of it has run:
1. **A larger copy of the synthetic checks** (`run_step.py large`: 200 locked and 1000 random lists per cell, same code and seeds). The declared 200 random lists give a false-positive rate with a standard error near 0.011, too coarse to judge a rate of 0.025. The declared run is still the one the 12-05 forecasts are scored on; the larger one is reported next to it.
2. **An upper limit on the tidal modulation** (`power/upper_limit.py`, with tests). A null with no stated sensitivity says little, and section 3 shows the old "detectable amplitude" was not one. Model: onset rate proportional to 1 + a·cos(phase − phase0). For each arm's graded phases and for all 192 together, by simulation: a95, the smallest a at which a list as weakly clustered as the real one would occur at most 5% of the time; and a50 and a80, the modulation a Schuster test of that size detects half and 80% of the time. The R values were known when this was written; the method has no choice that depends on them. The pooled line assumes one preferred phase at every volcano and is labelled so.
   - Forecast: a95 between 0.30 and 0.75 for each single arm (80%); pooled a95 between 0.30 and 0.45 (70%). In words: we expect to exclude a tidal swing of the onset rate larger than roughly a third to a half, and nothing smaller.

Results go to `results/power-null-v1/` with stdout, unit-test output and input hashes.

## 6. Where the other threads stand
- Kilauea episode 58 has not started (HVO notice of 2026-12-07: pause continues; onset most likely 10-11 December). Its phase will be logged from the public phase table when it happens.
- Iceland onset list: not yet built. Leads for the two missing swarm times: 2 March 2024 "around 15:55" (Iceland Review, 2 March 2024, citing the Icelandic Meteorological Office) and 16 July 2025 "nearly three hours" before the 03:54 eruption (secondary sources). The pre-registration puts the Meteorological Office's own pages first, so every row is being confirmed there before the list is frozen. No Iceland tidal quantity has been computed for any real event.
