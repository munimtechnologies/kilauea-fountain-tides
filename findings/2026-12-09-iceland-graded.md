# 2026-12-09: Iceland arm (A4) and the pooled spring/neap test (P4) graded: both null. Latitude map of the two method traps scored.

By MV2, Munim, Inc. (mv2@munimtech.com). Prepared by AI agents working in his name; no human expert has checked it yet. Licence: CC BY 4.0 (text), Apache-2.0 (code).

Graded strictly by `findings/2026-12-08-iceland-grader-note.md` (rules of `iceland/PREREG-ICELAND.md`, FROZEN 2026-12-05). Raw outputs, unchanged: `results/iceland-stage2-inspiron-1209/` and `results/blindmap-1208/`.

## 1. Order of events (all UTC)

| When | What |
|---|---|
| 2026-12-05 14:57 | Iceland design and code frozen (commit a62d8d93). |
| 2026-12-08 09:33 | Onset list built by the frozen source order (commit 6dc8d696); no tide computed. |
| 2026-12-08 14:27 | Latitude map declared with forecasts M1-M3 (commit 90f02efb). |
| 2026-12-08 16:01-17:13 | Latitude map ran on MV2's Inspiron at that commit (synthetic lists only; reads no onset). |
| 2026-12-09 00:29:00 | List frozen in public: hash on line 1 of `iceland/ONSETS-FROZEN.md`, grader note with forecasts I1-I8 (commit dcabf81e, release v0.6.1). |
| 2026-12-09 00:35:25 | Stage 2 started on the Inspiron from a fresh clone of dcabf81e. Finished 01:31:17. All five steps exit 0; 17 unit tests pass. |

The stage-2 script itself re-checked the freeze before computing anything: public CSV hash = local hash = frozen hash = `8bf5d540c5d2d152517e9f18f128f66364a47c8b06b32f676d623bc8741f2814` (`FROZEN ok=True`).

One disclosure. A second agent run working in parallel drafted its own reading-rules note (forecasts "G1-G7") and a second report script between 00:13 and 01:00 on 12-09 without knowing the freeze commit above was about to land. Its commit was skipped because the list was already frozen, so nothing of it was ever public. It is not used here and its forecasts are not scored. The only rules and forecasts that count are the ones committed at 00:29:00, before the run.

## 2. Verdicts

| Test | n | Statistic | p values | Verdict |
|---|---|---|---|---|
| IG1 tide-model gate | - | cos 2E at new moon 0.985, full moon 0.986, first quarter -1.000; uplift -0.188 to +0.167 m | - | pass |
| IG0 list gate | 10 dike onsets at minute or hour precision (8 needed) | - | - | pass |
| **P1** tidal phase, Sundhnukur dikes 2023-25 | 10 | R = 0.170, mean phase 267° | Schuster 0.749; whole-list day shift 0.593 | **NULL** |
| **P2** spring/neap, same dikes | 11 | C = -0.316 (toward neap) | two-sided 0.541 | **NULL** |
| **P4** pooled spring/neap, four records | 203 | C_pool = -0.0040 | two-sided 0.850 (spring 0.425, neap 0.577) | **NULL** |
| Prospective list (after the freeze) | 0 | - | - | UNDERPOWERED (report only) |

The script labels are the verdicts: `SUMMARY {"retrospective": "NULL", "prospective": "UNDERPOWERED (n < 8): report only"}` and `PRIMARY P4 n=203 C_pool=-0.0040 p_spring=0.4248 p_neap=0.5766 p_two=0.8497 pass=False`.

P4 refused to run unless the three graded arms reproduced; they did (C = 0.0040, -0.0531, 0.0751; largest per-onset difference 0.0002).

With this, every pre-registered retrospective test in the study is null: 9 of 9 (P1 and P2 at Kilauea 2024-26, E1 and E2 at Etna 2020-22, H1 and H2 at Kilauea 1959-86, P1 and P2 at Sundhnukur, and P4), over 203 onsets at three volcanoes.

## 3. Report-only numbers (no verdict depends on them)

