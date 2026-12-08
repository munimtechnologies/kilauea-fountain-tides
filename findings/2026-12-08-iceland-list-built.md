# 2026-12-08 (later): Iceland onset list built; two sources disagree by up to two hours

By MV2, Munim, Inc. (mv2@munimtech.com). Prepared by AI agents working in his name; no human expert has checked it yet. Licence: CC BY 4.0 (text), Apache-2.0 (code).

**Blindness.** Nothing in this note computes or looks up a tidal quantity (phase, cos 2E, moon age) for any Iceland event. The rules are those of `iceland/PREREG-ICELAND.md` (FROZEN 2026-12-05 ICELAND), unchanged. The list below is the planned `iceland/iceland_onsets.csv`; it is committed together with `iceland/ONSETS-FROZEN.md` once a sealed job (hash-iceland-v1, standard library only, no network) has printed its SHA-256. No hash is guessed or written by hand.

## 1. Parks et al. 2025, Table 1 (source 2 of the frozen order)

On 2026-12-08 MV2's browser session opened the open-access copy of Parks et al. 2025 (EPSL 658, 119324; White Rose eprint 229677) and copied Table 1 ("Overview of diking events and eruptions that occurred between November 2023 and December 2024..."). The table gives a "Start time" for each diking event and states no time zone; the word "UTC" does not occur in the paper. Iceland keeps UTC all year, so we read the times as UTC.

| Row | Dates of diking (as printed) | Start time (as printed) |
|---|---|---|
| 1 | 10.11.2023 to 11.11.2023 | 16:55 |
| 2 | 18.12.2023 to 19.12.2023 | 20:47 |
| 3 | 14.1.2024 | 02:55 |
| 4 | 8.2.2024 | 05:07 |
| 5 | 2.3.2024 | 14:37 |
| 6 | 16.3.2024 | 19:29 |
| 7 | 29.5.2024 | 10:42 |
| 8 | 22.8.2024 to 23.8.2024 | 20:48 |
| 9 | 20.11.2024 to 21.11.2024 | 22:20 |

Sources 3 and 4 were also opened. The fibre-optic study (Science, doi 10.1126/science.adu0225) gives no dike-onset clock time in its text (its Fig. 2 marks eruption times, which match IMO's for 16 March and 29 May 2024) and predates July 2025. The Journal of Earth Science 2026 paper (doi 10.1007/s12583-026-0617-y) has no clock times in its main text; its event list is a supplementary download (Table S1) that was not opened.

## 2. The list, by the frozen source order (IMO first)

| Event | Onset (UTC) | Precision | Source |
|---|---|---|---|
| D01 | 2023-11-10 15:00 | hour | IMO |
| D02 | 2023-12-18 21:00 | hour | IMO |
| D03 | 2024-01-14 03:00 | hour | IMO |
| D04 | 2024-02-08 05:30 | minute | IMO |
| D05 | 2024-03-02 16:00 | hour | IMO ("just before 16:00") |
| D06 | 2024-03-16 19:29 | minute | Parks Table 1 (IMO gives no swarm start) |
| D07 | 2024-05-29 10:42 | minute | Parks Table 1 (IMO gives no swarm start) |
| D08 | 2024-08-22 20:48 | minute | IMO |
| D09 | 2024-11-20 22:30 | hour | IMO ("around 10:30 PM") |
| D10 | 2025-04-01 06:30 | hour | IMO ("around 6:30 AM") |
| D11 | 2025-07-16 12:00 | day | no source gives a start time (P2 only) |

Secondary list (report only), eruption onsets from IMO: E01 2023-12-18 22:17, E02 2024-01-14 07:57, E03 2024-02-08 06:02, E04 2024-03-16 20:23, E05 2024-05-29 12:46, E06 2024-08-22 21:26 (from an update header), E07 2024-11-20 23:14, E08 2025-04-01 09:44, E09 2025-07-16 (day precision; IMO's pages as read give no time).

- **IG0 (power gate) is met:** 10 retrospective dike onsets have minute or hour precision (gate: 8). P1 will use n = 10, P2 n = 11. The 12-hour declustering removes none.
- No intrusion happened between 16 July 2025 and the freeze (2026-12-05); IMO reports continued uplift at Svartsengi (about 29 million m3 by August 2026). The prospective list is empty so far.
- Quotes in the CSV's note column are cut to about 80 characters and written in plain ASCII (accents dropped, e.g. "Syli" for "Sýli"), so that the hashed file has no encoding ambiguity.
- The list above is frozen as it stands. Stated limit: the JES 2026 supplementary Table S1 (a download) was not read; if it gives a start time for D11, P1 lost one onset (n 10 instead of 11). D11 still enters P2, where a time off by up to 12 hours moves 2E by at most about 12 degrees (the Sun-Moon elongation E advances about 12 degrees a day).

## 3. A measurement on the way: how well is a dike onset known?

IMO and Parks et al. both date seven of the same intrusions. Their start times (Parks minus IMO) differ by +115, -13, -5, -23, -83, 0 and -10 minutes (D01, D02, D03, D04, D05, D08, D09). The median absolute difference is 13 minutes, but two of seven differ by more than an hour. The likely reason is that the two sources mark different moments (the first earthquakes of a swarm vs. the start of rapid deformation or dike propagation), not that either is wrong.

This matters for any tidal-phase test of dike onsets. At Svartsengi (64° N) the body-tide phase cycle is mostly diurnal, so one hour is about 15° of phase and two hours about 30°. A phase-locking signal sharper than the definition of "onset" cannot be seen, whatever the statistics. None of the sources we read discusses this disagreement; we have not searched further for it.

**Declared now, before any tide is computed (report only, not a test):** the grading run will also report P1's R and Schuster p and P2's C for a "Parks-first" variant in which D01-D09 take Parks's Table 1 times (minute precision) and D10-D11 stay as above. It changes no frozen rule or verdict; it shows how much the answer depends on which source defines "onset".

## 4. Still waiting

- volc-power-null-v1 (power study, upper limits) and pooled-p4-code-v1 (P4 reproduction check) are still queued for memory in the shared sealed queue. Both are also being run on MV2's Inspiron through an MT Code thread (the 12-05 and 12-06 arms ran there first too); results from either machine are reported, and if both run, compared.
- Kilauea episode 58 (prospective test P5) had not started on 2026-12-08 09:30Z (HVO window 9-13 December).
