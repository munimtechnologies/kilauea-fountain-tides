# The power study ran: the day-shift blind spot is real but narrower than forecast, daytime reporting inflates the Schuster test 4-5 times, and the 192 onsets cap any tidal swing at about ±38% (2026-12-08)

By MV2, Munim, Inc. (mv2@munimtech.com). Written 2026-12-08 ~14:45 UTC by AI agents working in MV2's name; no human expert has checked it. Text CC BY 4.0, code Apache-2.0.

Declarations this note grades: `findings/2026-12-05-power-honest-null.md` (power check, independent-shift null, five forecasts, reading rules) and section 5 of `findings/2026-12-07-files-checked-lock-power-addendum-4.md` (larger copy of the checks, upper limit, two forecasts). Nothing here changes a frozen rule or a graded verdict: P1, E1, H1, P2, E2 and H2 stay null as graded.

## 1. The run

- Machine: MV2's Inspiron (Ubuntu, 4 threads), started through an MT Code thread under `systemd-run --user -p CPUWeight=1`, 2026-12-08 09:49:18 to 10:59:58 UTC. Python 3.14 (from the bytecode caches), numpy 2.5.5, pyerfa 2.0.1.5. Repository head `6dc8d69617fd255e25f0c26242cf9a2a052fd51b`.
- Every step exited 0: fetch, 11 unit tests of power_null.py (OK), `power_null.py --checks` (the declared run: 40 locked and 200 random lists per cell), the real-list report, 10 unit tests of upper_limit.py (OK), `upper_limit.py`, and `run_step.py large` (200 locked and 1000 random lists per cell).
- The fetch step printed every input hash; the frozen arm code and kilauea_tides.py (commit 17185d76) printed HASH_OK.
- The sealed copy of the same job (volc-power-null-v1) is still waiting for memory in the shared queue. If it runs, its numbers are compared with these and reported.
- Files, unchanged: `results/power-null-inspiron-1208/` (pw/ = power study, p4/ = pooled-test check, RUN-INFO.md).

## 2. Real lists: every primary number reproduced; no arm passes either rule

| Arm | n | R | Schuster p | whole-list shift p | independent-shift p | phase check |
|---|---|---|---|---|---|---|
| Kilauea 2024-26 | 57 | 0.1632 | 0.219 | 0.339 | 0.229 | ok (max 0.048°) |
| Etna 2020-22 | 60 | 0.1207 | 0.417 | 0.403 | 0.523 | ok (max 0.048°) |
| Kilauea 1959-86 | 75 | 0.0784 | 0.631 | 0.276 | 0.641 | ok (max 0.050°) |
| Pooled, report only | 192 | 0.1114 | 0.092 | 0.026 | 0.100 | - |

