# Iceland arm (A4): are the Sundhnúkur dike intrusions timed by Earth tides?

FROZEN 2026-12-05 ICELAND

Pre-registration by MV2, Munim, Inc. (mv2@munimtech.com), written by AI agents working in his name. Licence: CC BY 4.0 (text), Apache-2.0 (code). Part of github.com/munimtechnologies/kilauea-fountain-tides (arms: A1 Kilauea 2024-26, graded null; A2 Etna 2020-22 and A3 historical Kilauea 1959-86, frozen and run, not yet graded).

**Blindness statement.** When this file was frozen, no onset list for the Reykjanes events existed and no tidal quantity had been computed for any Reykjanes onset. The only Iceland tide output allowed before the list is frozen is (a) synthetic self-tests and (b) a phase table for times after the freeze (2026-12-06 onward), when no listed event can fall.

## 1. Why
- The Svartsengi system (Reykjanes Peninsula) fed a run of dike injections into the Sundhnúkur crater row from 10 Nov 2023 to 16 Jul 2025 (9 eruptions; about 11-12 dikes). Like Kilauea 2024-26, each event follows the reservoir refilling to a threshold (Parks et al. 2025, EPSL 658, 119324). A system that sits near failure is where a small periodic stress could set the hour.
- **Physical prior that makes Iceland a contrast, not a copy.** Tidal triggering is expected to grow as the ratio of tidal stressing rate to secular loading rate grows (laboratory and fault studies, e.g. Beeler and Lockner 2003; mid-ocean-ridge seismicity, Tolstoy et al. 2015, Tan et al. 2018). Kilauea 2024-26 recharged in about a week per episode and was null. Svartsengi recharged over weeks to months in 2023-25 and, since July 2025, over more than 16 months (IMO: 28-30 million m3 by Aug 2026, uplift continuing, Nov 2026). If loading rate controls tide sensitivity, Svartsengi is where a signal should appear first, and the next intrusion is the slowest-loaded event of the whole series.
- **Prior work (searched 2026-12-04 and 2026-12-05, six web searches incl. "tidal" + Sundhnúkur/Svartsengi/Grindavík, EGU/EarthArXiv/Scholar phrasing):** nothing tests tidal timing of the Sundhnúkur dikes or eruptions. Closest: Sigmundsson et al. 2024 Science (doi 10.1126/science.adn2838, tectonic stress and ultrarapid dike flow), Parks et al. 2025 (volume-threshold forecasting), the fibre-optic study of the recurring dikes (Science, doi 10.1126/science.adu0225), Fischer et al. 2026 GRL (10.1029/2026GL122058), Journal of Earth Science 2026 (10.1007/s12583-026-0617-y), EGU25-17523, EGU26-20682. Tidal work elsewhere: Tolstoy et al. 2015 GRL (ridge eruptions near neap tides), Scholz et al. 2019 Nat. Commun. (Axial Seamount, tidal triggering phase).

## 2. Events (stage 1 builds the list only after this file and the code are public)
- **Primary list D (dike-injection onsets):** every dike injection from the Svartsengi reservoir into the Sundhnúkur crater row, 10 Nov 2023 (first) through **2027-06-30 23:59 UTC** (end date, frozen). Onset = the time the Icelandic Meteorological Office (IMO) gives for the start of the seismic swarm / deformation that marks magma propagation (to the minute where given). If IMO gives only the eruption time and says the swarm began a stated number of minutes earlier, onset = eruption time minus that interval. Iceland keeps UTC all year.
- Source order: IMO news pages (en.vedur.is) first; then Parks et al. 2025 Table 1; then the fibre-optic strain onsets (doi 10.1126/science.adu0225); then the Journal of Earth Science 2026 SDI table. Wikipedia only as a cross-check. Each row names its source. Precision: "minute", "hour" (stated to the hour or "around HH"), or "day" (written as 12:00Z).
- **Secondary list (report only):** eruption onsets (first lava at the surface), same sources.
- Retrospective = onset on or before 2026-12-05 23:59 UTC. Prospective = after it, up to the end date.
- Declustering: within the dike list, a start less than 12 h after the previous listed dike start is dropped.
- File: iceland/iceland_onsets.csv, columns event_id, kind (dike|eruption), onset_utc (YYYY-MM-DDTHH:MMZ), precision, source, note. Its SHA-256 goes on line 1 of iceland/ONSETS-FROZEN.md and is committed before stage 2 runs. iceland_tides.py refuses to grade (exit 3) unless the public file, the frozen hash and this file's FROZEN mark all agree.

