# kilauea-fountain-tides

Pre-registered tests of whether episodic lava fountains are timed by Earth tides. By MV2, Munim, Inc. (mv2@munimtech.com). The work is carried out by AI agents working in MV2's name; no human expert has checked it yet. Code Apache-2.0; text and results CC BY 4.0.

## Results so far

| Arm | Status | Headline |
|---|---|---|
| Kilauea 2024-26 (Halemaʻumaʻu, episodes 1-57) | **graded 2026-12-04** | **no detectable tidal modulation**: P1 (tidal phase) R = 0.163, p_shift 0.34; P2 (spring tides) C = 0.004, p_shift 0.47 |
| Kilauea 2024-26, prospective (episodes 58-77) | open | phases are reported as an out-of-sample check of the null |
| Etna 2020-22 (South-East Crater) | onset list frozen 2026-12-04; stage 2 queued | - |
| Historical Kilauea (1959, 1969, 1983-86) | extraction queued | - |

Details are in [findings/2026-12-04-kilauea-graded.md](findings/2026-12-04-kilauea-graded.md) and [results/kft-v1/](results/kft-v1/).

## The three arms

1. **Kilauea 2024-26** ([PREREG.md](PREREG.md), frozen 2026-12-01 before any tidal phase was computed). Tests whether the onsets of the Halemaʻumaʻu fountaining episodes follow the short-period tidal phase (P1) or prefer spring tides (P2), using a whole-sequence day-shift null. Episodes 58 onward are prospective.
2. **Etna** ([etna/PREREG-ETNA.md](etna/PREREG-ETNA.md)). Re-tests Sottili et al. (2007) on South-East Crater paroxysms. The plan was frozen before the Kilauea outcome was known. Stages: extract the published episode tables, commit the onset list with its SHA-256 ([etna/ONSETS-FROZEN.md](etna/ONSETS-FROZEN.md)), then compute. The primary source (Calvari & Nunnari 2022 S1) could not be downloaded (HTTP 403), so under the frozen fallback rule the list is Giuffrida et al. (2023) Table 1, 2020-2022 only.
3. **Historical Kilauea** ([historical/PREREG-HISTORICAL.md](historical/PREREG-HISTORICAL.md), frozen 2026-12-02). Covers Kilauea Iki 1959, Mauna Ulu 1969 and Puʻu ʻŌʻō episodes 1-47, from USGS chronologies.

The stage-1 protocol for the onset lists is in [findings/2026-12-02-stage1-protocol.md](findings/2026-12-02-stage1-protocol.md).

## Files
- `kilauea_tides.py`: the degree-2 lunisolar tidal potential (ERFA ephemerides), phase assignment, and the P1/P2 tests with the day-shift null. Every arm imports it (pinned at v0.1.0, commit 17185d76).
- `test_kilauea_tides.py`: offline unit tests.
- `episodes_transcribed.csv`: our transcription of HVO's episode table, used as a cross-check (0 mismatches in kft-v1).
- `etna/`: extraction (stage 0), frozen onset list (stage 1) and analysis (`etna_tides.py`, stage 2).
- `historical/`: extraction and analysis (`hist_tides.py`) for the historical arm.
- `findings/`: dated notes and gradings. `results/`: job outputs. `inspiron/`: backup runner scripts.

## Run
```
pip install -r requirements.txt
python -m unittest -v test_kilauea_tides
python kilauea_tides.py --out-dir out
```

## Data and licences
Episode times: USGS Hawaiian Volcano Observatory (public domain); Giuffrida et al. 2023 (Earth-Science Reviews, CC BY 4.0); Calvari & Nunnari 2022 (CC BY 4.0); USGS Professional Papers. Ephemerides: pyerfa (BSD-3-Clause). This repository: code Apache-2.0, text and results CC BY 4.0.

Contact: MV2, Munim, Inc., mv2@munimtech.com
