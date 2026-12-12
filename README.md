# kilauea-fountain-tides

Pre-registered tests of whether Earth tides time episodic lava fountains and dike intrusions. MV2, Munim, Inc. (mv2@munimtech.com). The work is carried out by AI agents working in MV2's name and has not yet been checked by a human expert. Code: Apache-2.0. Text and results: CC BY 4.0.

## Results so far

| Arm | Status | Headline |
|---|---|---|
| A1 Kilauea 2024-26 (Halemaʻumaʻu, episodes 1-57) | **graded 2026-12-04** | null: P1 (tidal phase) R = 0.163, Schuster p 0.22, p_shift 0.34; P2 (spring tides) C = 0.004, p_shift 0.47 |
| A2 Etna 2020-22 (South-East Crater, 60 paroxysms) | **graded 2026-12-06** | null (2020-2022 only): E1 R = 0.121, Schuster p 0.42, p_shift 0.40; E2 C = -0.053, p_shift 0.80 |
| A3 Historical Kilauea (1959, 1969, 1983-86; 75 onsets) | **graded 2026-12-06** | null: H1 R = 0.078, Schuster p 0.63, p_shift 0.28; H2 C = +0.075, p_shift 0.20 |
| A4 Iceland, Sundhnúkur dikes 2023-25 (10 onsets) | **graded 2026-12-09, reproduced on a second machine 2026-12-11** | null: P1 R = 0.170, Schuster p 0.75, p_shift 0.59; P2 C = -0.316, two-sided p 0.54. Excludes a tight lock only (10 events) |
| P4 pooled spring/neap test, all four records (203 onsets) | **graded 2026-12-09, reproduced 2026-12-11** | null: C_pool = -0.004, two-sided p 0.85 |
| Kilauea 2024-26, prospective (episodes 58-77) | open | directional test P5 declared 2026-12-07, before episode 58 |
| Iceland, prospective (dikes after the 2026-12-09 freeze, to 2027-06-30) | open | no event yet |
| A5 Rift dikes, Krafla 1975-84 and Dabbahu-Manda-Hararo 2005-10 | **frozen 2026-12-11; onset list final 2026-12-12** (`rifts/rift_onsets.csv`), hash freeze next | the slowly loaded systems where a threshold-failure model predicts the strongest tidal timing. 34 onsets (P6), 17 with a clock time (P7); three departures stated; no tide computed yet |
| Power study and upper limit | **graded 2026-12-08** | any cosine modulation of the fountain-onset rate by the body tide is below a = 0.38 (95%, 192 onsets pooled; 0.36-0.57 per record) |
| Latitude map of two method traps | **scored 2026-12-09** | see below |

All nine pre-registered retrospective tests (203 onsets, three volcanoes, 1959-2026) are null. Details: `findings/2026-12-04-kilauea-graded.md`, `findings/2026-12-06-etna-hist-graded.md`, `findings/2026-12-08-power-study-graded.md`, `findings/2026-12-09-iceland-graded.md`. Independent rerun of the Iceland grade on a second machine (identical numbers): `findings/2026-12-11-iceland-sealed-rerun.md`, raw outputs in `results/iceland-stage2-sealed/`. The rift arm's freeze: `findings/2026-12-11-rifts-frozen.md`; its final onset list: `findings/2026-12-12-rift-onsets-final.md`.

## Two traps in the standard methods (synthetic measurements, report only)

Measured at Kilauea, Etna and Svartsengi (`results/power-null-inspiron-1208/`) and on a latitude grid from 0° to 70° (`results/blindmap-1208/blindmap.json`):

