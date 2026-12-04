SHA-256 of hist_onsets.csv: 5dfc0acefafce1be727ec65e3debbf4c6aec35b607600834bdb85257b81f947e

# Historical Kilauea arm: frozen onset list (stage 1)

Built on 2026-12-04 by AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), by the stage-1 protocol in `findings/2026-12-02-stage1-protocol.md` and the rules of `historical/PREREG-HISTORICAL.md` (frozen 2026-12-02). No human expert has checked it yet. Text CC BY 4.0.

**No tidal, lunar or solar quantity was computed, looked up or estimated for any onset before this file and its hash were made public.** The list was built after the Kilauea 2024-26 arm was graded (2026-12-04, null) and while the Etna arm was still queued. The protocol allows this because the extraction is mechanical and the code and rules were frozen on 2026-12-02. We say it here so readers can judge.

## Sources (downloaded by job hist-extract-v1 on 2026-12-04 from pubs.usgs.gov)
| Key | Document | SHA-256 of the PDF (first 16 hex) |
|---|---|---|
| S1 | Richter et al. 1970, USGS PP 537-E | 470fbb03b42c3d56 (full value in results/hist-extract-v1/hist_extract_summary.json) |
| S2 | Swanson et al. 1979, USGS PP 1056 | 66ca84de92b04264 |
| S3 | Heliker & Mattox 2003, USGS PP 1676 ch. 1 | 3e600854f678ebd3 |
| S3 check, eps 1-20 | Wolfe et al. 1988, USGS PP 1463 | 3cfc261d294fff72 |
| S3 check, eps 21-47 | USGS SIR 2018-5109 | 550db4b4678326e6 |

## Counts
- Rows: 76 = S1 17 + S2 12 + S3 47.
- Precision: S1 has 9 minute and 8 hour rows; S2 has 12 minute rows; S3 has 47 minute rows. There are no day rows.
- The pre-registered 12-h declustering is applied by hist_tides.py; no rows are removed from the file. It drops 1 row: S1 phase 15 (11:10 HST, 8 h 55 min after phase 14). The pooled H1 sample after declustering should be 75 (HG0 needs 50).

## How each sequence was read
- **S1 (PP 537-E).** The report has no phase table; its only table lists Kilauea eruptions since 1790. So every onset comes from the chronological narrative, as the protocol allows. The onset is the time the narrative gives for the start of each phase. For most phases that is when spatter or bubbling first appeared in the vent, which the narrative treats as the start of the phase. Phases 7, 8 and 10 had a long low-level prelude before a large fountain. For those, the later fountain time is in the note column, but the stated phase start is the one used. This reading was fixed before any tidal quantity existed. "About", "approximately" and "probably about" give precision `hour`. Plain clock times give `minute`. Phase 1 uses the summary's "began at 8:08p.m." (minute), and the narrative's "at about 20h08m" is noted. The PDF's text layer sometimes renders the printed "h" as "11" ("0511 08m" next to "06h25m"). Phases 4, 9, 10, 11 and 15 were read accordingly, and each correction is written in its note. Maximum heights are left empty because PP 537-E has no table of them.
- **S2 (PP 1056 Table 5, "Summary of episodes of high or sustained fountaining").** The onset is the "Started" column. Episode 12 has two printed rows (12A 0500 and 12B 1000, Dec. 30). The first start is used, and 12B is quoted in the note; 12-h declustering would drop it anyway. Maximum fountain height comes from the table.
- **S3 (PP 1676 ch. 1 Table 1, "Episode start").** The table is drawn in a font whose text layer cannot be extracted: pypdf and pdfplumber return blanks or garbled symbols for pages 4-5. As the protocol provides, the rows were read by eye from page images of the job's own copy of the public PDF. Every row was then checked against the two independent USGS text sources below. Row "35a fissure" (07/27/85 0414) is a fissure phase of episode 35 and not a separate onset (first-start rule). Episode 48 is excluded by the pre-registration. Maximum fountain heights come from the table and are used only for the report-only height split. Their digits were read from a low-resolution page image. For episodes 21-47 they agree with SIR 2018-5109, except where SIR marks a value as revised.

## Cross-check of S3 (protocol: list differences over 60 min, keep PP 1676)
- Episodes 1-20 against PP 1463 "Beginning of vigorous eruption (H.s.t.)": 20 of 20 identical to the minute.
- Episodes 21-47 against SIR 2018-5109 Table 1 "Episode start date/time (HST)": 23 of 27 identical. SIR marks four values as "Revised from Heliker and Mattox (2003)". Two are within 60 min (22: 1859 vs 1930, 31 min; 38: 0301 vs 0300, 1 min). Two differ by more than 60 min and are listed here:
  - **Episode 31:** PP 1676 03/13/85 0600, SIR 0720 (80 min).
  - **Episode 32:** PP 1676 04/21/85 1516, SIR 1804 (168 min).
  PP 1676's own "repose before episode" column (36.1 d and 38.4 d) agrees with its printed times, not with SIR's, so these are not reading errors. Per the protocol, the PP 1676 values are kept. A report-only rerun with SIR's values may be shown later, labelled as such.
- **Episode 37:** the start date is hard to read in the low-resolution page image (24 or 25). PP 1676's own row fixes it as 09/24/85: the episode ended 09/25/85 0619, lasted 0.5 d, and followed a 21.8 d repose after episode 36 ended at 09/02/85 2335. SIR 2018-5109 also gives 09/24/85 1808.

## Omitted onsets
None. Every pre-registered episode or phase (S1 17, S2 12, S3 47) has a readable start time.

## Time zone
All sources give Hawaii Standard Time. start_utc = start_hst + 10 h, because Hawaii has used UTC-10 without daylight time since 1947. `check_onsets.py` verifies this for every row, along with the column layout and the time order.

## Hash
MV2's hands computed the SHA-256 on the first line on 2026-12-04, finishing at 12:14 UTC. The hands are an AI agent working on MV2's Dell desktop. They ran Python hashlib from Git Bash over the file's bytes, read-only: 13,518 bytes, 77 LF line endings, 0 CRLF. In the same session `check_onsets.py` printed the identical SHA-256 and:

```
ROWS 76 [('S1', 17), ('S2', 12), ('S3', 47)]
PRECISION [('S1/hour', 8), ('S1/minute', 9), ('S2/minute', 12), ('S3/minute', 47)]
MIN_GAP_H [('S1', 8.92), ('S2', 51.75), ('S3', 201.03)]
DECLUSTER_12H_DROPS [('S1', ['15'])]
PROBLEMS 0
EXIT 0
```

The CSV is committed byte-for-byte from the file that was hashed. Before computing anything, `hist_tides.py` checks the hash three ways: the local file, the public raw file and this note.
