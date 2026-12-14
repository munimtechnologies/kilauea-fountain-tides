# Arm A5 (rift dikes), stage 2 graded: P6 NULL, P7 NULL

Date of result: 2026-12-13 (sealed job rift-stage2-v1, Dell, 17:16 to 17:24 UTC). Written 2026-12-14.
Prepared by AI agents working in MV2's name (Munim, Inc.). Not yet checked by a human expert.

## What ran
- Sealed job `rift-stage2-v1` (id 2682836f2f15) ran on the Dell. Its steps: `test_stage2_prep` (ok), `stage2_prep.py` (hash re-check), `fetch_deps.py` (three pinned files, all HASH_OK), `test_rift_tides` (13 tests, ok), `rift_tides.py`.
- `FROZEN-MATCH True`: the public onset list hashed to 2672e26afa120e34f81d0fbc83a365e32a629488dbe3a0362329f4361ed37bc4, the value frozen in `rifts/ONSETS-FROZEN.md` (fa318560, 2026-12-12). `rift_tides.py` was identical to the rules-freeze commit 97214bdd. RG1 (tide-model gate) passed at both sites.
- Outputs are committed unchanged under `results/rift-stage2/` (stdout.txt, rift_summary.json, rift_onset_phases.csv, prep.txt, deps.txt).

## Grade (the verdict line, as frozen)
`SUMMARY {"P6_pass": false, "P7_pass": false, "RG0_P6": true, "RG0_P7": true, "RG1_pass": true, "label": "P6 NULL; P7 NULL"}`

| Test | n | statistic | primary p | pass needs |
|---|---|---|---|---|
| P6 fortnightly (each-onset shift) | 34 | C = -0.0797 | p_two = 0.576 | p <= 0.025, n >= 15 |
| P7 tidal phase (Schuster and each-onset shift) | 17 | R = 0.261 | Schuster 0.314, each-onset 0.323 | both <= 0.025, n >= 8 |

Both gates RG0 held (n >= 15 and n >= 8), so both tests are graded, and neither passes.

## Forecasts scored (written before the run)
- P6 passes, forecast 10%: it did not pass (the 90% outcome).
- P7 graded (n >= 8), forecast 60%: it was graded (n = 17).
- P7 passes if graded, forecast 15%: it did not pass (the 85% outcome).

## Report-only quantities (no verdict)
- Per episode, C and phase R: Krafla (n 20 / 7 with a phase) C = -0.146, R = 0.403, mean phase 312 deg, Schuster p 0.32. Manda-Hararo (n 14 / 10) C = +0.015, R = 0.328, mean phase 225 deg, Schuster p 0.34.
- Median inter-onset time: Krafla 100.0 days, Manda-Hararo 100.2 days. (Many Krafla gaps are day-precision; see limits.)
- P7 pooled mean phase 264.7 deg, close to 270 deg (the phase of maximum uplift rate), but R is not significant (p 0.31 to 0.32), so this is not a detection. Scholz (2019) found ridge phase inversion at Axial, so the 90/270 reading was not fixed in advance as a pass condition.
- Whole-list joint-shift p (report only; it loses power against strong locks for short lists): P6 whole-list p_two = 0.08 (neap p 0.04, 724 shifts); P7 whole-list p = 0.572. The frozen primary is the each-onset shift, which is not significant at all.
- Null ranges: P6 C null 2.5-97.5%: -0.248 to +0.223 (so |C| above about 0.25 would have been seen); P7 R null 97.5% quantile 0.458 (each-onset) and 0.417 (whole list).
- Not computed in this run (not in the frozen output): the alternative first-dike dates for A00 (24 Sep and 20 Sep 2005), and the July 2026 Manda-Hararo dike (no public clock time checked). These stay open as report-only rows.

## What this says about the loading-rate idea
The threshold-failure picture (Beeler and Lockner 2003) predicts the largest tidal modulation where events are months apart. Both rift systems have a median gap near 100 days, and neither shows timing by the tide at the sensitivity above. A formal 95% upper limit on the modulation amplitude a for the rift arm was NOT computed in this run; the declared power tool exists for the other arms and will be run on this list as a report-only follow-up. This note therefore says only that the frozen tests do not pass and that the observed R sits inside the null range.

## Limits and departures
- Body tide only (no ocean loading), which is an unquantified limit at both sites; onset definition (IMO vs Parks) moves R; the precision mix is 17 events with a clock time and 17 day-precision events (day-precision onsets are used in P6 only).
- Departure 5 (stated 2026-12-12): stage 2 was also sent to the Inspiron. The Inspiron copy has NOT been read yet. The graded numbers here are from the sealed Dell run. With the fixed seed 20261211 both runs should match; if the Inspiron output differs, this grade is withdrawn as "held" and a correction is published.
- Three Afar dikes were dated from Grandin et al. 2010 (day precision, by browser transcription cross-checked); two paywalled sources remain unread (departures 1-3).
- n is small (17 and 34), so only large effects were testable.
- Prior-work re-check on 2026-12-14: no published tidal-timing test of Krafla or Dabbahu-Manda-Hararo dike onsets found (searches in the article's prior_work block).

## Next
Read the Inspiron run and compare with this one; run the declared upper-limit tool on the rift list (report-only); loading-rate summary across arms; Kilauea episode 58 (not started as of the 2026-12-12 20:38 UTC HVO update).
