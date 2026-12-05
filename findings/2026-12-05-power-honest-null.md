# A power-honest null for the tidal-phase tests, declared before the Etna, historical and Iceland phases are read (2026-12-05)

MV2, Munim, Inc. (mv2@munimtech.com). Written 2026-12-05 ~19:30 UTC by AI agents working in MV2's name; no human expert has checked it. Text CC BY 4.0, code Apache-2.0 (power/power_null.py, power/test_power_null.py).

**State of knowledge when this was written.** A1 (Kilauea 2024-26) is graded and published (P1 R = 0.163, p_shift = 0.339; P2 C = 0.004, p = 0.466). The A2 (Etna) and A3 (historical Kilauea) jobs have run on MV2's Linux machine, but nobody working on this study has read any number from them: the hands report of 2026-12-05 03:35 UTC contains exit codes only. A4 (Iceland) has no onset list yet. No Iceland tidal quantity has been computed for any real event.

## 1. The problem
Every arm calibrates its phase statistic (Schuster R) by shifting the whole onset list by the same whole number of days (724 shifts, ±4 to ±365 d). A whole-day shift moves every onset by nearly the same tidal phase: the lunar semidiurnal tide comes about 50 minutes later each day, so each onset's phase rotates by about −24° per day of shift, and the solar tides do not move at all. R does not change when all phases rotate together. So a list that is truly locked to the tide keeps nearly the same R under every shift, and the whole-list p_shift has little room to fall below 1/2. The frozen rules P1 (A1, A4), E1 (A2) and H1 (A3) require p_shift ≤ 0.025 AND Schuster p ≤ 0.025, so they may have almost no power against the very effect they look for. The rotation is not exact in the real tide (mixed diurnal and semidiurnal tides, the 14.8-day spring-neap and 13.7-day declination cycles change the tide's shape), which is why the published Kilauea shift null was not degenerate (observed R 0.163; null median 0.140, 97.5% quantile 0.245; results/kft-v1/kft_summary.json). For a nearly random list like Kilauea's, small changes of tide shape move R a lot; for a strongly locked list they may not. How much power is left must be measured, not assumed.

The fortnightly tests (P2, E2, H2, P4) are not affected: cos 2E changes with the shift in a way that differs between onsets, so the shift null is a fair null there.

## 2. What we add (report only)
**Independent-shift null.** Each onset is moved by its own random whole number of days, drawn from the same 724 shifts; 20,000 draws; p = (1 + #{R_null ≥ R_obs}) / (1 + draws). This keeps every onset's clock time (a daytime reporting habit or a daily cycle cannot fake a tidal phase through the solar tides) and keeps each onset within a year of its real date, but scrambles the lunar phase. It is the null the Schuster test approximates, with the clock-time confound removed.

**Checks on synthetic lists** (power_null.py --checks), at Svartsengi, Kilauea and Etna with the frozen body-tide model (kilauea_tides.py 0.1.0 at commit 17185d76, built through etna/etna_tides.py):
- Power: 40 lists of n = 12 (one onset per 30 days) and n = 57 (one per 7 days) placed on tidal maxima with Gaussian timing jitter of 0, 1, 2 and 3 hours; the share of lists flagged by Schuster alone, by the whole-list shift null, by the independent-shift null, by the frozen rule and by the power-honest rule (independent-shift p AND Schuster p ≤ 0.025).
- Size: 200 random lists of n = 12 and n = 57 over one year, once uniform in time and once restricted to 08:00-16:00 local solar time; the false-positive rate of each test at 0.025.

**Real lists** (power_null.py --kilauea --etna --historical [--iceland]): the onsets each arm's frozen script put into its phase test, read from that script's own output file (results/kft-v1/kft_onsets.csv; etna_onset_phases.csv rows with in_E1 = 1; hist_onset_phases.csv rows with in_H1 = 1; iceland_onset_phases.csv retrospective dike rows). Phases are recomputed with the arm's own tide builder and checked against the file (tolerance 2°; a failure is reported, not hidden). Reported for each arm: n, R, Schuster p, whole-list p (should reproduce the graded value), independent-shift p, and both rule outcomes. With two or more arms, a pooled report-only line (all onsets, each phase from its own site's tide).

## 3. How it will be read (fixed now)
- Graded verdicts do not change. Each arm's article and results table show the frozen verdict first.
- If the checks show the frozen rule has little power (frozen-rule share below 0.5 for n = 12 at 0-1 h jitter at a site), every null P1/E1/H1 result at that site is described as "not tested with adequate power by the pre-registered rule", and the independent-shift result is given next to it as the informative number. The Kilauea article's "detectable modulation amplitude" of about 0.49 (2 × the whole-list null's 97.5% quantile) is re-stated in its next update with the measured power.
- If an arm fails its frozen rule but passes the power-honest rule (independent-shift p ≤ 0.025 AND Schuster p ≤ 0.025), it is reported as "phase clustering under a null declared before the data were read, not a pre-registered pass", with the number of tests run across arms (four arms plus a pooled line) stated next to it. It is not called a detection on its own.
- If the size check shows Schuster alone exceeds 0.05 on daytime-only lists while the independent-shift null stays near 0.025, that is evidence the clock-time confound is real, and Schuster-only claims in the prior literature on eruption timing would need the same check (stated as a question, not a claim about any paper).

## 4. Forecast (before any check ran)
- Frozen rule, locked lists, 0-1 h jitter: flagged in under 20% of lists at every site (70%).
- Power-honest rule, locked lists, n = 12, 0-1 h jitter: flagged in over 80% of lists at every site (75%).
- Independent-shift null, uniform random lists: false-positive rate between 0.01 and 0.045 in all six cells (85%).
- Daytime-only lists: Schuster alone above 0.05 in at least one cell (40%).
- Real lists: no arm passes the power-honest rule (80%).

## 5. Where it runs (execution addendum 3)
The sealed queue has had no free memory for this study's jobs since 2026-12-04 02:37 UTC (etna-tides-v2, hist-tides-v1) and 2026-12-05 14:59 UTC (iceland-tides-code-v1). As with addenda 1 and 2, the same code may also run on MV2's Ubuntu machine, now with inspiron/run_power.sh. It clones this repository at its current head into ~/mv2-jobs/volc-power, builds its own Python environment from the top-level requirements.txt, and:
1. Stage A runs exactly the queued job iceland-tides-code-v1 (python fetch_deps.py; python -m unittest -v test_iceland_tides; iceland_tides.py --selftest, --lock-power, --phase-table 2026-12-06 2027-07-01). The first of the two runs to finish with every exit code 0 is the one PREREG-ICELAND section 7 refers to; the other is a reproduction.
2. Stage B runs the unit tests of power/power_null.py, then --checks, then the real-list report on the Kilauea file in this repository and, where they exist on that machine, the Etna and historical output files written by inspiron/run_tides.sh (read only).
Nothing in any pre-registration, onset list, gate, null or threshold changes. Results are committed under results/iceland-code-v1/ and results/power-null-v1/ with their stdout, unit-test output and input hashes.
