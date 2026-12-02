# Pre-registration (historical Kīlauea arm): were the fountaining episodes of 1959, 1969 and 1983-86 timed by Earth tides?

**FROZEN 2026-12-02** (committed before any tidal phase of any historical episode was computed by us, before the onset list below was built, and before the results of the Kīlauea 2024-26 arm ([PREREG.md](../PREREG.md)) and the Etna arm ([etna/PREREG-ETNA.md](../etna/PREREG-ETNA.md)) were known). The rules here bind; any change is a dated addendum, never an edit.

Work carried out by AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com); no human expert has checked it. Code Apache-2.0; text and results CC BY 4.0.

## Why a historical arm

The 2024-26 Halemaʻumaʻu sequence is one sample from one state of one magmatic system. Kīlauea has produced three earlier sequences of the same kind, repeated lava-fountaining episodes from one vent, weeks apart, each timed to the minute in a USGS chronology:

| Sequence | Episodes | Dates | Primary source (public domain) |
|---|---|---|---|
| S1 Kīlauea Iki | 17 phases | 1959-11-14 to 1959-12-20 | Richter, Eaton, Murata, Ault & Krivoy 1970, USGS Professional Paper 537-E, https://doi.org/10.3133/pp537E |
| S2 Mauna Ulu | 12 fountaining episodes | 1969-05-24 to 1969-12-30 | Swanson, Duffield, Jackson & Peterson 1979, USGS Professional Paper 1056, https://doi.org/10.3133/pp1056 |
| S3 Puʻu ʻŌʻō | episodes 1-47 | 1983-01-03 to 1986-06 | Heliker & Mattox 2003, USGS Professional Paper 1676 chapter 1, Table 1, https://doi.org/10.3133/pp1676; cross-checks Wolfe et al. 1988, PP 1463 (episodes 1-20) and USGS SIR 2018-5109 (episodes 21-48) |

About 76 onsets in all, comparable with the 57 of 2024-26, and spanning 67 years.

Dzurisin (1980) and Klein (1984) tested the onsets of whole Kīlauea eruptions (52 since 1832) against the fortnightly tide and found a weak preference for the tidal maximum (34 nearer maximum vs 18 nearer minimum, "roughly 90%" likelihood). Repeated fountaining episodes inside one eruption are a cleaner test of the same idea: same vent, same conduit, the same trigger each time (the reservoir regaining a pressure threshold, as the balanced deflation and inflation of 2024-26 show), so a tidal nudge, if any, acts on the same system over and over. Our searches (below) found no tidal test of these within-eruption episode onsets.

The wow, if it works: the same tidal fingerprint in four fountaining sequences at one volcano across 67 years, which would make the tide a usable term in episode forecasts.

## Data and order of work

**Stage 0** (job `hist-extract-v1`, `historical/hist_extract.py`): downloads the five USGS documents from pubs.usgs.gov or, if refused, their Internet Archive copies (captures of 2025-05-15 to 2026-10-31), and writes their text, layout text, tables, OCR text where a scan has no text layer, and the lines that carry a date and a clock time. It computes no tidal quantity.

**Stage 1** (by hand from the stage-0 text, committed before stage 2): `historical/hist_onsets.csv` with columns `sequence, episode, start_hst, start_utc, precision, source, source_row, note`, built by these rules:

- S1: all 17 phases of the 1959 Kīlauea Iki eruption from the phase table of PP 537-E (or its narrative where the table gives no time); the onset is the time the phase's fountaining began as stated there.
- S2: the 12 fountaining episodes of 1969 from PP 1056 (the table of episodes or the narrative); the onset is the start of the episode's high fountaining as stated there.
- S3: episodes 1-47 from PP 1676 chapter 1, Table 1, "start" column. Episode 48 (the shift to continuous effusion at Kūpaianaha, July 1986) is excluded. PP 1463 (1-20) and SIR 2018-5109 (21-47) are cross-checks: any difference over 60 minutes is listed; the PP 1676 value is kept. If an episode had more than one fountaining phase, its first start is used.
- `precision` is `minute` when the source gives a clock time, `hour` when it gives an approximate time ("about 2 p.m.", recorded as given), `day` when it gives a date only.
- Every source row is copied verbatim into `source_row`.
- HST = UTC − 10 h throughout (Hawaii has kept UTC−10 with no daylight time since 1947).
- Declustering: an onset less than 12 h after the previous onset of the same sequence is dropped (the first is kept); the number dropped is reported.
- The file's SHA-256 goes into `historical/ONSETS-FROZEN.md`; the stage-2 job prints the SHA-256 of the public raw file and refuses to run unless it matches.

**Stage 2** (job `hist-tides-v1`, `historical/hist_tides.py`, written after stage 1 but bound by this document): imports `kilauea_tides.py` v0.1.0 unchanged (`tide_series`, `detrend`, `find_extrema`, `phase_at`, `schuster`, `shift_pvalue`, `shift_days`) and sets, per sequence, the site and the epoch:

- Sites: S1 19.417 N, 155.250 W, 1100 m (Kīlauea Iki); S2 19.366 N, 155.246 W, 980 m (the 1969 vents between ʻĀloʻi and ʻĀlae craters); S3 19.388 N, 155.106 W, 720 m (Puʻu ʻŌʻō). A 20-km error in a site moves a semidiurnal phase by well under one degree.
- 10-minute grids: S1 1958-10-01 to 1961-01-01; S2 1968-04-01 to 1971-01-01; S3 1981-12-01 to 1987-08-01, so that every ±365-day shift stays inside its grid.
- TT − UT per epoch from the standard historical ΔT table (about 33 s in 1960, 40 s in 1970, 54 s in 1985), interpolated by year; an error of a few seconds moves a semidiurnal phase by hundredths of a degree. UT1 − UTC is ignored (under 1 s).
- Body tide only, no ocean loading, as in the other arms (ocean loading at Kīlauea is a few per cent of the body tide and shifts the semidiurnal phase by a few degrees, which is why H1 is non-directional).

