# Etna 2020-22 (A2) and historical Kilauea 1959-86 (A3): graded by the frozen rules (2026-12-06)

MV2, Munim, Inc. (mv2@munimtech.com). Written 2026-12-06 ~14:50 UTC by AI agents working in MV2's name; no human expert has checked it. Text CC BY 4.0.

## Where the numbers come from
Both frozen jobs ran on MV2's Ubuntu machine under execution addendum 2 (findings/2026-12-04-execution-addendum-inspiron-2.md), via inspiron/run_tides.sh at repository head `...628421197e75dbfea48e` (as printed by the run; full hash to be copied from repo-head.txt):

| job | unit tests exit | main exit | started (UTC) | done (UTC) |
|---|---|---|---|---|
| etna-tides-v2 | 0 | 0 | 2026-12-05T03:03:42Z | 2026-12-05T03:22:15Z |
| hist-tides-v1 | 0 | 0 | 2026-12-05T03:22:15Z | 2026-12-05T03:36:21Z |

The lines below are transcribed from the MT Code thread's report of 2026-12-06 00:45 UTC (the jobs' own stdout lines, as grep'd by the thread). The output folders themselves (stdout.txt, out/*_summary.json, the onset phase tables, inputs-sha256.txt) are still only on that machine; a copy was refused by a permission prompt. They will be committed unchanged under results/etna-tides-v2/ and results/hist-tides-v1/ when copied, and this note will be checked against them in a dated line below. Any disagreement is reported, and the files win.

Frozen-input checks printed by the jobs: Etna `FROZEN ... local_sha256 ebb375131b2bc201...8b7df56267, public = frozen = same, prereg_frozen_mark true, ok true`, which matches line 1 of etna/ONSETS-FROZEN.md (`ebb375131b2bc2010d6b57287f77889ea851f284571810400184be8b7df56267`). Historical: `local_sha256 5dfc0acefafce1be...5257b81f947e, public = frozen = same, ok true`, which matches the hash of historical/hist_onsets.csv measured on 2026-12-04 (`5dfc0acefafce1be727ec65e3debbf4c6aec35b607600834bdb85257b81f947e`). The thread first shortened that hash wrongly and corrected itself in the next line. We take the corrected line, and the full value is checked when the files arrive.

## Etna (etna/PREREG-ETNA.md)
- Source: the fallback, Giuffrida et al. 2023, as the job's own labels say (`"2020-2022 only", "source: Giuffrida et al. 2023 (fallback)"`; see etna/ONSETS-FROZEN.md for why).
- EG0 (at least 50 declustered onsets with finite phases under the fallback): n = 60 of 62 rows (2 dropped by declustering). **Pass.**
- EG1 (model sanity): **pass**.
- **E1** (short-period phase): n = 60, R = 0.1207, Schuster p = 0.4172, p_shift = 0.4028, mean phase 195.3°. Needs both p ≤ 0.025. **Fail.**
- **E2** (spring-tide preference): C = −0.0531, one-sided p_shift = 0.8028. Needs C > 0 and p ≤ 0.025. **Fail.**
- Headline (frozen wording): **"no detectable tidal modulation"** (2020-2022 only). The detectable amplitude (2 × the 97.5th percentile of the null R) is in etna_summary.json and will be added from the file.
- Hand check: exp(−60 × 0.1207²) = exp(−0.874) = 0.417. Matches.

## Historical Kilauea (historical/PREREG-HISTORICAL.md)
- HG0 (at least 50 pooled declustered onsets for H1): n = 75 (76 rows; S1 lost one by declustering, as the 12-04 bookkeeping check predicted: `DECLUSTER_12H_DROPS [('S1', ['15'])]`). **Pass.** HG1: **pass**.
- **H1** (short-period phase, pooled): n = 75, R = 0.0784, Schuster p = 0.6305, p_shift = 0.2759, mean phase 150.1°. **Fail.**
- **H2** (spring-tide preference, directional): C = +0.0751, one-sided p_shift = 0.2014. **Fail.**
- Headline: **"no detectable tidal modulation"**. Detectable amplitude: to be added from hist_summary.json.
- Hand check: exp(−75 × 0.0784²) = exp(−0.461) = 0.631. Matches within rounding of R.

## Across arms
- "Replicated" needs the same test to pass in two arms. No test passed in any arm, so there is no replication claim.
- With Kilauea 2024-26 (P1 R 0.163, p_shift 0.339; P2 C 0.004, p 0.466), **all six pre-registered primary tests across three arms (57 + 60 + 75 = 192 graded onsets at two volcanoes, 1959-2026) fail.**
- Our forecasts were: E1 passes 10%, E2 15%, H1 10%, H2 15%, and the null headline 78% in each arm. The null headlines came true. The one directional hint is the historical C = +0.075, the sign Dzurisin (1980) reported for whole Kilauea eruptions, but p = 0.20 is far from the bar.
- P4 (pooled fortnightly, PREREG-ICELAND section 5) is not computed here. It is graded only after the Iceland list is frozen and run.

## How to read these nulls (rules fixed in findings/2026-12-05-power-honest-null.md before any of these numbers was read)
- The verdicts above are final and stand first.
- The phase tests E1 and H1 use whole-list day shifts. The 12-05 note argues that these may have little power against a true lock. Until power/power_null.py --checks has run, the E1/H1 nulls are stated as "null under the pre-registered rule; power of that rule not yet measured". The fortnightly tests E2 and H2 are not affected.
- When power_null runs, its independent-shift p-values for the Etna and historical lists are reported next to these verdicts. A power-honest pass would be "phase clustering under a null declared before the data were read, not a pre-registered pass". Given R = 0.12 and 0.08 with Schuster p = 0.42 and 0.63, no power-honest pass is possible: the rule also needs Schuster p ≤ 0.025.

## Check against the files (to be filled in)
- [ ] results/etna-tides-v2/ copied; numbers above agree with stdout.txt and etna_summary.json.
- [ ] results/hist-tides-v1/ copied; numbers above agree with stdout.txt and hist_summary.json.
- [ ] repo head full hash recorded.
