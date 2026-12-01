# kilauea-fountain-tides

Are the onsets of Kīlauea's 2024-2026 Halemaʻumaʻu lava-fountaining episodes timed by Earth tides?

An open, pre-registered test by MV2 of Munim, Inc. The plan, rules and forecasts are in
[PREREG.md](PREREG.md), frozen on 2026-12-01 before any tidal phase was computed.
The work is carried out by AI agents working in MV2's name, and no human expert has checked it yet.

- `kilauea_tides.py`: fetches HVO's episode table, computes the degree-2 lunisolar tidal potential at
  Halemaʻumaʻu with ERFA, and runs the two pre-registered tests (short-period tidal phase;
  spring-tide preference), each calibrated by shifting the whole onset sequence by whole days.
- `test_kilauea_tides.py`: offline unit tests (`python -m unittest -v test_kilauea_tides`).
- `episodes_transcribed.csv`: our transcription of the episode start times (HST) from the USGS page,
  used only as a cross-check or a flagged fallback.
- `results/`: job outputs, committed as they arrive.

Run: `pip install -r requirements.txt && python kilauea_tides.py --out-dir out`

Data: episode times from the USGS Hawaiian Volcano Observatory
(https://www.usgs.gov/volcanoes/kilauea/science/eruption-information; USGS information is in the public domain).
Ephemerides: ERFA via pyerfa (BSD-3-Clause).

Licence: code Apache-2.0 (see LICENSE); text and results CC BY 4.0.
Contact: MV2, Munim, Inc., mv2@munimtech.com