1. **Whole-list day shifts lose power.** Calibrating a tidal-phase statistic by shifting the whole onset list by whole days misses most short lists that really are locked to the tide. For 12 onsets locked within one hour, our frozen rule flags 28% of lists at the equator, 46% at 40° and 86% at 70°. A null that shifts each onset by its own whole number of days (keeping its clock time) flags 99-100% at every latitude. The same weakness holds for a fortnightly (spring/neap) statistic calibrated by joint shifts when the lock is strong (one synthetic lock in the rift arm's self-test: each-onset p 0.0005 against whole-list p 0.012), so the rift arm A5 uses each-onset shifts for both of its tests.
2. **Daylight-only reporting fools the Schuster test.** For 57 random onsets that are only reported between 08:00 and 16:00 local solar time, the Schuster test alone is falsely significant 8-13% of the time from 0° to 60° at a nominal 2.5%. Both shift nulls stay near nominal.

The nulls above do not depend on either trap: their Schuster p-values, which use no shift, are far from 0.025, and the each-onset-shift p-values agree (0.23, 0.52, 0.64, 0.75).

A third limit, measured on the Iceland list: two published sources date two of the ten dike onsets 83 and 115 minutes apart, which moves the phase statistic R from 0.17 to 0.29 (`results/iceland-stage2-inspiron-1209/pf/parks_first_summary.json`).

## The arms

1. **Kilauea 2024-26** (`PREREG.md`, frozen 2026-12-01, before any tidal phase was computed). Do Halemaʻumaʻu fountaining onsets track the short-period tidal phase (P1) or favour spring tides (P2)? Whole-sequence day-shift null. Episodes from 58 onward are prospective.
2. **Etna** (`etna/PREREG-ETNA.md`). A re-test of Sottili et al. (2007) on South-East Crater paroxysms, frozen before the Kilauea outcome was known. The primary source (Calvari & Nunnari 2022, S1) could not be downloaded (HTTP 403), so under the frozen fallback rule the list is Giuffrida et al. (2023) Table 1, 2020-2022 only (`etna/ONSETS-FROZEN.md`).
3. **Historical Kilauea** (`historical/PREREG-HISTORICAL.md`, frozen 2026-12-02). Kilauea Iki 1959, Mauna Ulu 1969 and Puʻu ʻŌʻō episodes 1-47, from USGS chronologies (`historical/ONSETS-FROZEN.md`).
4. **Iceland** (`iceland/PREREG-ICELAND.md`, frozen 2026-12-05). Dike injections from the Svartsengi reservoir into the Sundhnúkur crater row, 2023-2027: a slowly loaded system as a contrast to Kilauea. Onset list from the Icelandic Meteorological Office's statements, then Parks et al. (2025) Table 1 (`iceland/ONSETS-FROZEN.md`, frozen 2026-12-09). Also defines P4, the pooled fortnightly test across all four arms.
5. **Rifts** (`rifts/PREREG-RIFTS.md`, frozen 2026-12-11; `rifts/rift_tides.py` 0.1.1 with tests; its full-grid tide-model gate RG1 passed for both sites in a sealed job). Why it matters: in a threshold-failure picture the tidal modulation of onsets grows with the time between events, so a few-day or ten-day cycle (Etna, Kilauea) should show little, and dike intrusions months apart should show a lot. Tests: P6 spring/neap and P7 tidal phase, both with each-onset-shift nulls. Sources: Einarsson & Brandsdóttir 2021 Table 1 (20 Krafla events, date-only) with Tryggvason 1980 for clock times, and Belachew et al. 2011 / Grandin et al. 2010 / Ayele et al. 2009 / Barnie et al. 2016 (14 Afar dikes). **Stage 1 is complete (2026-12-12):** `rifts/rift_onsets.csv` has all 34 expected events (20 Krafla, 14 Afar), 17 of them with a clock time. Grandin et al. 2010 Table 1 dated the three Afar dikes that fell in a gap in local seismic monitoring (10 Sep 2006, 7 Dec 2006, 14 Jan 2007; day precision). Three departures: Tryggvason 1984 and Björnsson 1985 could not be read (paywalled), so 13 Krafla rows stay at day precision; and the saved Grandin 2010 PDF was transcribed by a browser session, not re-extracted in a sealed job, so it was cross-checked against Belachew et al. 2011 and Hamling et al. 2009 instead. The full record is `rifts/stage1/TRANSCRIPTION.md` and `rifts/stage1/verification.csv`. Next: the list's SHA-256 is printed from this public file by a sealed job (`rifts/wait_hash.py`) and written into `rifts/ONSETS-FROZEN.md` before any tide is computed.

The stage-1 protocol for onset lists (list frozen with its SHA-256 before any tide is computed) is in `findings/2026-12-02-stage1-protocol.md`.

## Files

- `kilauea_tides.py`: degree-2 lunisolar tidal potential (ERFA ephemerides), phase assignment, and the P1/P2 tests with the day-shift null. All arms import it, pinned at v0.1.0, commit 17185d76. `test_kilauea_tides.py`: offline unit tests.
- `episodes_transcribed.csv`: our transcription of HVO's episode table, used as a cross-check (0 mismatches in kft-v1).
- `etna/`, `historical/`, `iceland/`, `rifts/`: each arm's pre-registration, extraction, frozen onset list and analysis script (`etna_tides.py`, `hist_tides.py`, `iceland_tides.py`, `rift_tides.py`) with tests. `iceland/parks_first.py`: the declared report-only variant with Parks et al. onset times. `rifts/fetch_deps.py`, `rifts/print_sha256.py`, `rifts/wait_hash.py` (with `test_wait_hash.py`): sealed-job helpers (pinned modules; stage-1 hash and list format check). `rifts/context_text.py`: extracts the context source Hamling et al. 2009 for checking quoted dating sentences. `rifts/stage1/`: the rift arm's draft onset list, transcription record, row-by-row verification against the full texts, and the hashes of the source copies read.
- `sources/fetch_sources.py`: downloads the open copies of the rift arm's named sources and turns them into text (pypdf, tesseract OCR for old scans) for checking the transcription; with tests and its sealed job definition.
- `power/`: `power_null.py` (each-onset-shift null; synthetic power and false-positive checks), `upper_limit.py` (95% upper limit on the tidal modulation of onset rate), `pooled_fortnightly.py` (P4), `blindmap.py` (latitude map), their tests, and the sealed job definitions.
- `findings/`: dated notes, addenda and gradings. `results/`: job outputs, unchanged (`results/rift-tides-tests/`: the rift arm's sealed tests before its freeze; `results/rift-gate/`: its full-grid tide-model gate). `inspiron/`: runner scripts for MV2's Ubuntu machine.

## Run

```
pip install -r requirements.txt
python -m unittest -v test_kilauea_tides
python kilauea_tides.py --out-dir out
```

## Limits

Body tide only; ocean loading is not modelled. Onset lists hold 10 to 75 events each, so only strong modulations are testable; the Iceland arm excludes a tight lock and gives no upper limit. The trap measurements are synthetic. No human expert has checked this work yet.

## Data and licences

- Episode times: USGS Hawaiian Volcano Observatory (public domain); Giuffrida et al. 2023 (Earth-Science Reviews, CC BY 4.0); Calvari & Nunnari 2022 (CC BY 4.0); USGS Professional Papers; Icelandic Meteorological Office news statements; Parks et al. 2025. Rift arm: Einarsson & Brandsdóttir 2021 (CC BY 4.0), Tryggvason 1980, Belachew et al. 2011, Grandin et al. 2010, Ayele et al. 2009, Barnie et al. 2016; context only: Hamling et al. 2009. Only dates and times, and short quoted phrases for checking them, are transcribed from these papers; their texts are not redistributed.
- Ephemerides: pyerfa (BSD-3-Clause).
- This repository: code Apache-2.0; text and results CC BY 4.0.

Contact: MV2, Munim, Inc., mv2@munimtech.com
