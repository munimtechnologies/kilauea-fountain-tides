SHA-256 of etna_onsets.csv: ebb375131b2bc2010d6b57287f77889ea851f284571810400184be8b7df56267

# Etna onset list, frozen (stage 1)

Frozen 2026-12-04 (UTC) under findings/2026-12-02-stage1-protocol.md and etna/PREREG-ETNA.md. The hash on the first line was computed by a machine step (not typed from memory), as the protocol requires: Python hashlib over the file's bytes on 2026-12-04 at about 01:30 UTC (9,701 bytes, 63 lines, LF line endings, no CRLF). A second hash with PowerShell's Get-FileHash could not run because that shell was not available to the step, so stage 2 is the second check: etna_tides.py (check_frozen) recomputes the hash of the committed CSV and compares it with the line above before it computes anything. No tidal quantity was computed, looked up or estimated before this file and etna_onsets.csv were committed together. Text CC BY 4.0, MV2, Munim, Inc. Prepared by AI agents working in MV2's name; not yet checked by a human expert.

## Source used: fallback (Giuffrida et al. 2023), 2020-2022 only
- Primary source (Calvari & Nunnari 2022, Remote Sensing 14, 6183, Supplementary Table S1): the extraction job etna-extract-v1 (compete id 84d161ba5c1a, run 2026-12-03 16:00-16:10 UTC) got HTTP 403 Forbidden from mdpi.com for the S1 file, so **0 start times** were read from it (fewer than 80). Under the frozen fallback rule every Calvari row is discarded and the whole list is rebuilt from the "Start of lava fountain (UTC)" column of Table 1 of Giuffrida et al. 2023 (Earth-Science Reviews 245, 104563). The two sources are not mixed.
- Giuffrida et al. 2023 PDF as fetched by the job: 23 pages, 1,448,447 bytes, file hash (sha256) 1f25bab44b479eb478816115b8cf31da9ac47b58d9a5a473ab9777fde86fc001, from the University of Catania repository (iris.unict.it). Table 1 is on pages 5-6 of the PDF text layer.
- Every row of Table 1 is included in table order: 62 episodes, 13 December 2020 to 21 February 2022.

## Counts
| Period | Rows |
|---|---|
| 2011-2013 | 0 |
| 2020-2022 | 62 |
| other | 0 |

| Precision | Rows |
|---|---|
| minute | 62 |
| hour | 0 |
| day | 0 |

Unreadable onsets left out: none.

## Gate EG0 consequence (stated before any phase exists)
Because the fallback covers 2020-2022 only, the pre-registered EG0 threshold is 50 declustered onsets with finite phases and every result is labelled "2020-2022 only". The literal declustering rule (drop an episode starting < 12 h after the previous listed start) applies to episode 27 (7 h 35 min after 26) and episode 28 (8 h 25 min after 27); stage 2 (etna_tides.py) applies the rule itself.

## Transcription checks
- Each row's start was taken from the job's machine text layer (out/etna_esr_giuffrida_2023.pypdf.txt, lines 362-405 and 501-518), not retyped from the PDF image.
- For all 62 rows, the printed "Total fountaining duration (min)" equals end minus start of the lava fountain to the minute, so no start time was misread or shifted to the wrong column.
- Row notes: episode 19 prints a Strombolian start two days earlier (not used); episode 27's fountain times carry the table's * (INGV-OE reports); episode 45's number sits on the column-header line of the text layer (page break).

## Timing note
The Kilauea 2024-26 arm (kft-v1) was graded on 2026-12-04, before this commit, with the headline "no detectable tidal modulation". The Etna list above was built and its hash computed on 2026-12-03/04 before that result was read, and nothing in it was changed afterwards.

## SEVIRI cross-check (report only)
Not done at freeze: Table A1 of doi:10.3390/rs15082055 also returned HTTP 403 to the extraction job. The seviri_peak_utc column is left empty. The cross-check is report-only under the pre-registration; if it is done later it is reported in a separate dated findings note and does not change this file or its hash.
