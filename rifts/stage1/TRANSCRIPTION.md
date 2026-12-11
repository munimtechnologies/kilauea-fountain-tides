# Arm A5, stage 1: transcription record (DRAFT, not frozen)

MV2, Munim, Inc. (mv2@munimtech.com). Written 2026-12-11 by AI agents working in MV2's name, after the public freeze of `rifts/PREREG-RIFTS.md` (commit 97214bdd, release v0.7.2, 2026-12-11 14:11 UTC). Licence CC BY 4.0.

**Status: draft, every value checked against full texts (2026-12-11 ~21:40 UTC).** `rift_onsets.DRAFT.csv` is not the frozen list yet. It becomes `rifts/rift_onsets.csv` when the three Afar dikes without a date (d3, d4, d5) and the open Krafla rows are settled from the two sources a browser session saved for us (Grandin et al. 2010, Bjornsson 1985), extracted by sealed job rift-sources-local-v1 (same code, run on the saved files only). Its SHA-256 is then printed from the public file by a sealed job and written into `rifts/ONSETS-FROZEN.md` before any tide is computed.

**No tidal quantity has been computed** for any time in this file, at either site.

## How the sources were read

1. First pass (18:00 UTC): a public reader service (r.jina.ai) turned each open PDF into text and a language-model reading tool quoted the passages with dates and clock times.
2. Check (sealed job rift-sources-v1, finished before 21:30 UTC; code `sources/fetch_sources.py`): the job downloaded the same open copies itself, extracted the full text with pypdf, and ran tesseract OCR on the two 1979-80 scans. 9 of 9 sources were read. **Every value in the draft was then compared by hand with the full text; all 31 rows match.** The row-by-row record, with page numbers and the printed words, is `rifts/stage1/verification.csv`. The PDFs are not redistributed; their SHA-256 values identify the exact copies read:

| Source (prereg role) | Copy read | SHA-256 of the PDF/page | Result |
|---|---|---|---|
| Einarsson & Brandsdottir 2021, Table 1 (Krafla list) | frontiersin.org PDF, 17 pages | ef5d6edd...ba290 | 20 rows, Y/M/D only (p5) |
| Tryggvason 1980, J. Geophys. 47 (Krafla time, source 1) | journal.geophysicsjournal.com scan, 13 pages, OCR | a79eed0e...2e61e | clock times for 7 of the 11 events it covers |
| Tryggvason 1984, Bull. Volcanol. 47 (source 2) | Springer | - | **not read: paywalled** |
| Bjornsson 1985, JGR 90 (source 3) | saved by a browser session (pending) | - | **pending extraction** |
| Brandsdottir & Einarsson 1979 (source 4) | OSTI abstract page | 2af62d16...8c455 | Sept 1977 only; T1980 comes first |
| Einarsson & Brandsdottir 1980 (source 4) | journal.geophysicsjournal.com scan, OCR | 7690d777...555ae | July 1978 only; T1980 comes first |
| Belachew et al. 2011, JGR (Afar source 1) | Birkbeck eprint, 23 pages | 8cb2d2d2...57e27 | UTC swarm starts for 9 dikes; Dikes 4-6 (d3-d5) "occurred during a gap in local-scale seismic monitoring" (p4) |
| Belachew et al. 2011, Table S1 | (cited in the main text, p5) | - | a magnitude-completeness table, not a list of dates; nothing to transcribe |
| Grandin et al. 2010, JGR (Afar source 2) | saved by a browser session | - | **pending extraction** |
| Grandin et al. 2011, G-cubed (Afar source 2) | Florence eprint, 24 pages | b5b93bf0...c999c | month-level table only; no clock times |
| Ayele et al. 2009, GRL (d0 rule) | Florence eprint, 5 pages | 517be9cd...83f9bf | day level only: "stronger activity commenced on September 4" (p2) |
| Barnie et al. 2016 (2010 dike, source 4) | Birkbeck eprint, 15 pages | b42791b9...3c694 | 18:09 UTC 20 May 2010 (p9; "Times are in UTC", p8) |
| Wright et al. 2012 (source 5) | Florence eprint, 9 pages | 32d1f95d...3a678b | no dates for d3-d5, no clock times |

Full SHA-256 values and URLs: `rifts/stage1/sources-sha256.txt`.

Numbering: Belachew's Dike n is Grandin's d(n-1). Event ids here: K01-K20 in the order of Einarsson & Brandsdottir's table; A00-A13 = d0-d13.

