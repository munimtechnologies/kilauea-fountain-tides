# Stage-1 protocol (written 2026-12-02, before any extraction output exists)

How the two onset lists will be built from the stage-0 text once `etna-extract-v1` and `hist-extract-v1` return. Written now so that the rules are fixed before anyone has seen the extracted tables. AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com); no human expert has checked it. Text CC BY 4.0.

## Etna: `etna/etna_onsets.csv`

1. Open the stage-0 output for Calvari & Nunnari 2022 (Remote Sensing 14, 6183), Supplementary Table S1. Use the manual (left-hand) columns only. Take every lava-fountain episode from 2011-01-01 to the end of the table, in table order.
2. One row per episode: `episode` as printed; `start_utc` as `YYYY-MM-DD HH:MM` (the table's UTC start of the lava fountain), or `YYYY-MM-DD` with `precision=day` if only a date is printed; `precision` = `minute` when a clock time is printed, `hour` when the time is given as approximate; `source` = `Calvari & Nunnari 2022 Table S1`; `source_row` = the row as printed, verbatim, with the column separators replaced by ` | `.
3. Count the rows. If fewer than 80 start times could be read, discard the Calvari rows and rebuild the whole list from the "Start of lava fountain (UTC)" column of Giuffrida et al. 2023 (Earth-Science Reviews 245, 104563), `source` = `Giuffrida et al. 2023`. Never mix the two sources.
4. SEVIRI cross-check: for each 2020-2022 row, look for a row in Table A1 of doi:10.3390/rs15082055 on the same UTC date; if there is exactly one, put its peak cloud-top time in `seviri_peak_utc`. If there are two on one date, take the one nearest in time after the start. Write the matching rule and the number matched in `ONSETS-FROZEN.md`.
5. Write `etna/ONSETS-FROZEN.md`: source used, number of rows per period (2011-2013, 2020-2022, other), number per precision, the SEVIRI matching, and the line `SHA-256 of etna_onsets.csv: <hex>`. The hash is computed by a small compete job (`sha256sum etna_onsets.csv`) or a hands step; it is never typed from memory.
6. Commit both files in one commit (no release). Only then file `etna-tides-v1`.

## Historical Kīlauea: `historical/hist_onsets.csv`

1. S1 (1959 Kīlauea Iki, PP 537-E): the 17 phases from the phase table; the onset is the time fountaining began as stated there. If the table gives no time, take it from the narrative and note the page.
2. S2 (1969 Mauna Ulu, PP 1056): the 12 fountaining episodes; the onset is the start of high fountaining as stated in the table of episodes or the narrative.
3. S3 (Puʻu ʻŌʻō, PP 1676 ch. 1, Table 1): episodes 1-47, "start" column; episode 48 excluded. If an episode had more than one fountaining phase, the first start. Then compare each start with PP 1463 (episodes 1-20) and SIR 2018-5109 (21-47): list every difference over 60 minutes in `ONSETS-FROZEN.md`; keep the PP 1676 value.
4. Columns: `sequence` (S1/S2/S3), `episode` as printed, `start_hst` (`YYYY-MM-DD HH:MM`, or `YYYY-MM-DD` for day rows), `start_utc` = HST + 10 h (left empty for day rows), `precision` (`minute` for a clock time, `hour` for "about 2 p.m." and the like, recorded as given, `day` for a date only), `source`, `source_row` verbatim, `note`, and `max_height_m` where the table gives a maximum fountain height.
5. If the OCR of a scanned page failed, a hands goal reads that page visually from the public PDF and transcribes the rows; the goal's report is kept with the commit.
6. `historical/ONSETS-FROZEN.md` with the counts per sequence and precision, the cross-check differences, and `SHA-256 of hist_onsets.csv: <hex>` (hash computed by a job or a hands step, as above). One commit. Only then file `hist-tides-v1`.

## Rules for both

- No tidal quantity is computed, looked up or estimated for any onset before the hash is public.
- An onset that cannot be read is left out and listed in `ONSETS-FROZEN.md` with the reason; it is never guessed.
- After the hash is public the list is never edited; a correction is a new file with a new hash and a dated addendum, and the stage-2 job runs again under a new version.