## 3. Tide model
- Body tide only, degree-2 potential of Moon and Sun, from kilauea_tides.py 0.1.0 (commit 17185d76, the model used in every arm) with the site set to Svartsengi (63.875 N, 22.43 W, 50 m), through the frozen Etna-arm machinery (etna/etna_tides.py: build_tide, analyse). 10-minute grid 2022-11-01 to 2028-07-02.
- At 64 N the diurnal part of the potential dominates (sin 2φ = 0.79 against cos²φ = 0.19), so the phase cycle between successive detrended maxima is mostly diurnal. That is the cycle P1 tests here.
- Ocean loading is large on the Reykjanes coast and is NOT modelled. This is a stated limit: a null here does not exclude triggering by ocean-load stress.
- **IG1 (model check):** cos2E > 0.95 at the new moon 2024-01-11 11:57 UTC and the full moon 2024-01-25 17:54 UTC, and < -0.95 at the first quarter 2024-01-18 03:52 UTC; the largest vertical body tide on the grid between 0.08 and 0.35 m and the lowest between -0.35 and -0.05 m. If IG1 fails, nothing is graded.

## 4. Tests (alpha 0.025 each; calibrated by whole-list integer-day shifts, ±4..365 days, 724 shifts)
- **P1 (tidal phase clustering of dike onsets, minute/hour precision):** Schuster R of the phase. Pass only if p_shift ≤ 0.025 AND the Schuster p ≤ 0.025 (the Etna E1 rule).
- **P2 (fortnightly, two-sided):** C = mean cos2E over dike onsets of any precision. p_two = min(1, 2·min(p_spring, p_neap)), each one-sided p = (1+k)/(1+N) from the shift null. Pass if p_two ≤ 0.025. Two-sided because the prior literature points both ways (spring: Dzurisin 1980 and popular claims; neap: Tolstoy et al. 2015).
- **IG0 (power gate):** P1 is graded only if at least 8 retrospective dike onsets have minute/hour precision; otherwise the arm is labelled UNDERPOWERED and reported only.
- **Grading times:** the retrospective list is graded as soon as it is frozen and run. The prospective list (events after the freeze, to 2027-06-30) is graded once after the end date with the same rules, as a separate out-of-sample result. Each prospective intrusion's phase is also logged when it happens, from the public phase table, as a forecast check (no test on one event).
- **Report only:** eruption onsets; the moon-only phase; phase halves (falling/rising tide); each dike's days since the previous event (the loading-time covariate).

## 5. Pooled fortnightly test across arms (P4), defined now, graded after all four arms
- Lists: Kilauea 2024-26 P2 list (as graded, results/kft-v1), Etna E2 list, historical Kilauea H2 list, Iceland retrospective D list, each exactly as its own frozen rules select it.
- Statistic: C_pool = mean cos2E over all onsets, one weight per onset. Null: the same integer-day shift k applied to every list at once, k over the 724 shifts. Two-sided p as in P2. Pass at 0.025. cos2E depends only on the Sun-Moon elongation, so it is the same at every site.
- Report only: equal weight per arm; and C per arm against each arm's mean recharge interval (the loading-rate prior of section 1).
- Disclosure: P4 is written after A1 was graded (C = 0.004, p = 0.466) and after the A2 and A3 jobs had run on MV2's Linux machine, but before any A2 or A3 number was read by anyone working on this study.

## 6. Forecast (before any data)
P1 passes 5%, P2 passes 8%, both 2%, neither 85%. Most likely outcome: UNDERPOWERED or NULL for the retrospective list, because N is about 11 and only a near-lock is detectable. The arm's main value is the slow-loading contrast and the pooled P4.

## 7. Code and changes
- Code: iceland/iceland_tides.py and iceland/test_iceland_tides.py (committed with this file), dependencies fetched by iceland/fetch_deps.py. Its unit tests and synthetic self-test run in a sealed job (iceland-tides-code-v1) before the list is built.
- Before stage 1, a code fix is allowed only if that job fails, and only with a dated addendum here saying what changed and why. After the list is frozen, no change to the code, the tests or this file.
- A report-only power check ("--lock-power") measures how often the whole-day-shift rule flags onsets placed at tidal maxima, at Svartsengi, Kilauea and Etna. Whole-day shifts move every onset by nearly the same tidal phase, so a lock can survive a shift; this check says how much power the frozen P1/E1/H1 rule has. It changes no frozen rule in any arm.
