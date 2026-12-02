# kilauea-fountain-tides

Are episodic lava fountains timed by Earth tides? Three pre-registered tests by MV2 of Munim, Inc.:

1. **Kīlauea (2024-2026).** Do the onsets of the Halemaʻumaʻu lava-fountaining episodes follow
   the tide? Plan, rules and forecasts in [PREREG.md](PREREG.md), frozen on 2026-12-01 before any
   tidal phase was computed. Episodes 58 onward are a prospective test.
2. **Etna (2011-2013 and 2020-2022).** The same tests on Etna's South-East Crater lava-fountain
   paroxysms, a second volcano, re-testing Sottili et al. (2007). Plan in
   [etna/PREREG-ETNA.md](etna/PREREG-ETNA.md), frozen on 2026-12-01 before any Etna tidal phase was
   computed and before the Kīlauea result was known. Work runs in stages: extract the published
   episode tables (no tides), commit the onset list with its SHA-256, then compute.
3. **Historical Kīlauea (1959, 1969, 1983-86).** The same tests on the three earlier fountaining
   sequences at the same volcano: Kīlauea Iki (17 phases), Mauna Ulu (12 episodes) and Puʻu ʻŌʻō
   (episodes 1-47), about 76 onsets from the USGS chronologies. Plan in
   [historical/PREREG-HISTORICAL.md](historical/PREREG-HISTORICAL.md), frozen on 2026-12-02 before
   any historical tidal phase was computed and before the results of arms 1 and 2 were known.
   Same stages as Etna: extract (no tides), freeze the onset list, then compute.

The work is carried out by AI agents working in MV2's name, and no human expert has checked it yet.

- `kilauea_tides.py`: fetches HVO's episode table, computes the degree-2 lunisolar tidal potential at
  Halemaʻumaʻu with ERFA, and runs the two pre-registered tests (short-period tidal phase;
  spring-tide preference), each calibrated by shifting the whole onset sequence by whole days.
- `test_kilauea_tides.py`: offline unit tests (`python -m unittest -v test_kilauea_tides`).
- `episodes_transcribed.csv`: our transcription of the episode start times (HST) from the USGS page,
  used only as a cross-check or a flagged fallback.
- `etna/etna_extract.py`: stage 0 of the Etna arm; downloads the published episode tables and
  writes their text and tables (computes no tidal quantity). Tests: `etna/test_etna_extract.py`.
- `historical/hist_extract.py`: stage 0 of the historical arm; downloads the five USGS chronologies
  (or their Internet Archive copies), with OCR for scans that have no text layer, and writes their
  text, tables and the lines carrying a date and a clock time (computes no tidal quantity).
  Tests: `historical/test_hist_extract.py`.
- `findings/`: dated notes, including execution addenda.
- `inspiron/`: runner scripts used when the shared compute queue is blocked (same code, same commands).
- `results/`: job outputs, committed as they arrive.

Run: `pip install -r requirements.txt && python kilauea_tides.py --out-dir out`

Data: Kīlauea episode times from the USGS Hawaiian Volcano Observatory
(https://www.usgs.gov/volcanoes/kilauea/science/eruption-information; USGS information is in the
public domain). Etna episode times from Calvari & Nunnari (2022, Remote Sensing 14, 6183,
CC BY 4.0) and Giuffrida et al. (2023, Earth-Science Reviews 245, 104563, CC BY 4.0).
Historical Kīlauea episode times from USGS Professional Papers 537-E (Richter et al. 1970),
1056 (Swanson et al. 1979), 1676 (Heliker & Mattox 2003) and 1463 (Wolfe et al. 1988) and USGS
Scientific Investigations Report 2018-5109 (public domain).
Ephemerides: ERFA via pyerfa (BSD-3-Clause).

Licence: code Apache-2.0 (see LICENSE); text and results CC BY 4.0.
Contact: MV2, Munim, Inc., mv2@munimtech.com
