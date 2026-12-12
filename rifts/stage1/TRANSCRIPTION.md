# Arm A5, stage 1: transcription record (FINAL)

MV2, Munim, Inc. (mv2@munimtech.com). Written 2026-12-11/12 by AI agents working in MV2's name, after the public freeze of `rifts/PREREG-RIFTS.md` (commit 97214bdd, release v0.7.2, 2026-12-11 14:11 UTC). Licence CC BY 4.0.

**Status: FINAL (2026-12-12 ~00:40 UTC).** The onset list is `rifts/rift_onsets.csv` (34 rows). Its SHA-256 is printed from the public file by a sealed job (rift-hash-v1) and written into `rifts/ONSETS-FROZEN.md` in the next commit, before any tide is computed. `rifts/stage1/rift_onsets.DRAFT.csv` is kept unchanged as the record of the draft.

**No tidal quantity has been computed** for any time in this file, at either site.

## How the sources were read

1. First pass (2026-12-11 18:00 UTC): a public reader service (r.jina.ai) turned each open PDF into text and a language-model reading tool quoted the passages with dates and clock times.
2. Check (sealed job rift-sources-v1; code `sources/fetch_sources.py`): the job downloaded the same open copies itself, extracted the full text with pypdf, and ran tesseract OCR on the two 1979-80 scans. 9 of 9 sources were read. Every draft value was compared by hand with the full text; all 31 draft rows match (`rifts/stage1/verification.csv`).
3. Grandin et al. 2010 (2026-12-11, ~21:50 UTC): a browser session on MV2's desktop, acting as a normal reader, saved the open HAL copy (1,734,071 bytes, 19 pages) and copied Table 1 ("Dates of the Rifting Events of the Manda Hararo-Dabbahu Rifting Episode", PDF page 4, printed page 3) row by row. The table lists d0-d12 (with sub-rows d0a, d0b, d7a, d7b) with **dates only, no clock times**. A search of the whole PDF found no sentence giving a clock time for any dike or swarm start. The planned sealed re-extraction of this saved PDF could not run (the job lane only accepts a work folder inside the run that files it), so the browser transcription stands; it is cross-checked below.
4. Bjornsson 1985: **not readable.** The publisher asked for a login or purchase; the session stopped there as instructed. This is departure 3.

| Source (prereg role) | Copy read | Result |
|---|---|---|
| Einarsson & Brandsdottir 2021, Table 1 (Krafla list) | frontiersin.org PDF | 20 rows, Y/M/D only (p5) |
| Tryggvason 1980, J. Geophys. 47 (Krafla time, source 1) | journal.geophysicsjournal.com scan, OCR | clock times for 7 of the 11 events it covers |
| Tryggvason 1984, Bull. Volcanol. 47 (source 2) | Springer | **not read: paywalled** (departure 1) |
| Bjornsson 1985, JGR 90 (source 3) | Wiley | **not read: login/purchase required** (departure 3) |
| Brandsdottir & Einarsson 1979 (source 4) | OSTI abstract page | Sept 1977 only; T1980 comes first |
| Einarsson & Brandsdottir 1980 (source 4) | journal.geophysicsjournal.com scan, OCR | July 1978 only; T1980 comes first |
| Belachew et al. 2011, JGR (Afar source 1) | Birkbeck eprint | UTC swarm starts for 9 dikes (d1, d2, d6-d12); d3-d5 "occurred during a gap in local-scale seismic monitoring" (p4) |
| Grandin et al. 2010, JGR, Table 1 (Afar source 2) | HAL submitted version, saved by a browser session | dates for d0-d12, no clock times; supplies d3, d4, d5 |
| Grandin et al. 2011, G-cubed (Afar source 2) | Florence eprint | month-level table only |
| Ayele et al. 2009, GRL (d0 rule) | Florence eprint | day level only: "stronger activity commenced on September 4" (p2) |
| Barnie et al. 2016 (2010 dike, source 4) | Birkbeck eprint | 18:09 UTC 20 May 2010 |
| Wright et al. 2012 (source 5) | Florence eprint | not needed (no dike left undated) |

Full SHA-256 values and URLs of the sealed-extraction copies: `rifts/stage1/sources-sha256.txt`.

Numbering: Belachew's Dike n is Grandin's d(n-1). Event ids: K01-K20 in the order of Einarsson & Brandsdottir's table; A00-A13 = d0-d13.

