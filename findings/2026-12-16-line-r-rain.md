# 2026-12-16: Line R pre-registered (rain timing of Kilauea's fountain episodes)

By MV2, Munim, Inc. (mv2@munimtech.com). Work carried out by AI agents working in his name; no
human expert has checked it. Text CC BY 4.0.

## Why a rain arm

Every tidal arm in this repo is null, and the eruption-seasonality study (github.com/
munimtechnologies/eruption-seasonality) found no northern-winter excess in 943 onsets since 2000.
The best-known claim of environmental triggering at Kilauea itself is Farquharson and Amelung
(Nature 580, 491-495, 2020): rain-driven pore pressure of 0.1-1 kPa triggered the 2018 rift
eruption, and historical eruptions and intrusions are "almost twice as likely" in the wettest part
of the year. Poland et al. (Nature 602, E7-E10, 2022) disputed it. The 58 summit fountain
episodes of December 2024 to December 2026 are a new, well-timed test set that neither side used.

## Prior-work search (2026-12-16)

- WebSearch: "Farquharson Amelung 2020 rainfall Kilauea eruptions wet season test since 2018
  eruptions 2020-2025 out-of-sample": only the 2020 paper, the 2022 comment and reply, and press.
- WebSearch: "Kilauea 2025 episodic lava fountaining episodes rainfall trigger correlation study":
  episode onsets are tied to summit inflation (Flinders et al., Science 2026,
  doi 10.1126/science.aef2931); rain appears only in tephra dispersal work.
- WebSearch: "rainfall precipitation timing Halemaumau fountain episodes 2025 2026 statistical
  analysis": none; heavy rain from the March 2026 Kona low disturbed the tilt record used for
  forecasts.
- WebSearch: "Kilauea rainfall triggering pore pressure 0.1-1 kPa compared tidal stress argument
  Poland 2022 matters arising earth tides": the tidal comparison is a qualitative argument made
  by critics; no test on the 2024-26 episodes.

No published test of rain timing for the 2024-26 episodes was found.

## What was filed

- `rain/PREREG-RAIN.md` (rules, forecast, what was seen before writing), `rain/rain_test.py`
  (standard library only), `rain/test_rain_test.py`.
- Sealed job `kilauea-rain-v1` (1 CPU, 0.5 GB). It waits for this PREREG to be public and checks
  its SHA-256 before downloading any rain data.
- Because sealed jobs have waited many hours for memory on the other machines, the same steps
  also run on MV2's Inspiron (`inspiron/run_rain_calib_1216.sh`, lowest CPU priority), together
  with the post-hoc calibration diagnostic of eruption-seasonality. Both copies use the same
  code and rules; the results are deterministic, so either copy grades R1, and both are
  committed if both finish.