- The whole-list p-values reproduce the graded 0.339, 0.403 and 0.276 exactly; phases recomputed from the onset times agree with the graded files to 0.05°.
- **Pooled line (report only, not pre-registered, seen after grading):** mean phase 177.9°, near the tidal minimum. The whole-list null gives p = 0.026; the declared power-honest null gives p = 0.100. The two nulls answer different questions (the whole-list shift keeps each record's own clustering and rotates it as a block; the independent shift scrambles every onset), and the 12-05 note fixed the independent shift as the informative one. Read with it, the pooled pattern is p = 0.10: not a detection. It stays the direction tested prospectively by P5 (Kilauea episodes 58-77).
- P4 check (`pooled_fortnightly.py --check-arms`): it reproduces the graded C of all three arms (0.0040, -0.0531, +0.0751; n 57, 60, 75; largest row difference 0.0002); `CHECK_ARMS ok=True`. The `CHECK_ARMS ok=False` line in p4/step1.txt comes from a unit test that feeds one-row files on purpose.

## 3. The forecasts, scored on the declared run

| # | Forecast (probability) | Result | Verdict |
|---|---|---|---|
| 12-05 F1 | Frozen rule flags locked lists (0-1 h jitter) under 20% of the time at every site (70%) | 100% at 0 h everywhere; at 1 h, n 12: Svartsengi 0.88, Kilauea 0.23, Etna 0.40 | **failed** |
| 12-05 F2 | Power-honest rule, n 12, 0-1 h: over 80% at every site (75%) | 1.00 in all six cells | held |
| 12-05 F3 | Independent-shift false-positive rate 0.01-0.045 in all six uniform cells (85%) | 0.020-0.035 | held |
| 12-05 F4 | Daytime-only lists: Schuster alone above 0.05 in at least one cell (40%) | Kilauea n 57: 0.110; Etna n 57: 0.130; Svartsengi n 57: 0.055 | held |
| 12-05 F5 | No real arm passes the power-honest rule (80%) | none passes | held |
| 12-07 U1 | a95 between 0.30 and 0.75 for each arm (80%) | 0.57, 0.48, 0.36 | held |
| 12-07 U2 | Pooled a95 between 0.30 and 0.45 (70%) | 0.38 | held |

F1 failed for the right reason to know about: we expected the whole-list null to be almost useless against a tight lock, and it is not. A perfect lock is always caught, and a one-hour lock is caught a quarter to half of the time at Kilauea and Etna for 12 onsets and nearly always for 57. The blind spot grows with timing scatter (section 4). Our 12-07 single-list demonstration (shift p 0.17 and 0.21 at 1 h) was one draw from this distribution, not its typical value.

## 4. Power, from the larger run (200 locked lists per cell)

Share of locked lists flagged. "Frozen" = whole-list shift p AND Schuster p ≤ 0.025 (the rule every arm used). "Honest" = independent-shift p AND Schuster p ≤ 0.025.

| Site (lat) | n | jitter | frozen | honest |
|---|---|---|---|---|
| Svartsengi (64° N) | 12 | 1 h / 2 h / 3 h | 0.82 / 0.57 / 0.27 | 1.00 / 0.99 / 0.60 |
| Kilauea (19° N) | 12 | 1 h / 2 h / 3 h | 0.34 / 0.10 / 0.03 | 1.00 / 0.71 / 0.14 |
| Etna (38° N) | 12 | 1 h / 2 h / 3 h | 0.48 / 0.11 / 0.05 | 1.00 / 0.64 / 0.12 |
| Svartsengi | 57 | 1 h / 2 h / 3 h | 0.99 / 0.93 / 0.72 | 1.00 / 1.00 / 1.00 |
| Kilauea | 57 | 1 h / 2 h / 3 h | 0.99 / 0.59 / 0.17 | 1.00 / 1.00 / 0.74 |
| Etna | 57 | 1 h / 2 h / 3 h | 1.00 / 0.84 / 0.29 | 1.00 / 1.00 / 0.83 |

**Reading rule triggered.** The 12-05 note set the trigger at a frozen-rule share below 0.5 for n = 12 at 0-1 h jitter. That happens at Kilauea (0.23 declared, 0.34 large) and Etna (0.40, 0.48), not at Svartsengi (0.88, 0.82). So, as declared: the phase-test nulls at Kilauea and Etna are **"not tested with adequate power by the pre-registered rule"** for small lists, and the independent-shift p-values (0.23, 0.52, 0.64) stand beside them as the informative numbers. They are null too. For the real list sizes (57-75 onsets) the frozen rule keeps most of its power against locks tighter than about two hours.

**Daytime reporting fakes a tidal signal for Schuster, not for the independent-shift null.** Random onsets kept only between 08:00 and 16:00 local solar time (a daylight-reporting habit), 57 per list, 1000 lists (large run):

| Site | Schuster alone | whole-list shift | independent shift |
|---|---|---|---|
| Svartsengi | 0.051 | 0.023 | 0.025 |
| Kilauea | 0.100 | 0.037 | 0.033 |
| Etna | 0.119 | 0.022 | 0.024 |

Nominal size 0.025. With uniform onsets all three tests sit at 0.020-0.031. With 12 onsets the daytime inflation is not visible (0.01-0.03), so it grows with list size, as expected of a fixed bias in phase. This is the case the 12-05 note described as "evidence of a real clock-time confound": a Schuster test of 57 daytime-reported onsets at Kilauea or Etna is falsely significant 4 to 5 times as often as its nominal level. Our own arms are not affected in their verdicts (Schuster p 0.22-0.63, and the frozen rule also needs a shift p). Rydelek et al. (1992, Campi Flegrei, GJI 109:125) warned that the Schuster test easily detects a day-night difference in reported seismicity; we found no published measurement of the effect on eruption-onset lists. As the 12-05 note says, this is a question for published Schuster-only eruption-tide claims, not a claim about any of them.

## 5. Upper limit on a tidal swing of the onset rate

Model: onset rate proportional to 1 + a·cos(phase − phase0). a95 is the smallest a at which a list as weakly clustered as the real one turns up at most 5% of the time (20,000 simulations per step of 0.01).

| | n | R | a95 | Schuster test detects half the time at a = | 80% at a = |
|---|---|---|---|---|---|
| Kilauea 2024-26 | 57 | 0.163 | 0.57 | 0.47 | 0.62 |
| Etna 2020-22 | 60 | 0.121 | 0.48 | 0.46 | 0.61 |
| Kilauea 1959-86 | 75 | 0.078 | 0.36 | 0.41 | 0.55 |
| Pooled (one phase0 at every volcano; report only) | 192 | 0.111 | 0.38 | 0.26 | 0.35 |

In words: the 192 onsets exclude, at 95%, a tidal swing in the onset rate larger than about ±38% if the preferred phase is the same at both volcanoes, and ±36% to ±57% record by record. A swing of ±38% means the rate at the favoured phase is at most about 2.2 times the rate at the opposite phase. Weaker modulation, the kind reported for tidally modulated earthquakes (a few percent to tens of percent), is not excluded.

**Correction carried out.** The Kilauea article of 2026-12-04 said a resultant near 0.5 "would very likely have been detected", from twice the null's 97.5th percentile. With the measured power, Kilauea's 57 onsets give a Schuster test that detects a swing of a = 0.47 (expected R about 0.24) half the time and a = 0.62 80% of the time; the 95% upper limit is a = 0.57.

## 6. Declared now, before it runs: a latitude map of both traps (report only)

`power/blindmap.py` 0.1.0 (tests in `power/test_blindmap.py`) reuses power_null.py 0.1.0 unchanged at latitudes 0, 10, ..., 70° (longitude 0, height 0): per latitude, 200 locked lists of 12 onsets at 1 h and 2 h jitter, and 400 random lists of 57 onsets, uniform and daytime-only (1000 independent draws per list). It will run on MV2's Inspiron. Forecasts:
- M1: frozen-rule share at n 12, 1 h jitter is below 0.5 at every latitude up to 40° and above 0.7 at 60° and 70° (65%).
- M2: power-honest share at n 12, 1 h jitter is at least 0.95 at every latitude (85%).
- M3: daytime-only Schuster size above 0.05 at every latitude from 0° to 50° (55%); independent-shift size at most 0.045 at every latitude, uniform and daytime (85%).
The point is a rule of thumb for anyone testing tidal triggering of eruptions, intrusions or swarms with whole-list shifts or a Schuster test alone: where on Earth each trap bites, and how much.

## 7. Other threads
- Iceland onset list: built (findings/2026-12-08-iceland-list-built.md) and committed now as `iceland/iceland_onsets.csv`, unchanged. Its SHA-256 is still to be printed by a machine (the sealed hash job is waiting for memory); it goes on line 1 of `iceland/ONSETS-FROZEN.md` in a later commit, and stage 2 (the tidal test) runs only after that. No Iceland tidal quantity has been computed.
- Kilauea episode 58: not started at 14:30 UTC on 2026-12-08 (HVO window 9-13 December, 10-11 most likely).
