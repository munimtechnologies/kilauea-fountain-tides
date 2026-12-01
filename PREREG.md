# Pre-registration: are Kīlauea's lava-fountain episodes timed by Earth tides?

FROZEN 2026-12-01 (committed before any tidal phase of any episode was computed by us).
MV2, Munim, Inc. (mv2@munimtech.com). Work carried out by AI agents working in MV2's name;
no human expert has checked it yet. Code Apache-2.0; text and results CC BY 4.0.

## Question

Since 23 December 2024, Kīlauea has erupted in 57 short lava-fountaining episodes at
Halemaʻumaʻu (to 23 November 2026). Each lasts hours and pauses for days to weeks. The USGS
Hawaiian Volcano Observatory (HVO) forecasts them from summit inflation (tilt), and
[Flinders et al. (2026, Science, 10.1126/science.aef2931)](https://doi.org/10.1126/science.aef2931)
show that fountaining starts near a slowly drifting tilt threshold. The paper says that it
remains an open question what sets the exact onset (reservoir pressure, conduit permeability,
volatile exsolution). Earth tides change the stress on a shallow, gas-rich magma column by
a small amount, twice a day, and more at spring tides. [Dzurisin (1980, GRL 7, 925)](https://doi.org/10.1029/GL007i011p00925)
reported that historical Kīlauea eruptions tend to start near fortnightly tidal maxima, and
[Klein (1984, JGR 89, 3059)](https://doi.org/10.1029/JB089iB05p03059) used the fortnightly
tide as a weak eruption precursor (1959-1979). We found no test of tidal timing for the
2024-2026 episodes, the largest and most precisely timed episodic fountaining sequence ever
recorded at Kīlauea (searches 2026-12-01; see Prior work).

If onsets lock to the tide, the tide is the final trigger of a system that the tilt shows
is already close to failure. That would sharpen HVO's forecast windows from days to hours.
It would also be the first modern test of the 1980 spring-tide claim. A clear null puts an
upper bound on the effect.

## Data (fixed)

- Onsets: column "Start Date/Time (HST)" of the "Timeline of Eruptive Episodes" table on
  https://www.usgs.gov/volcanoes/kilauea/science/eruption-information, fetched by the job.
  UTC = HST + 10 h. Numbered episodes only (the 2026-09-14 vent-flow event and the
  2026-09-30 intrusion are not fountaining episodes and are excluded).
- Retrospective set: every numbered episode whose onset is before 2026-12-01 12:00 UTC
  (episodes 1-57). Episodes after that are prospective (below).
- If the page cannot be fetched or parsed to at least 50 retrospective onsets, the job falls
  back to `episodes_transcribed.csv` (our transcription from the same page on 2026-12-01) and
  flags it; grades from the fallback are provisional until checked against the page.
  Mismatches over 1 minute between the page and the transcription are reported; the page wins.

## Tide model (fixed)

Degree-2 lunisolar tidal potential \(W_2\) at Halemaʻumaʻu (19.4069 N, 155.2834 W, 1000 m),
with Moon and Sun positions from ERFA (moon98, epv00) rotated to the Earth frame with
c2t06a (UT1 = UTC, no polar motion), on a 10-minute grid from 2023-11-01 to 2028-01-01.
Body tide only. Ocean loading is not modelled; it can shift the phase of the local strain,
which is why the primary phase test is non-directional.

- Short-period phase: subtract a 151-sample (25 h) running mean from \(W_2\). Assign 0° at each
  maximum (maximum tidal uplift and areal extension), 180° at each minimum, and interpolate
  linearly between them (Tanaka-style).
- Fortnightly measure: \(\cos 2E\), where \(E\) is the geocentric Moon-Sun elongation
  (+1 at new and full moon, the spring tides, and −1 at the quarters).

## Tests (fixed)

Null for both: shift the whole onset sequence by an integer number of days \(k\),
\(4 \le |k| \le 365\) (724 shifts). This keeps the intervals between episodes, which are set
by magma recharge, and the time of day of every onset, and it changes only their relation
to the lunar tide. p = (1 + number of shifts at least as extreme) / (1 + 724).

- **P1 (short-period phase):** Schuster resultant \(R = |\frac{1}{N}\sum e^{i\phi_j}|\).
  Passes if p_shift ≤ 0.025 **and** the Schuster p = exp(−N R²) ≤ 0.025.
- **P2 (spring-tide preference, directional after Dzurisin 1980):** \(C = \frac{1}{N}\sum \cos 2E_j\).
  Passes if C > 0 and one-sided p_shift ≤ 0.025.
- Gates: G0 = at least 50 retrospective onsets with finite phases. G1 = model sanity: peak
  body-tide uplift 0.12-0.45 m and trough −0.05 to −0.45 m; \(\cos 2E\) > 0.95 at the new moon of
  2025-01-29 12:36 UTC and the full moon of 2025-01-13 22:27 UTC, and < −0.95 at the first
  quarter of 2025-02-05 08:02 UTC. A failed gate means "untestable"; we fix only the bug,
  bump the version and say so.
- Headline: "tidal phase pacing" (P1), "spring-tide preference" (P2), both, or
  "no detectable tidal modulation" (neither). In the last case we report the detectable
  amplitude ≈ 2 × the 97.5th percentile of the null R.

Report only (never graded): episodes 18-57 alone (the page warns that episodes 17 and
earlier may include precursory activity); the Moon-only phase; a tidal-range index
(percentile of the 24.8 h peak-to-trough range); the time-of-day distribution of onsets
(a check on day-night effects, since the solar tide is tied to the clock).

## Prospective test (fixed now, run later)

If P1 passes with mean phase \(\bar\phi\), the next 20 numbered episodes after the freeze
(58 onward; HVO forecast episode 58 for about 5-11 December 2026) are tested by a one-sided
V-test toward \(\bar\phi\) at α = 0.05. If P2 passes, the same 20 are tested for C > 0 with the
same shift null at α = 0.05. If neither passes, the first 20 prospective episodes are still
reported with their phases as an out-of-sample check of the null. The job writes 10-minute
phase tables for December 2026 to November 2027, so later episodes can be graded from the
public tables without new computation.

## Forecasts (ours, before computing)

P1 passes: 12%. P2 passes: 20%. Both: 4%. Headline "no detectable tidal modulation": 72%.
Reason: recharge sets intervals of days to weeks; a tide changes stress by of order 1 kPa,
far below the reservoir pressure swing over one cycle, so only a system already at threshold
could respond. The near-identical timing of fountaining at a drifting tilt threshold is
exactly that situation, which is why the test is worth doing.

## Prior work (searched 2026-12-01)

Searches: "Kilauea 2025 episodic lava fountain episodes tides tidal triggering onset timing";
"Halemaʻumaʻu fountaining episodes 2025 2026 Earth tide modulation"; "Kilauea fountaining
episodes lunar tide correlation AGU EarthArXiv arXiv"; "Pu'u O'o 1983-1986 fountaining
episodes earth tides onset"; "Kilauea eruption onset earth tides fortnightly Dzurisin 1980".
Closest: Dzurisin 1980 and Klein 1984 (historical eruptions, fortnightly tide; not these
episodes); Rydelek et al. 1988 JGR 93, 4401 (tidal modulation of Kīlauea earthquake swarms);
Connor et al. 1988 (SO2 emission vs tides at Halemaʻumaʻu); Girona et al. 2018, Sci. Rep.
(https://www.nature.com/articles/s41598-018-19307-z; lunar-cycle sensitivity before the 2007 Ruapehu eruption); Flinders et al. 2026
Science (the 2024-2026 episodes; tilt thresholds; no tides mentioned in the abstract or
press coverage). No tidal analysis of the 2024-2026 episode onsets was found.
