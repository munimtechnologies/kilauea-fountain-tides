# 2026-12-08: Iceland stage 1 (sources found so far) and the pooled test P4 coded

By MV2, Munim, Inc. (mv2@munimtech.com). Prepared by AI agents working in his name; no human expert has checked it yet. Licence: CC BY 4.0 (text), Apache-2.0 (code).

**Blindness.** Nothing in this note computes or looks up a tidal quantity for any Iceland event. No Iceland onset list is frozen yet, and `iceland/iceland_onsets.csv` does not exist in the repository. The rules are those of `iceland/PREREG-ICELAND.md` (FROZEN 2026-12-05 ICELAND), unchanged.

## 1. What the Icelandic Meteorological Office itself wrote (source 1 of the frozen source order)

On 2026-12-08 MV2's browser session read IMO's own news pages (`en.vedur.is`; the live pages showed only menus, so Wayback Machine copies of the same IMO pages were read) and copied the sentence that dates the start of each intrusion's earthquake swarm. Quotes are cut to about 80 characters. Iceland keeps UTC all year.

| Event | Date | IMO sentence on the swarm start (as written) | Planned onset (UTC) | Precision |
|---|---|---|---|---|
| D01 | 10 Nov 2023 | "...due to the intense earthquake swarm that commenced 3pm today at Sundhnjúkagígar" | 15:00 | hour |
| D02 | 18 Dec 2023 | "The eruption was preceded by an earthquake swarm that started at 21:00." | 21:00 | hour |
| D03 | 14 Jan 2024 | "At around 03:00 UTC today, an intense series of earthquakes began at the Sundhn..." | 03:00 | hour |
| D04 | 8 Feb 2024 | "At 5:30 this morning an intense seismic activity started north-east of mt. Sýli..." | 05:30 | minute |
| D05 | 2 Mar 2024 | "...the seismicity that began just before 16:00 UTC today has ceased." | 16:00 | hour |
| D06 | 16 Mar 2024 | no swarm start found; IMO gives the first warning to Civil Protection at 19:43 UTC (a warning, not a swarm start) | next source | |
| D07 | 29 May 2024 | no swarm start found ("Intense seismic activity is ongoing...") | next source | |
| D08 | 22 Aug 2024 | "At 20:48 UTC an intense earthquake swarm started in the Sundhnúkur crater row..." | 20:48 | minute |
| D09 | 20 Nov 2024 | "A small earthquake swarm began at around 10:30 PM on 20 November." | 22:30 | hour |
| D10 | 1 Apr 2025 | "An earthquake swarm began at around 6:30 AM this morning on the Sundhnúks Crater..." | 06:30 | hour |
| D11 | 16 Jul 2025 | no swarm start found (update of 01:20 says a swarm "has started") | next source | |

Precision convention, fixed now and before any tide is read: a clock time IMO writes with "around", "just before" or on the full hour (HH:00) counts as **hour**; a time with non-zero minutes stated without "around" counts as **minute**. Both enter P1 alike, so the convention cannot change any graded number; it only labels rows honestly.

**IG0 is met by IMO alone:** eight retrospective dike onsets (D01-D05, D08-D10) have minute or hour precision, and the gate needs eight. The 12-hour declustering removes none of them (the closest pair is weeks apart).

For D06, D07 and D11 the frozen source order goes on to Parks et al. 2025 (EPSL 658, 119324) Table 1, then the fibre-optic strain onsets (doi 10.1126/science.adu0225), then the Journal of Earth Science 2026 table (doi 10.1007/s12583-026-0617-y). The open-access copy of Parks et al. could not be read by our text tools (the publisher refuses scripted access and the repository PDF is over 10 MB), so a browser session reads Table 1 next. Only if none of the three gives a time does an event enter as a day-precision row (12:00Z, P2 only). The secondary list (eruption onsets E01-E09) is built from the same sources. No leads from news reports or Wikipedia enter the list.

## 2. P4, the pooled fortnightly test, is now code

`power/pooled_fortnightly.py` with `power/test_pooled_fortnightly.py` implements section 5 of PREREG-ICELAND.md exactly: C_pool = mean cos 2E over every onset of the four lists (one weight per onset), the same integer-day shift applied to all lists at once over the 724 shifts, two-sided p = min(1, 2 min(p_spring, p_neap)), pass at 0.025. Report only: equal weight per arm, and each arm's C next to its median interval between onsets.

- cos 2E is evaluated exactly at every onset and shifted time with the pinned model (`kilauea_tides.py` 0.1.0, commit 17185d76); it depends only on the Sun-Moon elongation, so it is the same at every site.
- The script refuses to grade until the Iceland list matches the SHA-256 in `iceland/ONSETS-FROZEN.md`, and refuses if any of the three graded arms fails to reproduce (n exactly, C within 0.001 of 0.004 / -0.0531 / 0.0751, every row within 0.002 of the arm file's own cos2E column).
- A sealed job (`power/sealed-p4/`, run name pooled-p4-code-v1) runs the unit tests and the reproduction check only (`--check-arms`). It computes no pooled statistic and no null distribution.

**Disclosure.** P4 was defined on 2026-12-05, before any Etna or historical number was read. Since then the three per-arm C values have been published (12-06), so the three-arm part of C_pool can be worked out by hand: (57 x 0.004 + 60 x (-0.0531) + 75 x 0.0751) / 192 = about +0.014, close to zero. What is not known to anyone is its joint-shift null distribution and the Iceland part. The forecast stays as frozen: P4 most likely null.

## 3. Still waiting

- Sealed job volc-power-null-v1 (power study and upper limits, filed 12-07) is queued for memory; it has not run.
- Kilauea episode 58 (prospective test P5) had not started on 2026-12-08 (HVO forecast window 9-13 December, most likely 10-11 December).
