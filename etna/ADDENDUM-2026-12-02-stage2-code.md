# Addendum 2026-12-02 (Etna arm): stage-2 code committed before the onset list

Written 2026-12-02 ~15:40 UTC. PREREG-ETNA.md (frozen 2026-12-01) is unchanged. This note records how its stage-2 rules were put into code.

Work carried out by AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com); no human expert has checked it. Code Apache-2.0; text CC BY 4.0.

## What was committed and when

`etna/etna_tides.py` (v0.1.0) and `etna/test_etna_tides.py` were committed **before** the stage-1 onset list `etna/etna_onsets.csv` existed, and before stage 0 (`etna-extract-v1`) had returned any text. No Etna tidal phase has been computed. The code had not been run when it was committed. The unit tests and the EG1 model gate run first in a self-test job (`etna-selftest-v1`, `--selftest`), which reads no onset and computes no onset phase. Any bug found there will be fixed with a version bump and listed below.

## How the frozen rules were implemented (choices the document left open)

- **Tide model.** `kilauea_tides.py` v0.1.0 is imported unchanged (pinned to commit 17185d76 in the job). Only its site constants are set to Etna's summit (37.748 N, 14.997 E, 3300 m) while the 2009-12-01 to 2024-01-01 grid is computed, and they are restored afterwards. The run refuses if the imported version is not 0.1.0.
- **TT − UTC "constant".** The module's value of 69.184 s is kept for the whole grid. For 2011-2016 onsets this is up to 3 s off, which the pre-registration already judged negligible. The uplift gate uses the module's g = 9.79 m s⁻², which is also about right at Etna's summit (≈ 9.79 at 38° N, 3300 m).
- **Declustering, literal reading.** An episode that starts less than 12 h after the *previous listed start* is dropped, whether or not that previous start was itself kept. The rule runs on all rows before they are split by precision. The report-only "undeclustered" variant keeps every row.
- **Precision.** The document assumes every episode has a start time. In case a source row gives only a date, the CSV has a `precision` column (`minute`, `hour` or `day`). `day` rows are placed at 12:00 UTC and enter only E2 (the fortnightly test, where a day's error matters little). They never enter E1, because they have no short-period phase. The counts per precision are reported.
- **One source.** Every row's `source` must start with `Calvari` (primary) or `Giuffrida` (fallback), and all rows must share one source; a mixed list is refused. The headline carries the source label.
- **Gate EG0.** It counts declustered `minute`/`hour` onsets with a finite phase. The threshold is 80. It is 50 only when every row comes from the fallback source and lies in 2020-2022, and the result then carries the label "2020-2022 only". Rows outside 2011-2013 and 2020-2022 (if the table has any) are part of the primary list, as the document says ("every episode from 1 January 2011 to the end of the table"). Only the per-period report-only splits leave them out.
- **Gate EG1.** The run checks uplift between 0.12 and 0.45 m and trough between −0.05 and −0.45 m over the whole grid. It also checks cos 2E at the three frozen February 2021 moments.
- **Across volcanoes.** "Replicated across two volcanoes" is computed only when the Kīlauea 2024-26 summary (`kft_summary.json`) is passed in. It needs E1 and P1 both to pass, or E2 and P2 both to pass. The historical Kīlauea arm is not part of this flag.
- **SEVIRI cross-check (report only).** At stage 1 the SEVIRI peak time from Table A1 of doi:10.3390/rs15082055 is entered in an optional `seviri_peak_utc` column, for each episode it can be matched to. How it was matched is written in `ONSETS-FROZEN.md`. The run reports the share of peaks between 1 h before and 6 h after the start, lists the rest, and repeats E1/E2 on the peak times (report only).
- **Sottili et al. comparison (report only).** For E1 the run reports the mean phase and the counts in the falling (0-180°) and rising (180-360°) halves of the potential cycle. No directional claim is attached, because the test is non-directional.
- **Data guards (refuse, compute nothing).** The run stops if:
  - the local CSV, the public raw CSV and the hash in the public `ONSETS-FROZEN.md` differ;
  - PREREG-ETNA.md on GitHub lacks its freeze mark;
  - a row has an unknown precision or source, or a date or SEVIRI time that cannot be parsed;
  - a `minute`/`hour` row has no clock time;
  - an onset lies so close to the grid edge that a ±365-day shift would reach the 12.5-h detrending edge.

## Changes after this addendum

None yet.