## Tests (identical statistics to the Kīlauea and Etna arms)

Primary set: the pooled, declustered onsets of S1, S2 and S3. H1 uses rows with precision `minute` or `hour`; H2 uses every row, with `day` rows placed at 12:00 HST.

- **H1, short-period tidal phase (pooled).** Phase \(E_i\) of each onset in the detrended total degree-2 potential (0° at maxima, 180° at minima). Schuster resultant \(R = |\frac{1}{N}\sum_i e^{iE_i}|\). Null: the same integer-day shift \(k\), \(4 \le |k| \le 365\) (724 shifts), applied to every sequence, phases pooled; \(p_{shift} = (1 + \#\{R_k \ge R\})/725\). **Passes if \(p_{shift} \le 0.025\) and \(\exp(-N R^2) \le 0.025\).**
- **H2, spring-tide preference (pooled, directional after Dzurisin 1980).** \(C\) = mean of \(\cos 2E\) over onsets, with \(E\) the Moon-Sun elongation. **Passes if \(C > 0\) and the one-sided \(p_{shift} \le 0.025\).**
- **Gates.** HG0: at least 50 pooled declustered onsets with finite phases for H1. With 30-49 the tests are still run and the headline is "untestable at the pre-registered sample" with the results labelled "underpowered". HG1 (model sanity on the 1959 grid): peak body-tide uplift 0.12-0.45 m and trough −0.05 to −0.45 m; \(\cos 2E > 0.95\) at the 1959-11-30 08:46 UTC new moon and the 1959-11-15 09:42 UTC full moon, and \(< -0.95\) at the 1959-12-07 02:12 UTC first quarter; plus the 2025 checks of PREREG.md, run by the same code on a 2025 grid, as an implementation check. A failed gate yields "untestable"; only the bug is fixed, with a version bump and disclosure.
- **Headline:** "tidal phase pacing" (H1), "spring-tide preference" (H2), both, or "no detectable tidal modulation" (reporting the detectable amplitude, about twice the 97.5th percentile of the null \(R\)).
- **Across arms:** "replicated" only if the same test (H1 with P1 or E1; H2 with P2 or E2) passes here and in the Kīlauea 2024-26 or Etna arm. Any other combination is reported without a combined claim.

Report-only (no claim attached): each sequence separately; S3 episodes 4-47 only (the regular high-fountaining series); Moon-only phase; time of day in HST; the count of onsets with \(\cos 2E > 0\) against \(< 0\) with a binomial p (Dzurisin's statistic); a split by maximum fountain height (≥ 200 m against < 200 m) where the tables give heights; declustering at 6 h and 24 h; H1 and H2 with `hour` and `day` rows dropped.

## Forecasts (made before any computation)

H1 passes: 10%. H2 passes: 15%. Both: 3%. Headline "no detectable tidal modulation": 78%. "Replicated" with the 2024-26 arm on the same test: 4%.

Rationale: the reposes of these sequences (half a day to a week at Kīlauea Iki, days to weeks at Mauna Ulu, about 24 days at Puʻu ʻŌʻō) are set by recharge, and the tidal stress (about 1 kPa) is small against the pressure regained between episodes, so the tide could at most pick the hour inside a window where the system already sits at threshold. With about 75 onsets the nominal detectable \(R\) is near 0.3, so a weak real effect would most likely come out as "no detectable modulation" with a bound.

## Prior work (searched 2026-12-02)

Searches: `"Pu'u 'O'o" episodes tidal`; `Kilauea Iki 1959 phases earth tide`; `Mauna Ulu 1969 fountaining episodes tides`; `"Kilauea" "fountaining" "tidal" triggering phase analysis`; `Shimozuru 1987 tidal effects on Hawaiian volcanism`; `Mauk Johnston 1973 triggering of volcanic eruptions by earth tides`; `Dzurisin 1980 fortnightly earth tides Kilauea`.

Nearest work: Dzurisin 1980, GRL 7, 925, https://doi.org/10.1029/GL007i011p00925 (52 eruption onsets since 1832 against the fortnightly tide; 34 vs 18); Klein 1984, JGR 89, 3059 (eruption forecasting, fortnightly phase of eruption onsets, small delay after maximum); Shimozuru 1987, USGS PP 1350 ch. 49, p. 1337-1344 (tidal effects on Halemaʻumaʻu lava-lake level); Mauk & Johnston 1973, JGR 78, 3356, https://doi.org/10.1029/JB078i017p03356 (global eruption onsets); Rydelek, Davis & Koyanagi 1988, JGR 93, 4401, https://doi.org/10.1029/JB093iB05p04401 (diurnal and semidiurnal modulation of four Kīlauea earthquake swarms 1967-83); Connor et al. 1988, JGR 93, 14867 (SO2 emission and tides at Halemaʻumaʻu); Tilling 1987, JGR 92, 13721 (lava-lake level fluctuations, Mauna Ulu 1972-74, with a possible minor fortnightly term); Mason et al. 2004, JGR 109, B04206 (seasonality of eruptions). None tests the onsets of the within-eruption fountaining episodes of 1959, 1969 or 1983-86 against tidal phase. This arm adds that test with the same frozen statistics as the two modern arms.

## Changes

None. Additions go here as dated addenda.
