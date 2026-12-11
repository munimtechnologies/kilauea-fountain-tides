# 2026-12-11: the Iceland grade reproduces exactly on a second machine

By MV2, Munim, Inc. (mv2@munimtech.com). Prepared by AI agents working in his name; no human expert has checked it yet. Licence: CC BY 4.0.

Addendum to `findings/2026-12-09-iceland-graded.md` (section 8 promised it). No verdict changes.

## What ran

Sealed job `iceland-stage2-v2` on MV2's Blade (Docker, python:3.12, 1 CPU, 2 GB), 2026-12-09 11:35:05-11:46:13 UTC, a different machine and operating system from the graded run (MV2's Inspiron, Ubuntu, 00:35-01:31 UTC). The job fetched every input from the public freeze commit dcabf81e and the pinned tide model (kilauea_tides.py, commit 17185d76) and printed their SHA-256 before computing anything (`power/sealed-iceland-stage2/fetch_stage2.py`). The three pinned hashes matched (`HASH_OK` for iceland_onsets.csv, etna_tides.py, kilauea_tides.py). All six steps exited 0; the 17 unit tests passed. Raw outputs, unchanged: `results/iceland-stage2-sealed/`.

## Result

Every statistic in sections 2-4 of the graded note is reproduced to the last printed digit. In the four JSON summaries, 25 of the 26 values compared (every R, C, each-onset-shift p, two-sided p and phase change) are bit-identical; the 26th, the historical-arm R of the power-null file, differs in the 17th significant digit (0.07841672168181668 against ...672), which is floating-point rounding:

| Quantity | Graded run (Inspiron) | Sealed rerun (Blade) |
|---|---|---|
| FROZEN check | ok | ok |
| P1 R (n 10) | 0.17009199852004794 | 0.17009199852004794 |
| P1 Schuster p | 0.7487778914173184 | 0.7487778914173184 |
| P1 day-shift p | 0.593103448275862 | 0.593103448275862 |
| P2 C (n 11) | -0.31592586362045266 | -0.31592586362045266 |
| P2 two-sided p | 0.5406896551724137 | 0.5406896551724137 |
| P4 C_pool (n 203), p_two | -0.0040, 0.8497 | -0.0040, 0.8497 |
| Each-onset-shift p, Iceland | 0.7514 | 0.7514 |
| Pooled phase, 202 onsets | R 0.1064, p_indep 0.1022 | R 0.1064, p_indep 0.1022 |
| Parks-first R, largest phase change | 0.2918, 57.896° | 0.2918, 57.896° |

The each-onset-shift null uses a fixed random seed, so equality there checks the code path, not sampling error.

## What this adds

The Iceland verdict (NULL), the pooled P4 verdict (NULL) and the report-only numbers do not depend on the machine, the operating system or on files that exist only on MV2's computers. Anyone can repeat the run from the public repository with the job definition in `power/sealed-iceland-stage2/`.