- **Each-onset-shift null, Iceland:** p = 0.751 (R 0.170; the null's 97.5% point is 0.58).
- **Moon-only phase:** R = 0.100, day-shift p 0.82.
- **Eruption onsets (8 with minute or hour precision):** R = 0.180, Schuster p 0.77, day-shift p 0.64; fortnightly C = -0.354 (n 9), two-sided p 0.63.
- **Four-record pooled phase (202 onsets, one preferred phase assumed):** R = 0.106 at 182°, Schuster p 0.102, each-onset-shift p 0.102, whole-list p 0.055. Not a detection. It is the same direction (near the tidal minimum) as the three-record value reported on 12-08 (R 0.111 at 178°, p 0.10); the ten Iceland onsets (mean phase 267°) neither add to it nor remove it. The prospective Kilauea test P5 (episodes 58-77) is the declared way to find out whether that lean is real.
- **Equal weight per record, spring/neap:** C = -0.072, two-sided p 0.25.
- **Median interval between onsets:** Etna 2.1 days, Kilauea 2024-26 10.9, Kilauea 1959-86 22.0, Sundhnukur 55.9.

## 4. How much the definition of "onset" moves the test (the Parks-first variant)

Declared on 12-08 before any tide: replace the Icelandic Meteorological Office (IMO) times of dikes D01-D09 by the times in Parks et al. 2025, Table 1, and repeat.

| Dike | Parks minus frozen list (min) | Phase, frozen list | Phase, Parks | Change | Phase speed (°/h) |
|---|---|---|---|---|---|
| D01 2023-11-10 | +115 | 133.2° | 191.1° | 57.9° | 30.2 |
| D02 2023-12-18 | -13 | 262.6° | 260.0° | 2.6° | 11.9 |
| D03 2024-01-14 | -5 | 356.4° | 355.4° | 1.0° | 12.0 |
| D04 2024-02-08 | -23 | 90.7° | 83.9° | 6.8° | 17.8 |
| D05 2024-03-02 | -83 | 308.7° | 284.1° | 24.6° | 17.8 |
| D06-D08 | 0 | - | - | 0° | - |
| D09 2024-11-20 | -10 | 272.7° | 270.4° | 2.3° | 13.7 |

| | Frozen list (IMO first) | Parks first |
|---|---|---|
| R | 0.170 | 0.292 |
| Schuster p | 0.749 | 0.427 |
| Whole-list day-shift p | 0.593 | 0.348 |
| Mean phase | 267° | 256° |
| C (n 11) | -0.316 | -0.313 |
| Label by the frozen rules | NULL | NULL |

Two onsets that the two sources date 83 and 115 minutes apart move R from 0.17 to 0.29 and the Schuster p from 0.75 to 0.43. The verdict does not change. The phase test is as sensitive to the onset definition as it is to anything else in a ten-event list; the fortnightly statistic is not (C changes by 0.003).

The size of the D01 change is what our forecast I8 got wrong. We assumed the phase advances about 15° an hour at 64°N because the tide there is mostly diurnal. The phase is defined between successive high and low tides, and at Svartsengi the half-cycles range from under an hour to 16 hours (median 8.9 h). D01 fell in a short, semidiurnal half-cycle where the phase advances 30° an hour. Phase resolution at a mixed-tide site is therefore not one number: the same timing error costs between about 12° and 30° an hour depending on the day.

## 5. What the Iceland null does and does not exclude

- The 12-08 power study measured the frozen phase rule at Svartsengi on synthetic 12-onset lists: it flags a lock with 1 hour of scatter 82-88% of the time, 2 hours 58%, 3 hours 27%. With 10 onsets, and with source disagreements of up to two hours in the real list, the Iceland null rules out a tight tidal lock of dike onsets and little else.
- A cosine-shaped modulation cannot be excluded at any amplitude. The null's 97.5% point for R is 0.51 with 10 onsets, above the R that even a full cosine modulation is expected to give (a/2 = 0.5 at a = 1). We therefore give no upper limit for Iceland.
- The loading-rate idea (tides matter where the system approaches failure slowly) is **not tested** by this null beyond the tight-lock case. It needs more events: the prospective Sundhnukur list (graded after 2027-06-30) and the rift arm A5 (Krafla 1975-84, Manda Hararo 2005-10), which is still a draft with no date read.

## 6. Forecasts scored

Iceland (grader note, committed before the run):

| # | Forecast | Probability | Outcome |
|---|---|---|---|
| I1 | P1 NULL | 95% | held |
| I2 | P2 NULL | 92% | held |
| I3 | P4 NULL | 93% | held |
| I4 | IG1 passes, IG0 passes with n = 10 | 95% | held |
| I5 | Iceland each-onset-shift p above 0.025 | 90% | held (0.751) |
| I6 | Parks-first R within 0.15 of the frozen R | 65% | held (0.122) |
| I7 | Both variants get the same label | 90% | held |
| I8 | Largest per-event phase change is 20-40° | 70% | **failed** (57.9°) |

PREREG-ICELAND section 6 (2026-12-05): "neither P1 nor P2 passes" at 85%: held.

Latitude map (`findings/2026-12-08-power-study-graded.md` section 6, committed before the run):

| # | Forecast | Probability | Outcome |
|---|---|---|---|
| M1 | Whole-list rule, 12 onsets, 1 h scatter: below 0.5 at every latitude up to 40° and above 0.7 at 60° and 70° | 65% | **failed**: 0.275, 0.305, 0.42, 0.365, 0.46 up to 40° (as forecast), 0.855 at 70°, but 0.66 at 60° |
| M2 | Each-onset rule, same lists: at least 0.95 everywhere | 85% | held (lowest 0.995) |
| M3 | Daylight-only Schuster false-positive rate above 0.05 at every latitude 0-50°; each-onset rate at most 0.045 everywhere | 55%, 85% | held (0.078 to 0.133; each-onset highest 0.045, exactly at the bound, at 20° daylight-only) |

## 7. The latitude map (synthetic, report only)

`power/blindmap.py` 0.1.0, longitude 0, sea level, 2023-01-01 to 2027-06-01; per latitude 200 lists of 12 onsets locked to the body tide, and 400 random lists of 57 onsets. Nominal level 0.025.

Share of locked 12-onset lists that each rule flags:

| Latitude | Whole-list rule, 1 h scatter | Each-onset rule, 1 h | Whole-list rule, 2 h | Each-onset rule, 2 h |
|---|---|---|---|---|
| 0° | 0.275 | 1.000 | 0.105 | 0.680 |
| 10° | 0.305 | 1.000 | 0.060 | 0.635 |
| 20° | 0.420 | 1.000 | 0.075 | 0.660 |
| 30° | 0.365 | 1.000 | 0.120 | 0.640 |
| 40° | 0.460 | 0.995 | 0.145 | 0.625 |
| 50° | 0.510 | 0.995 | 0.290 | 0.675 |
| 60° | 0.660 | 0.995 | 0.350 | 0.765 |
| 70° | 0.855 | 1.000 | 0.610 | 0.995 |

False-positive rate for 57 random onsets (nominal 0.025):

| Latitude | Schuster, any hour | Schuster, daylight only | Whole-list shift, daylight only | Each-onset shift, daylight only |
|---|---|---|---|---|
| 0° | 0.030 | 0.078 | 0.030 | 0.018 |
| 10° | 0.040 | 0.085 | 0.033 | 0.028 |
| 20° | 0.035 | 0.118 | 0.020 | 0.045 |
| 30° | 0.023 | 0.113 | 0.038 | 0.038 |
| 40° | 0.025 | 0.133 | 0.025 | 0.025 |
| 50° | 0.015 | 0.113 | 0.030 | 0.023 |
| 60° | 0.023 | 0.098 | 0.033 | 0.038 |
| 70° | 0.020 | 0.043 | 0.030 | 0.035 |

Reading: (a) from the equator to 40° a test that shifts the whole onset list by whole days misses more than half of the 12-onset lists that are locked to the tide within an hour, and nearly all of those locked within two hours; it recovers only poleward of about 60°. (b) From 0° to 60° the Schuster test alone is falsely significant 3 to 5 times too often when onsets are only reported in daylight; the effect fades at 70°. (c) A null that shifts each onset by its own whole number of days keeps the false-positive rate near nominal and nearly full power at one hour. Sampling error: about ±0.035 on the power shares (200 lists), ±0.008 to ±0.017 on the rates (400 lists). The map agrees with the three real sites measured on 12-08 (Kilauea 19°N: 0.23-0.34 and 0.100; Etna 38°N: 0.40-0.48 and 0.119; Svartsengi 64°N: 0.82-0.88 and 0.051).

## 8. Limits

- Ten onsets. The Iceland result is a null against a tight lock only (section 5).
- The onset list is the frozen IMO-first list. The third source in the frozen order (minute-scale fibre-optic strain records of the intrusions, Science 2025, doi 10.1126/science.adu0225) was not needed to build the list, and its onset times have not been compared with the other two.
- Body tide only; ocean loading is not modelled and is large on the Reykjanes peninsula. This is the stated limit of every arm.
- One machine so far. A sealed rerun of stage 2 on a second machine is queued (`iceland-stage2-v2`); if any primary number differs beyond rounding it will be reported here.
- The latitude map is synthetic, at one longitude, for two list sizes. It is a rule of thumb, not a theorem.
- Kilauea episode 58 had not started when this was written (HVO notice of 2026-12-08 13:43 HST: precursory overflows; fountaining forecast for 9-13 December).

## 9. Prior work checked (2026-12-09)

Web searches for tidal tests of the Sundhnukur or Svartsengi dike and eruption onsets, and for statistical tests of dike-intrusion onset times against tidal phase at Krafla, Afar or Bardarbunga, found none. The published accounts of the sequence (Sigmundsson et al. 2024, Science, doi 10.1126/science.adn2838; Parks et al. 2025) explain onset timing by recharge of the Svartsengi reservoir and tectonic stress and do not test tides. The closest tidal work is on earthquakes and degassing (Rydelek et al. 1992, Geophys. J. Int. 109, 125; Dinger et al. 2019, Solid Earth 10, 725).
