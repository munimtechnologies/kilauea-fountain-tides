# Addendum 2026-12-02 (historical arm): stage-2 code committed before the onset list

Written 2026-12-02 ~15:00 UTC. PREREG-HISTORICAL.md is unchanged; this note records how its stage-2 rules were put into code.

Work carried out by AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com); no human expert has checked it. Code Apache-2.0; text CC BY 4.0.

## What was committed and when

`historical/hist_tides.py` (v0.1.0) and `historical/test_hist_tides.py` were committed **before** the stage-1 onset list `historical/hist_onsets.csv` existed and before stage 0 (`hist-extract-v1`) had returned any text. PREREG-HISTORICAL.md said the stage-2 code would be written after stage 1. Writing it first is stricter, because the analysis is now fixed without seeing any onset. The code had not been run when it was committed. The unit tests and the HG1 model gate run first in a self-test job (`hist-selftest-v1`, `--selftest`), which reads no onset and computes no onset phase. Any bug found there is fixed with a version bump and listed below.

## How the frozen rules were implemented (choices the document left open)

- **Tide model.** `kilauea_tides.py` v0.1.0 is imported unchanged (pinned to commit 17185d76 in the job). Only its module constants (site, TT − UTC) are set per sequence, and they are restored afterwards. The run refuses if the imported version is not 0.1.0.
- **ΔT "interpolated by year".** The grid is computed in calendar-year chunks, each with ΔT interpolated at mid-year from the standard annual table in the code (e.g. 33.15 s at 1960.0, 40.18 s at 1970.0, 54.34 s at 1985.0).
- **Declustering, literal reading.** An onset less than 12 h after the *previous onset in the list* of the same sequence is dropped, whether or not that previous onset was itself kept. It runs on all rows of a sequence before rows are split by precision. The report-only 6 h and 24 h variants use the same rule.
- **Sample gate.** HG0 counts pooled, declustered H1 onsets with a finite phase. At 50 or more the headline follows the tests. With 30-49 the headline is "untestable at the pre-registered sample" and the results carry the label "underpowered". The document does not cover fewer than 30; the code reports "untestable" then and still prints the numbers.
- **Data guards (refuse, compute nothing).** The run stops if:
  - the local CSV, the public raw CSV and the hash in the public `ONSETS-FROZEN.md` differ;
  - PREREG-HISTORICAL.md on GitHub lacks its freeze mark;
  - a row has an unknown sequence or precision, or a date it cannot parse;
  - `start_utc` differs from `start_hst` + 10 h by more than a minute;
  - an onset sits so close to its grid edge that a ±365-day shift would reach the 12.5-h detrending edge.
- **CSV conventions for stage 1.** `sequence` is `S1`, `S2` or `S3`. `start_hst` is `YYYY-MM-DD HH:MM` (or `YYYY-MM-DD` for `day` rows, which are placed at 12:00 HST). `max_height_m` is an optional column, used only for the report-only height split.
- **Across arms.** "Replicated" is computed only when the Kīlauea 2024-26 (`kft_summary.json`) or Etna summary is passed in. The flag needs the same test to pass in both arms.

## Changes after this addendum

None yet.
