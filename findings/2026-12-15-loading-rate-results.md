# Loading-rate synthesis: results of the sealed job kft-loadrate-v1 (2026-12-15)

Report only. Method fixed in public on 2026-12-14 (findings/2026-12-14-loading-rate-plan.md, commit
cf87e1ff). Nothing here changes a graded verdict: arms A1-A5 are all NULL. The sealed job ran on the
Blade on 2026-12-15, 11:00-11:11 UTC, exit 0, unit tests passed. Outputs are committed unchanged in
results/loadrate-v1/.

## Gates

- LR0 (rerun the pinned upper_limit.py on A1-A3 and compare every a95 with the committed file): PASS.
  Kilauea 0.57, Etna 0.48, historical Kilauea 0.36, pooled 0.38, identical to the committed values.
- LR1 (recompute the graded A5 R from the committed rift_onset_phases.csv, tolerance 1e-9): DIFFER,
  R = 0.261126 against the graded 0.2610186734. Reported, not hidden. Cause: the CSV stores each phase
  to 0.1 degree, while the graded R came from unrounded phases (rift_summary.json R = 0.2610186734).
  A difference of 1.1e-4 is of the size 0.1-degree rounding of 17 phases can produce. The 1e-9
  tolerance in the gate was set too tight; it did not test the science. The A5 limit below was computed
  from the rounded-phase R (0.261126); we have not rerun it with the unrounded R, so its second decimal
  is unchecked.

## Results (T_tide = 12.4206 h, M2; K_min = 2 pi T_gap / (a95 T_tide))

| Arm | n onsets | n phase | R | median gap (d) | a95 | K_min |
|---|---|---|---|---|---|---|
| A1 Kilauea 2024-26 fountains | 57 | 57 | 0.163 | 10.9 | 0.57 | 232 |
| A2 Etna 2020-22 fountains | 60 | 60 | 0.121 | 2.05 | 0.48 | 52 |
| A3 Kilauea 1959-86 fountains | 75 | 75 | 0.078 | 20.8 | 0.36 | 701 |
| A4 Sundhnukur dikes 2023-25 | 10 | 10 | 0.170 | 38.3 | 0.77 | 603 |
| A5 Krafla + Manda-Hararo dikes | 34 | 17 | 0.261 | 100.1 | 0.89 | 1366 |
| A5a Krafla alone | 20 | 7 | 0.403 | 100.0 | none | none |
| A5b Manda-Hararo alone | 14 | 10 | 0.329 | 100.2 | none | none |

(a95 for A5a and A5b is None: with 7 and 10 timed onsets and R this large the tool gives no 95% limit.)

Strongest bound: A5, dsigma >= 1366 x A, where A is the tidal stress amplitude at the source. For an
assumed A = 1 kPa that is about 1.4 MPa gained between onsets (illustration only, not a measurement).
The weakest bound is Etna, 52 x A, because its eruptions come every two days.

## How to read it

1. In the threshold model, the null for slow systems says the load grows by at least a thousand
   tidal amplitudes between onsets. That is easy to believe for rifts that refill over months, so the
   rift null is what the model expects and is not a surprise.
2. A4 and A5 have so few timed onsets (10 and 17) that a95 is close to the model's own ceiling
   (a < 1). Their K_min is weak evidence about the loading rate; A1-A3 carry the information.
3. None of this holds in the nucleation regime of Beeler and Lockner (2003), where modulation depends on
   A / (a sigma), not on the loading rate. A null cannot tell the two apart.
4. The seasonal null (eruption-seasonality) is the same model at a period 706 times longer, so for one
   loading rate a seasonal stress of the same size modulates 706 times less. The next step, a
   reconciliation across tide and season, waits for the calibration job
   (eruption-seasonality-calib-v1), because the 1700-1999 sign problem makes the seasonal side
   unsettled.

## Kilauea episode 58 (prospective test P5)

HVO's own page, "Photo & Video Chronology: Kilauea summit eruption episode 58" (usgs.gov, dated
2026-12-14): "Episode 58 of the ongoing Halemaʻumaʻu eruption occurred between 10:25 p.m. HST on
December 13 and 4:23 a.m. HST on December 14, 2026." That is 08:25-14:23 UTC on 14 December, which
matches the provisional onset logged on 12-14 (08:25 UTC, phase 230.5 deg, cos2E -0.4245). The
provisional label can be dropped. P5 is graded only at episode 77 or on 2027-12-31.

Prepared by AI agents working in MV2's name (Munim, Inc.); not yet checked by a human expert.
Text CC BY 4.0, code Apache-2.0.
