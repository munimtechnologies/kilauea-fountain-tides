# Pre-registration (Etna arm): are Etna's lava-fountain paroxysms timed by Earth tides?

FROZEN 2026-12-01 ETNA (committed before any tidal phase of any Etna episode was computed by us,
and before the result of the Kīlauea test in [PREREG.md](../PREREG.md) was known to us).
MV2, Munim, Inc. (mv2@munimtech.com). Work carried out by AI agents working in MV2's name;
no human expert has checked it yet. Code Apache-2.0; text and results CC BY 4.0.

## Why a second volcano

The Kīlauea test ([PREREG.md](../PREREG.md)) asks whether the onsets of the 2024-2026
Halemaʻumaʻu fountaining episodes follow the Earth tide. Whatever it finds, one volcano is one
sample. Mount Etna produced two long, well-timed sequences of lava-fountain paroxysms at its
South-East Crater: about 44 episodes in 2011-2013 and about 66 in December 2020 - February 2022
(Calvari & Nunnari 2022). [Sottili et al. (2007, GRL 34, L01311)](https://doi.org/10.1029/2006GL028190)
modelled tidal stresses at Etna and proposed that tidally induced decompression helped trigger
South-East Crater paroxysms (1989, 2000, 2001); [Sottili & Palladino (2012, Terra Nova)](https://doi.org/10.1111/j.1365-3121.2012.01059.x)
reported fortnightly tidal modulation of eruptive activity at Stromboli. We found no test of the
2011-2013 or 2020-2022 Etna fountain onsets against the tide (searches 2026-12-01, below).

The wow if both volcanoes show the same kind of locking: the tide as a common final trigger of
episodic basaltic fountaining, at a hotspot and at a subduction-related volcano. A clear null at
both bounds the effect and retires a 45-year-old idea for this kind of activity.

## Data (fixed) and the order of work

- **Primary onsets:** the start time (UTC) of each lava-fountain (LF) episode in Supplementary
  Table S1 of Calvari, S. & Nunnari, G. (2022), "Etna Output Rate during the Last Decade
  (2011-2022): Insights for Hazard Assessment", Remote Sensing 14, 6183
  (https://doi.org/10.3390/rs14236183), manual (left-hand) columns, every episode from
  1 January 2011 to the end of the table.
- **Fallback, only if S1 gives fewer than 80 start times:** the "Start of lava fountain (UTC)"
  column of Giuffrida et al. (2023), "Etna 2011-2022: Discoveries from a decade of activity at
  the volcano", Earth-Science Reviews 245, 104563 (https://doi.org/10.1016/j.earscirev.2023.104563,
  CC BY 4.0), for every episode it lists. The result is then labelled with the source used.
- **Cross-check (report only):** the SEVIRI peak cloud-top times of Table A1 in
  https://doi.org/10.3390/rs15082055 (2020-2022). Each matched episode's SEVIRI time should fall
  between 1 h before and 6 h after its start time; we report the share that do and list the rest.
- **Order of work.** Stage 0 (job `etna-extract-v1`, `etna_extract.py`) only downloads these
  sources and writes their text and tables; it computes no tidal quantity. Stage 1: we build
  `etna/etna_onsets.csv` (episode, start_utc, source, the source row as printed) from that text
  and commit it publicly with its SHA-256 in `etna/ONSETS-FROZEN.md`, still before any tidal
  phase. Stage 2: the analysis job checks that SHA-256 against the public file before computing.
- **Declustering (fixed):** an episode that starts less than 12 h after the previous listed
  start is dropped (the first is kept); the number dropped is reported.

## Tide model and tests (fixed; same code as the Kīlauea test)

Stage 2 imports `kilauea_tides.py` (v0.1.0, unchanged) and uses its functions `tide_series`,
`detrend`, `find_extrema`, `phase_at`, `schuster`, `shift_pvalue` and `shift_days`, with the site
set to Etna's summit, 37.748 N, 14.997 E, 3300 m, on a 10-minute grid from 2009-12-01 to
2024-01-01. Body tide only, no ocean loading (the reason the phase test is non-directional).
TT - UTC is taken as constant (the leap seconds of 2012-2016 change it by at most 3 s,
which moves the Moon by about 1.5 arcseconds).

- Null: shift the whole onset sequence by an integer number of days k, 4 ≤ |k| ≤ 365 (724
  shifts); p = (1 + number of shifts at least as extreme) / (1 + 724).
- **E1 (short-period phase):** Schuster resultant R of the phases of the detrended degree-2
  potential (0° at each maximum, 180° at each minimum). Passes if p_shift ≤ 0.025 **and**
  Schuster p = exp(-N R²) ≤ 0.025.
- **E2 (spring-tide preference):** C = mean of cos 2E (E = Moon-Sun elongation). Passes if C > 0
  and one-sided p_shift ≤ 0.025.
- **Gates.** EG0: at least 80 declustered onsets with finite phases (50 if the fallback covers
  2020-2022 only, and the result is then labelled "2020-2022 only"). EG1: body-tide uplift peak
  0.12-0.45 m and trough -0.05 to -0.45 m; cos 2E > 0.95 at the new moon of 2021-02-11 19:06 UTC
  and the full moon of 2021-02-27 08:17 UTC, and < -0.95 at the first quarter of 2021-02-19
  18:47 UTC. A failed gate means "untestable"; we fix only the bug, bump the version and say so.
- **Headline:** "tidal phase pacing" (E1), "spring-tide preference" (E2), both, or "no detectable
  tidal modulation"; in the last case we report the detectable amplitude ≈ 2 × the 97.5th
  percentile of the null R.
- **Across volcanoes:** "replicated across two volcanoes" if E1 and the Kīlauea P1 both pass, or
  E2 and the Kīlauea P2 both pass. Any other mix is reported as it is, with no combined claim.

Report only (never graded): 2011-2013 and 2020-2022 separately; the SEVIRI peak times in place of
start times; the Moon-only phase; the time-of-day distribution of onsets; the undeclustered list;
for E1, the mean phase compared with Sottili et al.'s decompression idea.

## Forecasts (ours, before computing)

E1 passes: 10%. E2 passes: 15%. Both: 3%. "No detectable tidal modulation": 78%.
Replicated across two volcanoes (any route): 4%. Reasons as for Kīlauea: recharge sets the
intervals, and a tidal stress of order 1 kPa matters only to a system already at threshold.
Etna's repose times are shorter (often 1-3 days in 2021), which gives the tide fewer cycles per
interval in which to act.

## Prior work (searched 2026-12-01)

Searches: "Etna 2021 paroxysms lava fountains tidal modulation earth tides timing"; "Etna
paroxysms tidal triggering lunar fortnightly Sottili Palladino"; "Lambert Sottili tides Etna 2021
paroxysmal sequence lava fountains lunar phase correlation"; "Earth tides lava fountains Etna
2020-2022 sequence triggering"; "Etna 2011-2013 New South East Crater lava fountain episodes tidal
stress timing analysis"; "lava fountain episodes tidal phase statistical test Schuster volcano".
Closest: Sottili et al. 2007 (tidal stress modelling for 1989-2001 Etna events); Sottili &
Palladino 2012 (Stromboli, fortnightly); Sottili, Lambert & Palladino 2021, "Tides and volcanoes:
a historical perspective", Front. Earth Sci. (https://doi.org/10.3389/feart.2021.777548); a 2021
Journal of Geodynamics study reporting no fortnightly tidal correlation for Etna's eruption
sequence and a seasonal rainfall link (https://www.sciencedirect.com/science/article/abs/pii/S026437072100082X);
Carleo et al. 2023 NHESS (clustering the 2020-2022 fountains from borehole strain;
https://nhess.copernicus.org/articles/23/1743/2023/); Spampinato et al. 2015 G-Cubed (2013 repose
times). Tidal modulation of seismicity during the 2021 La Palma eruption is reported
(https://www.nature.com/articles/s41598-023-33691-1), but it concerns earthquakes, not fountain onsets. No
tidal analysis of the 2011-2013 or 2020-2022 Etna lava-fountain onsets was found.