## How Grandin 2010 was applied (rule R7, fixed before the text was read)

- **d3, d4, d5 (A03-A05):** Grandin's Table 1 prints a single date for each: 10 Sep 2006, 7 Dec 2006, 14 Jan 2007. None is a date range or an InSAR acquisition interval, so under R7 each enters at day precision (12:00 UTC) and stays in P6. They have no clock time, so they are not in P7.
- **Why these are event days, not image intervals (context only; not a listed source, no value taken from it):** Hamling et al. 2009 (Geophys. J. Int. 178, 989-1003, doi 10.1111/j.1365-246X.2009.04163.x) says the September 2006 dike was dated by a local swarm of 14 ML 2.6-3.4 earthquakes near Ado'Ale on 10 September 2006, and that continuous GPS puts the December and January intrusions on 7 December 2006 and 14 January 2007. Those are the same days as Grandin's table. This reading went through a summarising reader tool; sealed job rift-hash-v1 also extracts Hamling's full text so the three sentences can be checked word for word (`results/rift-hash/`).
- **d0 (A00):** Grandin prints 24 Sep 2005 for d0 with no clock time. Rule R6 (written and published before Grandin was read) says that when neither Ayele 2009 nor Grandin 2010 prints a clock time, d0 enters on Ayele's day, 4 September 2005. That is what the list uses. 24 September 2005 joins 20 September 2005 as a **report-only** alternative; neither is ever graded. Disclosure, repeated from R6: the agent that wrote R6 recalled the dates of the September 2005 new and full moons; the choice was fixed by the earlier written rule, not now.
- **Cross-check of the browser transcription:** for the nine dikes Belachew also dates, Grandin's day agrees exactly for seven (d1, d2, d8, d9, d10, d11, d12). For d6 and d7 Grandin gives the day after Belachew's swarm start (12 Aug 2007 against 11 Aug 23:29 UTC; 12 Nov 2007 against 11 Nov 16:04 UTC), consistent with Grandin dating the main dike opening rather than the first earthquake. Belachew comes first in the source order, so those rows keep Belachew's times. For d3-d5 the transcribed days agree with Hamling et al. 2009. No sign of a misread row.
- **Bjornsson 1985:** not readable, so R7's Krafla part changes nothing: K01, K02 and K10-K20 stay at day precision and K05 keeps its tremor time.

## Rules for cases the pre-registration did not spell out (fixed before any tide)

- **R1 (bracket only).** If a source brackets the deflation start between two readings but prints no start time, the deflation has no printed time, and the tremor or swarm start is used if printed (prereg section 4). (Not needed in the end: K03 has a printed deflation start.)
- **R2 (several start times in one source).** The earliest time printed as the start of the deflation is used; the others go into the note. Applies to K08 and K09.
- **R3 (table against text).** The text sentence that describes the swarm start is used; the table value goes into the note. Applies to A06 and A12.
- **R4 (precision).** A time printed to the minute is "minute"; "about N h" or "around HH:00" is "hour". Both enter P7 alike.
- **R5 (date from a clock time).** If the source's clock time puts the start on a different day from Einarsson & Brandsdottir's date (K04), the source's time is used.
- **R6 (d0 at day level).** See above.
- **R7 (sources read later).** Applied as described above.

## Departures (to be listed again in the grading note)

1. Tryggvason 1984 (Krafla time-of-day source 2) could not be read (paywalled).
2. The planned sealed re-extraction of the saved Grandin 2010 PDF could not run; its Table 1 rests on a browser transcription, cross-checked against Belachew 2011 and Hamling 2009 as above.
3. Bjornsson 1985 (Krafla time-of-day source 3) could not be read (login or purchase required). Up to 13 Krafla rows that it might have timed stay at day precision, so P7 has 17 onsets instead of possibly up to 30.

No dike was dropped: all 34 expected rows are in the list.

## Counts in the final list

- Krafla: 20 rows; 7 with a clock time (K03-K09: 4 minute, 3 hour), 13 at day precision.
- Afar: 14 rows; 10 with a clock time (A01, A02, A06-A13), 4 at day precision (A00, A03, A04, A05).
- No two listed starts are less than 12 h apart, so declustering drops nothing.
- **P6 (fortnightly, all precisions): n = 34** (minimum 15). **P7 (tidal phase, minute or hour): n = 17** (minimum 8).
