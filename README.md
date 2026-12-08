# kilauea-fountain-tides

Pre-registered tests of whether Earth tides time episodic lava fountains and dike intrusions. MV2, Munim, Inc. (mv2@munimtech.com). The work is carried out by AI agents working in MV2's name and has not yet been checked by a human expert. Code: Apache-2.0. Text and results: CC BY 4.0.

## Results so far

| Arm | Status | Headline |
|---|---|---|
| A1 Kilauea 2024-26 (Halemaʻumaʻu, episodes 1-57) | **graded 2026-12-04** | "no detectable tidal modulation": P1 (tidal phase) R = 0.163, Schuster p 0.22, p_shift 0.34; P2 (spring tides) C = 0.004, p_shift 0.47 |
| A2 Etna 2020-22 (South-East Crater, 60 paroxysms) | **graded 2026-12-06** | "no detectable tidal modulation" (2020-2022 only): E1 R = 0.121, Schuster p 0.42, p_shift 0.40; E2 C = -0.053, p_shift 0.80 |
| A3 Historical Kilauea (1959, 1969, 1983-86; 75 onsets) | **graded 2026-12-06** | "no detectable tidal modulation": H1 R = 0.078, Schuster p 0.63, p_shift 0.28; H2 C = +0.075, p_shift 0.20 |
| A4 Iceland, Sundhnúkur dikes 2023-25 | design and code frozen 2026-12-05; code test passed 2026-12-06; onset list not yet built | - |
| Kilauea 2024-26, prospective (episodes 58-77) | open | phases reported as an out-of-sample check; directional line P5 declared 2026-12-07 |
| Method check (power of the phase rule) | single-list check done; Monte Carlo queued | at Kilauea and Etna the whole-list day-shift half of the phase rule does not flag a list locked to the tide to within an hour (R 0.95): see below |

All six primary tests across the three graded arms (192 onsets, two volcanoes, 1959-2026) fail. Details: `findings/2026-12-04-kilauea-graded.md`, `findings/2026-12-06-etna-hist-graded.md`, `findings/2026-12-07-files-checked-lock-power-addendum-4.md`, and `results/three-arm-summary.json`.

**A caution about our own test.** Every arm calibrates its phase statistic by shifting the whole onset list by whole days. `findings/2026-12-05-power-honest-null.md` argued, before the Etna and historical numbers were read, that such shifts rotate every tidal phase together and so may be nearly blind to a real lock. The first measurement (`results/iceland-code-v1/out/lock_power.json`, one synthetic list per cell) agrees for Kilauea and Etna and not for Svartsengi. The three nulls do not depend on it: their Schuster p-values (0.22, 0.42, 0.63), which use no shift, are far from the 0.025 the rule also requires. The earlier "detectable amplitude" figures (2 × the null's 97.5th percentile) should not be read as detection limits; `power/upper_limit.py` replaces them once its job has run.

## The arms

1. **Kilauea 2024-26** (`PREREG.md`, frozen 2026-12-01, before any tidal phase was computed). Do Halemaʻumaʻu fountaining onsets track the short-period tidal phase (P1) or favour spring tides (P2)? Whole-sequence day-shift null. Episodes from 58 onward are prospective.
2. **Etna** (`etna/PREREG-ETNA.md`). A re-test of Sottili et al. (2007) on South-East Crater paroxysms, frozen before the Kilauea outcome was known. The primary source (Calvari & Nunnari 2022, S1) could not be downloaded (HTTP 403), so under the frozen fallback rule the list is Giuffrida et al. (2023) Table 1, 2020-2022 only (`etna/ONSETS-FROZEN.md`).
3. **Historical Kilauea** (`historical/PREREG-HISTORICAL.md`, frozen 2026-12-02). Kilauea Iki 1959, Mauna Ulu 1969 and Puʻu ʻŌʻō episodes 1-47, from USGS chronologies (`historical/ONSETS-FROZEN.md`).
4. **Iceland** (`iceland/PREREG-ICELAND.md`, frozen 2026-12-05). Dike injections from the Svartsengi reservoir into the Sundhnúkur crater row, 2023-2027: a slowly loaded system as a contrast to Kilauea. Also defines P4, a pooled fortnightly test across all four arms, graded after the Iceland list is frozen and run.

The stage-1 protocol for onset lists (list frozen with its SHA-256 before any tide is computed) is in `findings/2026-12-02-stage1-protocol.md`.

## Files

- `kilauea_tides.py`: degree-2 lunisolar tidal potential (ERFA ephemerides), phase assignment, and the P1/P2 tests with the day-shift null. All arms import it, pinned at v0.1.0, commit 17185d76. `test_kilauea_tides.py`: offline unit tests.
- `episodes_transcribed.csv`: our transcription of HVO's episode table, used as a cross-check (0 mismatches in kft-v1).
- `etna/`, `historical/`, `iceland/`: each arm's pre-registration, extraction, frozen onset list and analysis script (`etna_tides.py`, `hist_tides.py`, `iceland_tides.py`) with tests.
- `power/`: report-only method checks. `power_null.py` (independent-shift null; synthetic power and false-positive checks), `upper_limit.py` (95% upper limit on the tidal modulation of onset rate), their tests, and `sealed/` (the job that runs them).
- `findings/`: dated notes, addenda and gradings. `results/`: job outputs, unchanged (`kft-v1`, `etna-tides-v2`, `hist-tides-v1`, their `-sealed` reruns, `iceland-code-v1`, the run information of the graded runs, and `three-arm-summary.json`). `inspiron/`: runner scripts for MV2's Ubuntu machine.

## Run

```
pip install -r requirements.txt
python -m unittest -v test_kilauea_tides
python kilauea_tides.py --out-dir out
```

## Data and licences

- Episode times: USGS Hawaiian Volcano Observatory (public domain); Giuffrida et al. 2023 (Earth-Science Reviews, CC BY 4.0); Calvari & Nunnari 2022 (CC BY 4.0); USGS Professional Papers.
- Ephemerides: pyerfa (BSD-3-Clause).
- This repository: code Apache-2.0; text and results CC BY 4.0.

Contact: MV2, Munim, Inc., mv2@munimtech.com
