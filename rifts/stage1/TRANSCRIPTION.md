# Arm A5, stage 1: transcription record (DRAFT, not frozen)

MV2, Munim, Inc. (mv2@munimtech.com). Written 2026-12-11 by AI agents working in MV2's name, after the public freeze of `rifts/PREREG-RIFTS.md` (commit 97214bdd, release v0.7.2, 2026-12-11 14:11 UTC). Licence CC BY 4.0.

**Status: draft.** `rift_onsets.DRAFT.csv` is not the frozen list. It becomes `rifts/rift_onsets.csv` only after (1) every value below is checked against the full text of its source as extracted by a sealed job (`sources/fetch_sources.py`, job rift-sources-v1), not only against the reading tool used today, and (2) the three Afar dikes without a date (d3, d4, d5) and the open Krafla rows are resolved from the two sources still unread. Its SHA-256 is then printed from the public file by a sealed job and written into `rifts/ONSETS-FROZEN.md` before any tide is computed.

**No tidal quantity has been computed** for any time in this file, at either site.

## How the sources were read today

Through a public reader service (r.jina.ai) that turns an open PDF into text, then a language-model reading tool asked to quote the passages that give dates and clock times. Its answers are short quotes and summaries, so every value is re-checked against the sealed job's full text before the freeze. Sources read:

| Source (prereg role) | Copy read | Result |
|---|---|---|
| Einarsson & Brandsdottir 2021, Table 1 (Krafla list) | frontiersin.org HTML | 20 rows, Y/M/D only |
| Tryggvason 1980, J. Geophys. 47 (Krafla time, source 1) | journal.geophysicsjournal.com scan with OCR layer | clock times for 7 of the 11 events it covers (Dec 1975 to May 1979) |
| Tryggvason 1984, Bull. Volcanol. 47 (source 2) | Springer | **not read: paywalled** |
| Bjornsson 1985, JGR 90 (source 3) | Wiley | **not read yet: publisher bot check**; a browser session will save it |
| Brandsdottir & Einarsson 1979 (source 4) | OSTI abstract | Sept 1977 only; consistent with T1980, not used (T1980 comes first) |
| Einarsson & Brandsdottir 1980 (source 4) | not needed | July 1978 only; T1980 comes first |
| Belachew et al. 2011, JGR (Afar source 1) | Birkbeck eprint | UTC swarm starts for 9 dikes (their Dikes 2, 3, 7-13); Dike 1 = Sept 2005, Dikes 4-6 not dated, 14th = May 2010 |
| Grandin et al. 2010, JGR (Afar source 2) | HAL and Wiley | **not read yet: bot checks**; a browser session will save it |
| Grandin et al. 2011, G-cubed (Afar source 2) | Florence eprint | month-level table only; no clock times |
| Ayele et al. 2009, GRL (d0 rule) | Florence eprint | day level only (4 Sep 2005 start; restart 20 Sep; no start clock time) |
| Barnie et al. 2016 (2010 dike, source 4) | Birkbeck eprint | 18:09 UTC 20 May 2010 |
| Wright et al. 2012 (source 5) | Florence eprint | no dates for Dikes 4-6, no clock times |

Numbering: Belachew's Dike n is Grandin's d(n-1). Event ids here: K01-K20 in the order of Einarsson & Brandsdottir's table; A00-A13 = d0-d13.

## Rules for cases the pre-registration did not spell out (fixed here, before any tide)

- **R1 (bracket only).** If a source brackets the deflation start between two readings but prints no start time, the deflation has no printed time, and the tremor or swarm start is used if printed (prereg section 4). Applies to K03.
- **R2 (several start times in one source).** If one source prints more than one start time for the same deflation (different instruments, or a slow start then a fast phase), the earliest time printed as the start of the deflation is used; the others go into the note. Applies to K08 (15h on 6 Jan, not the 07h acceleration on 7 Jan) and K09 (11h at the power house, not 19h at Reynihlid).
- **R3 (table against text).** If a source's table and its text disagree on a swarm start, the text sentence that describes the swarm start is used; the table value goes into the note. Applies to A06 (23:29, table 23:48) and A12 (around 08:00 on 28 June 2009; the table row repeats another dike's entry).
- **R4 (precision).** A time printed to the minute is "minute"; a time printed as "about N h" or "around HH:00" is "hour". Both enter P7 alike.
- **R5 (date from a clock time).** If the source's clock time puts the start on a different calendar day from Einarsson & Brandsdottir's date (K04: 23:50 on 19 Jan against 20 Jan), the source's time is used.
- **R6 (d0 at day level).** If neither Ayele 2009 nor Grandin 2010 prints a clock time, d0 enters at day precision on the day Ayele gives as the start of the stronger activity of the episode it describes (4 September 2005; Ayele's figure caption: "Sept. 4 to Oct. 4, 2005 episode"). 20 September 2005 (restart; Wright 2012: "began in earnest") is reported as a report-only alternative, never graded. Disclosure: while reading these dates the agent recalled from general knowledge the dates of the September 2005 new and full moons; no tide was computed, and this rule follows the literal source named by the pre-registration to leave no choice.

## Departures so far (to be listed again in the grading note)

1. Tryggvason 1984 (Krafla time-of-day source 2) cannot be read (paywalled). Rows that would take a time from it stay at the next readable source or at day precision.
2. Dikes d3, d4, d5 have no date in any source read so far; Grandin et al. 2010 (the only listed source expected to date them) is still to be read. If it cannot be read, they are dropped from P6 with this departure stated (P6 would have 31 onsets instead of 34).

## Counts in this draft

- Krafla: 20 rows; 7 with a clock time (K03-K09), 13 at day precision (any of them may still get a time from Bjornsson 1985).
- Afar: 11 rows; 10 with a clock time (A01, A02, A06-A13), A00 at day precision, d3-d5 pending.
- P6 would have 31 (34 when d3-d5 are dated); P7 17, above its minimum of 8, so the pre-registered forecast "P7 graded: 60%" is on course to come true.
