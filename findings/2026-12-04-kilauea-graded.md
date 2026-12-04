# Kilauea 2024-26 arm graded: no detectable tidal modulation (2026-12-04)

MV2, Munim, Inc. (mv2@munimtech.com). Text CC BY 4.0. Graded by AI agents working in MV2's name against PREREG.md (frozen 2026-12-01, v0.1.0); no human expert has checked it yet.

## Run
- Job kft-v1 (compete id 1ca36db21048), python:3.12, numpy 2.5.5, pyerfa 2.0.1.5. Ran 2026-12-03 21:24-21:29 UTC. All steps exited with code 0, and the 9 unit tests passed.
- PREREG.md was public when the job ran (prereg_public true).
- Onsets were read from the USGS HVO eruption-information page (onset_source usgs_page): 57 retrospective episodes, 0 prospective. There were 0 mismatches over 1 minute against our committed transcription (episodes_transcribed.csv). The page lists every episode twice (once in the summary table and once in the timeline), and the parser kept the first occurrence.
- Raw outputs are in results/kft-v1/: kft_summary.json, kft_onsets.csv (phase, Moon-only phase, cos 2E and range percentile per episode), phase tables for Dec 2026-Nov 2027 and the job logs. The fetched USGS HTML page is not committed because of its size.

## Gates
- G0 (at least 50 finite phases): pass, n = 57.
- G1 (model sanity): pass. Peak uplift 0.375 m, trough -0.189 m. cos 2E is 0.991 at the new moon of 2025-01-29, 0.987 at the full moon of 2025-01-13 and -1.000 at the first quarter of 2025-02-05.

## Primary tests (pre-registered)
| Test | Statistic | Null (724 day shifts) | p_shift | Schuster p | Pass |
|---|---|---|---|---|---|
| P1 short-period phase | R = 0.163, mean phase 181.6 deg | median 0.140, 97.5% 0.245 | 0.339 | 0.219 | no |
| P2 spring-tide preference | C = mean cos 2E = 0.004 | 2.5% -0.176, 97.5% 0.151 | 0.466 (one-sided) | - | no |

**Headline (pre-registered wording): "no detectable tidal modulation".** Detectable amplitude (2 x the 97.5th percentile of the null R): R about 0.49.

Our forecast before computing put 72% on this headline, 12% on P1 passing and 20% on P2 passing.

## Hand checks by the grader
- Schuster p = exp(-N R^2): exp(-57 x 0.16324^2) = 0.219 (P1). The Moon-only value is exp(-57 x 0.18734^2) = 0.135, and episodes 18-57 give exp(-40 x 0.18377^2) = 0.259. All three match the job.
- cos 2E against known lunar phases: episode 31 (2025-08-23 00:04 UTC, new moon 06:06 UTC) gives 0.992; episode 43 (2026-03-10 19:17 UTC, last quarter 03-11 09:38 UTC) gives -0.974; episode 52 (2026-07-29 05:10 UTC, full moon 14:35 UTC) gives 0.985; episode 1 (2024-12-23 12:20 UTC, last quarter 12-22 22:18 UTC) gives -0.976. All have the expected sign and size.
- Detectable amplitude: 2 x 0.24547 = 0.491, as reported.
- Phase histogram from kft_onsets.csv (45-degree bins from 0 = tidal uplift maximum): 7, 7, 7, 6, 16, 4, 6, 4 (n = 57). The 180-225 bin (just after the tidal minimum) holds 16. Under the shift null this degree of concentration is unremarkable (p_shift 0.34).

## Report-only (never graded)
- Episodes 18-57 (n = 40): R = 0.184, p_shift 0.308; C = 0.072, p_shift 0.292.
- Moon-only phase: R = 0.187, Schuster p 0.135, p_shift 0.150.
- Tidal-range index: mean percentile 49.9, p_shift 0.494.
- Time of day (HST): R = 0.152, Schuster p 0.268. There is no daily clustering.

## What it means, and what it does not
The 2024-26 onsets show no tidal phase preference and no spring-tide preference at the sensitivity 57 episodes allow. Only strong locking (a mean resultant length near 0.5) would reliably have been seen. A fortnightly preference needed C above about 0.15 just to reach significance (observed 0.004). Weak tidal nudging of a few to some tens of percent is not excluded. Ocean loading is not modelled, which can shift the local phase but cannot hide a concentration from the non-directional P1 test.

## Next
- Prospective check (pre-registered, since neither test passed): report the phases of episodes 58-77 from the public phase tables as an out-of-sample check of the null. HVO's forecast of 2026-12-03 put episode 58 at 7-15 December, most likely 9-10 December.
- Etna arm: the onset list was frozen and committed on 2026-12-04, just before this note. It was built and hashed before this result was read. Stage 2 (etna-tides-v1) is filed.
- Historical arm: waiting for its extraction job.
