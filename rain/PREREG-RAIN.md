# PREREG-RAIN: do Kilauea's 2024-26 fountain episodes start after wet spells? (Line R)

By MV2, Munim, Inc. (mv2@munimtech.com). Written 2026-12-16, before any rain statistic of the
onsets was computed. Work carried out by AI agents working in his name; no human expert has
checked it. Text CC BY 4.0; code Apache-2.0. Part of the repo's program: what periodic or
environmental forcing, if any, times volcanic onsets (Earth tides: five null arms, see README).

## Question and prior claim

Farquharson and Amelung (Nature 580, 491-495, 2020, doi 10.1038/s41586-020-2172-5) proposed that
extreme rainfall raised pore pressure at 1-3 km depth by 0.1-1 kPa and triggered Kilauea's 2018
rift eruption, and said that Kilauea's historical eruptions and intrusions are "almost twice as
likely to occur during the wettest parts of the year". Poland et al. (Nature 602, E7-E10, 2022,
doi 10.1038/s41586-021-04163-1) disputed this: no significant rain-eruption correlation, and the
2018 eruption followed magma pressurization; the authors replied (Nature 602, E11-E14, 2022).
A critic quoted by Smithsonian Magazine (2020) noted that one tidal cycle changes stress by more
than the modelled rain effect.

The 2024-26 summit eruption gives a new, independent test set that neither paper saw: 58 lava
fountain episodes, each starting at an hour HVO reports, in a system that is repeatedly brought
to the edge of failure by recharge (Flinders et al., Science 2026, doi 10.1126/science.aef2931:
onsets come near a slowly drifting tilt threshold). Poland (quoted by AIP, 2020) called it
conceivable that rain gives a small kick that pushes a system near the edge over it; if so,
onsets should follow wetter spells than other days of the same eruption. Our tide arm A1 (same 57 onsets) found no tidal timing; tidal
stresses are kPa-scale, so the expectation from physics is a null here too.

## Data (fixed)

- Onsets: `episodes_transcribed.csv` in this repo (episodes 1-57, HST start times, unchanged
  since arm A1) plus episode 58, 2026-12-13 22:25 HST (HVO, 15 Dec 2026 09:48 HST: "Lava
  fountaining occurred between 10:25 p.m. on December 13 and 4:23 a.m. HST on December 14").
  Onset day = local HST calendar day. Episodes after 58 belong to later tests, not this one.
- Rain: daily precipitation_sum (mm) from the Open-Meteo historical archive
  (archive-api.open-meteo.com, ERA5/ERA5-Land reanalysis, default "best match" model), at
  19.41 N, 155.28 W, timezone Pacific/Honolulu, 2024-09-01 to 2026-12-13. Climatology from the
  same source, 1991-01-01 to 2020-12-31. Robustness only: the same series with models=era5.
  Raw responses and their SHA-256 are saved; the daily series is committed with the results.
- Study window: local days 2024-12-23 (episode 1) to 2026-12-13 (episode 58), 721 days.

## Data gate RG-R (else REFUSED, no grading)

No missing day from 2024-09-01 to 2026-12-12; the 13-15 March 2026 Kona-low storm sums to more
than 100 mm; the returned grid point lies within 0.2 degrees of the target; climatology complete.

## Statistics

P_W(d) = rain on the W local days before day d (day d excluded). For each day of the study
window this is computed for W = 7, 30 and 90.

- **R1 (primary).** T = mean over the 58 onsets of ln(1 + P30). Null: all 721 circular shifts of
  the whole onset sequence inside the study window (keeps the episode spacing; exhaustive, no
  random numbers; the unshifted sequence counts). One-sided p = share of shifts with T >= T_obs.
  **RAIN-TIMING if p < 0.05; otherwise NULL.**
- **R2 (secondary).** Same with W = 7 and W = 90 (report p for wetter and for drier).
- **R3 (secondary, the 2020 seasonal claim).** Wet months = calendar months whose 1991-2020
  mean rain at the grid point exceeds the mean of the 12 monthly means. RR = (onsets per wet
  day) / (onsets per dry day) over the study window; p from the same circular shifts (count of
  onsets on wet-month days >= observed). The 2020 statement corresponds to RR near 2.
- **Report only.** Power of R1 under a planted "rain advance" (each onset of a shifted copy
  moves, with probability 0.2 or 0.4, to the wettest-P30 day among itself and the 7 days before;
  200 copies each, seed 20261216 + 100q). The same R1-R3 on the models=era5 series.

## Decisions, forecast, and what was seen before writing

- Grades: R1 decides the label. R2/R3 are reported with their p and never relabel R1. If RG-R
  fails the job stops and is re-run as a new version without any change to these rules.
- MV2's forecast: R1 NULL, probability 0.75; R3 RR below 2, probability 0.8.
- Seen before writing (disclosed): the onset list (public since arm A1); daily rain from the
  same API for 1-20 March 2026 (an access check, which showed the 13-15 March Kona low, about
  360 mm) and 5-15 December 2026 (a freshness check, 0.6-13.9 mm a day). We noticed that the
  gap after episode 43 (10 March) to episode 44 (9 April), which spans that storm, is the
  longest of 2026. No other rain value and no statistic was looked at.
- Limits stated in advance: a reanalysis grid cell, not a summit gauge (Poland et al. stress
  steep rain gradients); episodes are not independent (the shift null keeps their spacing, but
  58 onsets in 721 days give limited power, reported above); this tests summit fountain onsets,
  not the rift intrusions of the 2020 paper; heavy rain also disturbs tiltmeters, which affects
  forecasts but not the observed onset times used here.

Code: `rain/rain_test.py` (standard library only), tests `rain/test_rain_test.py`.