## What the full-text check added

- **K03:** Tryggvason 1980 prints the deflation span itself, "the subsidence lasted roughly 42 h, from October 31, 02h to November 1, 20h" (p5), as well as the tremor start "October 31, 2h0m or few minutes later". So K03 has a printed deflation start under the main rule of section 4, and rule R1 below is not needed for it. The value (02:00 UTC) does not change.
- **K05:** the full text confirms that no deflation start is printed (tilt reading at 8h30m showed nothing; "at 14h10m the subsidence had started"). The tremor start 13h17m stays, as section 4 directs.
- **Einarsson & Brandsdottir 2021 Table 1** has a column "Prec.t" (precursor time from the start of deflation to the start of an eruption, from Einarsson 2018). It is not a clock time and Einarsson 2018 is not a listed source; it is not used. Eruption start times are excluded by section 4 in any case.
- **A08:** Belachew's text prints "03:38 on 31 March 2010"; the table, the section heading and the next sentence ("01 April 2008") all give 2008. 2008 is used, as in the draft.

## Rules for cases the pre-registration did not spell out (fixed before any tide)

- **R1 (bracket only).** If a source brackets the deflation start between two readings but prints no start time, the deflation has no printed time, and the tremor or swarm start is used if printed (prereg section 4). (Written for K03; the full text shows K03 does not need it.)
- **R2 (several start times in one source).** If one source prints more than one start time for the same deflation (different instruments, or a slow start then a fast phase), the earliest time printed as the start of the deflation is used; the others go into the note. Applies to K08 (15h on 6 Jan, not the 07h acceleration on 7 Jan) and K09 (11h at the power house, not 19h at Reynihlid).
- **R3 (table against text).** If a source's table and its text disagree on a swarm start, the text sentence that describes the swarm start is used; the table value goes into the note. Applies to A06 (23:29, table 23:48) and A12 (around 08:00 on 28 June 2009; the table row repeats another dike's entry).
- **R4 (precision).** A time printed to the minute is "minute"; a time printed as "about N h" or "around HH:00" is "hour". Both enter P7 alike.
- **R5 (date from a clock time).** If the source's clock time puts the start on a different calendar day from Einarsson & Brandsdottir's date (K04: 23:50 on 19 Jan against 20 Jan), the source's time is used.
- **R6 (d0 at day level).** If neither Ayele 2009 nor Grandin 2010 prints a clock time, d0 enters at day precision on the day Ayele gives as the start of the stronger activity of the episode it describes (4 September 2005). 20 September 2005 (restart) is a report-only alternative, never graded. Disclosure: while reading these dates the agent recalled from general knowledge the dates of the September 2005 new and full moons; no tide was computed, and this rule follows the literal source named by the pre-registration to leave no choice.
- **R7 (sources read later, fixed now).** When Grandin 2010 and Bjornsson 1985 are extracted, they are applied only in the pre-registered source order: Grandin 2010 Table 1 dates d3-d5 (and gives d0 a clock time only if it prints one, since Ayele prints none); For Bjornsson 1985, section 4's order is followed literally (deflation start first, in source order; swarm or tremor start only if no source prints a deflation start): a deflation start printed by Bjornsson replaces the row's time where Tryggvason 1980 printed no deflation start (K01, K02, K05, K10-K20); a swarm or tremor start printed by Bjornsson is used only where no earlier source printed any time (K01, K02, K10-K20). A date range or an InSAR acquisition interval is not an onset: a d3-d5 row with only an interval is dropped from P6 and listed as a departure. This rule is written before either text has been read by this project.

## Departures so far (to be listed again in the grading note)

1. Tryggvason 1984 (Krafla time-of-day source 2) cannot be read (paywalled). Rows that would take a time from it stay at the next readable source or at day precision.
2. Dikes d3, d4, d5 have no date in any source read so far; Belachew et al. 2011 states they fell in a gap in local seismic monitoring. If Grandin et al. 2010 does not print a day for them, they are dropped from P6 (31 onsets instead of 34).

## Counts in this draft

- Krafla: 20 rows; 7 with a clock time (K03-K09), 13 at day precision (any of them may still get a time from Bjornsson 1985).
- Afar: 11 rows; 10 with a clock time (A01, A02, A06-A13), A00 at day precision, d3-d5 pending.
- No two listed starts are less than 12 h apart, so declustering drops nothing.
- P6 would have 31 (34 when d3-d5 are dated); P7 17, above its minimum of 8.
