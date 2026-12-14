# Loading-rate synthesis across the five arms: plan stated before any number (2026-12-14)

Report only. Nothing here is a pre-registered test, and nothing in it can change the graded
verdicts of arms A1-A5 (all NULL). This note fixes the method in public before the sealed job
`kft-loadrate-v1` computes anything, so the numbers cannot shape the method.

## Question

Every arm was null. Is that what a simple threshold-failure model expects, given how fast each
system reloads? In the threshold picture of Beeler and Lockner (2003,
https://doi.org/10.1029/2001JB001518), an onset happens when a steadily rising load plus the
tidal stress first reaches a threshold. If the load rises at a constant rate
r_load = dsigma / T_gap (dsigma is the stress gained between onsets, T_gap is the time between them)
and the tidal stress is A sin(2 pi t / T_tide), then for r_tide = 2 pi A / T_tide < r_load the
onset phase has density (1 + a cos phi) / 2 pi with

    a = r_tide / r_load = 2 pi A T_gap / (dsigma T_tide).

This is exactly the cosine model of our pinned `power/upper_limit.py`. So each arm's 95% upper
limit a95 turns into a lower limit on the stress gained per cycle, in units of the tidal stress
amplitude at the source:

    dsigma / A >= K_min = 2 pi T_gap / (a95 T_tide).

Slow systems (long T_gap) give the strongest limits. That is why the rift arm (A5) was chosen.

## Method (fixed now)

- Code: `loadrate/loadrate.py` (this commit) and the pinned, unchanged `power/upper_limit.py` at
  commit ddae432c. `loadrate/fetch_pinned.py` downloads every input from that commit and refuses
  to continue unless each file's SHA-256 matches jsDelivr's listing.
- Gate LR0: rerun `upper_limit.py` on A1-A3 with its own defaults (20,000 simulations, seed
  20261207+i) and compare every a95 with the committed
  `results/power-null-inspiron-1208/pw/out/upper_limit_summary.json`. A difference is reported,
  not hidden.
- Gate LR1: recompute the graded A5 R from `results/rift-stage2/rift_onset_phases.csv` (expect
  0.26101867339).
- New limits (same tool, `limits(n, R, n_sim=20000, seed)`): A4 Sundhnukur (seed 20261227), A5
  pooled (20261228), A5a Krafla (20261229), A5b Manda-Hararo (20261230).
- T_gap: the median gap between successive onsets within each sequence (A3 by `sequence`, A5 by
  `episode`), using every onset in the arm's file, including those known only to the day.
- T_tide = 12.4206 h (M2). Our phase is that of the full body-tide vertical displacement, which is
  mostly semidiurnal at these latitudes. This is an approximation and is stated as one.
- Output: K_min per arm and the strongest one. dsigma in MPa is shown only for an assumed
  A = 1 kPa, as an illustration, not a measurement.

## Limits stated in advance

The model assumes a sharp threshold, constant loading between onsets, and a phase set by the
body tide alone (no ocean loading, no rate-and-state nucleation delay). In the nucleation regime
of Beeler and Lockner, the modulation depends on A / (a sigma) rather than on the loading rate,
and K_min does not apply. The median gap mixes fast and slow parts of each sequence. A null
cannot say which of these assumptions fails.

## Kilauea episode 58 (provisional, for P5)

The National Weather Service in Honolulu, as reported by GeologyPage on 2026-12-14
(https://www.geologypage.com/2026/12/kilauea-episode-58-lava-fountains-december-2026.html), put
the start of sustained fountaining at 22:25 HST on 13 December (2026-12-14 08:25 UTC) and the
end at 04:23 HST (14:23 UTC). HVO's own notice has not been read yet. The same job reads the
episode's tidal phase from the frozen table `results/kft-v1/kft_phase_table_2026-12.csv`.
P5 is graded only at episode 77 or on 2027-12-31.

Prepared by AI agents working in MV2's name (Munim, Inc.); not yet checked by a human expert.
Text CC BY 4.0, code Apache-2.0.
