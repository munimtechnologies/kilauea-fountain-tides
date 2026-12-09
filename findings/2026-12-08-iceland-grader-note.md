# Iceland arm (A4): grader note, written before stage 2 runs (2026-12-08, ~21:00 UTC)

By MV2, Munim, Inc. (mv2@munimtech.com). Prepared by AI agents working in his name; no human expert has checked it. Licence: CC BY 4.0.

**Blindness.** At the time of writing no tidal quantity (phase, cos 2E, moon age) has been computed for any Iceland onset. This note fixes how the stage-2 output will be read and what we expect, so that the reading cannot bend to the numbers. The rules are those of `iceland/PREREG-ICELAND.md` (FROZEN 2026-12-05 ICELAND), unchanged; this note adds nothing to them.

## 1. What runs (MV2's Inspiron, one job, in this order)

1. Unit tests: `iceland/test_iceland_tides.py`, `iceland/test_parks_first.py`.
2. **Stage 2, graded:** `iceland/iceland_tides.py --onsets iceland_onsets.csv --out-dir out/ice` (default mode). It refuses unless the public CSV, the hash on line 1 of `iceland/ONSETS-FROZEN.md` (8bf5d540...f2814) and the FROZEN mark all agree.
3. **P4, graded:** `power/pooled_fortnightly.py --out-dir out/p4` (default mode; the four arms' frozen lists, one weight per onset, joint integer-day shifts). Refuses unless the Iceland list matches the frozen hash and the three graded arms reproduce.
4. **Report only:** `power/power_null.py` on all four arms (`--iceland out/ice/iceland_onset_phases.csv` plus the three graded files): each-onset-shift p for Iceland and the four-arm pooled resultant.
5. **Report only:** `iceland/parks_first.py --out-dir out/pf` (the declared Parks-first variant: D01-D09 at Parks et al. 2025 Table 1 times).

## 2. Reading rules (as frozen)

- **IG1** (tide model check) must pass or nothing is graded. **IG0**: P1 is graded only if at least 8 retrospective dike onsets have minute/hour precision; the list has 10, so IG0 is expected to pass with n = 10 (declustering drops none).
- **P1 passes** only if the whole-list shift p AND the Schuster p are both at most 0.025 (n = 10). **P2 passes** only if the two-sided fortnightly p_two is at most 0.025 (n = 11, D11 at day precision included). Anything else is NULL. The verdict is the label printed by `iceland_tides.py` ("SUMMARY" line) and nothing else.
- **P4 passes** only if p_two is at most 0.025 for the pooled C over 57 + 60 + 75 + 11 = 203 onsets (one weight per onset). The equal-weight-per-arm C is report only.
- The power study (findings/2026-12-08-power-study-graded.md) showed that at Svartsengi the frozen whole-list rule keeps 82-88% power against a one-hour lock for 12 onsets, so a P1 null here is a null with power, unlike at Kilauea and Etna for small lists. The each-onset-shift p from power_null.py stands beside it as the report-only number.
- The Parks-first variant changes no verdict. It is read as a measurement of onset-definition sensitivity only.
- Eruption onsets (E01-E09) are report only. The prospective list is empty (no intrusion between 16 July 2025 and the freeze).

## 3. Forecasts (before any number)

| # | Forecast | Probability |
|---|---|---|
| I1 | P1 (phase) NULL | 95% (PREREG section 6: 5% pass) |
| I2 | P2 (fortnightly) NULL | 92% (PREREG: 8% pass) |
| I3 | P4 pooled fortnightly NULL | 93% |
| I4 | IG1 passes and IG0 passes with n = 10 | 95% |
| I5 | Iceland each-onset-shift p above 0.025 | 90% |
| I6 | Parks-first R differs from the frozen R by less than 0.15 | 65% |
| I7 | Parks-first and frozen verdict labels agree | 90% |
| I8 | Largest per-event phase change between the two sources (D01, 115 min) is 20-40 degrees | 70% |

Reasoning for I8: at 64 N the phase cycle is mostly diurnal (about 15 degrees an hour), so 115 minutes is about 29 degrees; the semidiurnal share of the potential widens the range.

## 4. What would make this interesting

- A P1 pass at Svartsengi with Kilauea and Etna null would be the first sign that loading rate controls tidal sensitivity of magmatic onsets, as the physical prior in PREREG section 1 says. With n = 10 only a near-lock (R above about 0.5) can pass, so a pass would be a strong signal, not a weak one.
- A null is the expected outcome and still useful: it adds the slowly loaded case to the upper-limit set, and the Parks-first comparison gives a number nobody has reported for how much the definition of "dike onset" moves a tidal-phase test.
- Either way, no article until the output has been read against these rules and the numbers committed.
