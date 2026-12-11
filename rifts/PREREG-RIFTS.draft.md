# DRAFT v2 (not frozen): are the dike intrusions of slowly loaded rifting episodes timed by Earth tides? Krafla 1975-84 and Dabbahu-Manda-Hararo 2005-10

Draft by MV2, Munim, Inc. (mv2@munimtech.com), written by AI agents working in his name. v1 2026-12-08; v2 2026-12-11. Licence: CC BY 4.0. Part of github.com/munimtechnologies/kilauea-fountain-tides (arms A1-A4 and the pooled test P4 graded null, 9 of 9 tests). This file is a plan. It becomes binding only when a later commit replaces "DRAFT" in its title by "FROZEN YYYY-MM-DD RIFTS" and renames it PREREG-RIFTS.md, before any onset list for these episodes is built and before any tidal quantity is computed for them. The analysis code, `rifts/rift_tides.py` 0.1.0 with `rifts/test_rift_tides.py`, is committed with this draft and is tested in a sealed job before the freeze.

## 1. Why this arm matters more than the others

All nine graded tests are null at fast-loaded systems (Kilauea 2024-26: about 11 days between fountain onsets; Etna 2020-22: about 2 days) and at Sundhnúkur, where ten onsets only exclude a tight lock. A simple physical model says this is expected, and says where to look instead.

In the threshold picture of failure under a slowly rising load plus a small periodic one (Beeler and Lockner 2003, J. Geophys. Res. 108, doi 10.1029/2001JB001518), when failure follows soon after the threshold is reached, the onset rate is modulated with relative amplitude

\[ a \approx \frac{\dot\sigma_{\mathrm{tide}}}{\dot\sigma_{\mathrm{load}}} = \frac{\omega\,\Delta\sigma_{\mathrm{tide}}}{\Delta\sigma_{\mathrm{cycle}}/T_{\mathrm{cycle}}} \]

capped near 1 (onsets then lock to the time of maximum tidal stressing rate), where \(\Delta\sigma_{\mathrm{tide}}\) is the tidal stress amplitude at the failure point, \(\omega\) its angular frequency, and \(\Delta\sigma_{\mathrm{cycle}}\) the stress gained by recharge over one inter-event time \(T_{\mathrm{cycle}}\). If nucleation is slower than the tidal period, the response is weaker and follows the stress itself rather than its rate (Beeler and Lockner 2003; Scholz et al. 2019, Nat. Commun., for Axial Seamount).

The modulation should therefore grow in proportion to the time between events. Order of magnitude only (none of these numbers is measured by this study): with a semidiurnal tidal stress of a few kPa and a recharge stress of a few MPa per cycle, \(a\) is about 0.1-0.2 for a 10-day cycle, below the 95% limit of 0.57 measured at Kilauea 2024-26, so the fast-system nulls do not contradict the model. For cycles of months to years, as between the dike intrusions of a rifting episode, the same numbers give \(a\) near or above 1. **If dike onsets in rifting episodes are threshold failures, they should show tidal timing strongly enough to be seen in a few dozen events.** A clear null there would say that the onset of a dike is not a prompt threshold failure under the tidal stress, which is a statement about how dikes start, not only about tides.

## 2. Prior work

Searched 2026-12-08 (five searches) and 2026-12-11 (four searches: Krafla deflation events and tides; Emter 1997; dike intrusion timing and tides in Afar; Beeler-Lockner stressing-rate ratio and volcanoes). No tidal test of the timing of either episode's dike intrusions was found. Closest:
- Passarelli et al. 2014 (Sci. Rep. 4, 3886): statistics of dike sizes and inter-event times in both episodes; no tides.
- Grandin et al. 2010 (JGR, doi 10.1029/2009JB000815) and Ayele et al. 2009 (GRL, doi 10.1029/2009GL039605): static stress transfer between successive Afar dikes (15-150 bar); no tides.
- Buck et al. 2006 (JGR, doi 10.1029/2005JB003879), Heimisson et al. 2015 (Kaiser effect at Krafla), Einarsson and Brandsdóttir 2021 (Front. Earth Sci., doi 10.3389/feart.2021.628967): timing and mechanics of the Krafla events; no tides.
- Tolstoy et al. 2015 (ridge eruptions near neap tides) and Scholz et al. 2019 (tidal triggering of earthquakes at Axial Seamount): tides and magmatic systems, not dike-onset times.
- Emter 1997 (Tidal Phenomena, Lecture Notes in Earth Sciences 66, 293-309, doi 10.1007/BFb0011468), a review of tidal triggering of earthquakes and volcanic events: only the abstract and citing papers could be read (the chapter is paywalled). Nothing seen there mentions Krafla or rift dikes. This is disclosed as an incomplete check.

## 3. Disclosures (what has been seen of the data)

- 2026-12-09, a search snippet: one Afar onset, dike 12, 2009-02-11 17:11 (Belachew et al. 2011).
- 2026-12-11, a search summary: the swarm of one 2008 Afar dike started at 08:24 on 9 July 2008 (Belachew et al. 2011); dike 9 had its high event rate between about 19:30 on 31 March and 01:30 on 1 April 2008; the September 2005 mega-dike swarm ran from 14 September to 4 October 2005.
- 2026-12-11: a separate Afar dike on 16-17 July 2026 (github.com/iapyaniv/manda-hararo-2026, paper in preparation). It lies outside the 2005-10 episode and is not used.
No tide has been computed for any of these times, and no other rift onset has been read.

## 4. Events (built only after this file is frozen)

- **Krafla:** every deflation and dike event of 1975-84 in the table of Einarsson and Brandsdóttir 2021 (fallback if it cannot be read: Buck et al. 2006). Onset = start of the deflation or of its earthquake swarm, whichever the table gives, at the precision printed (minute, hour or day). Iceland keeps UTC all year, so printed local times are UTC.
- **Dabbahu-Manda-Hararo:** d0 (September 2005) to the last intrusion of the episode in 2010. Source order: Belachew et al. 2011 (swarm start times); then Grandin et al. 2010 Table 1; then Wright et al. 2012 (Nature Geosci.) for any later dike. Local time is UTC+3; the source's time zone is checked and recorded per row.
- **d0 rule:** the September 2005 mega-dike enters once, at the start of its seismic swarm as printed by Ayele et al. 2009 (or Grandin et al. 2009 if Ayele gives no time), at the printed precision.
- Day precision enters at 12:00 UTC. Declustering within each episode: a start less than 12 h after the previous listed start is dropped.
- The list is committed with its SHA-256 in `rifts/ONSETS-FROZEN.md` before stage 2.

## 5. Tests (as coded in rift_tides.py 0.1.0)

- **P6, fortnightly:** \(C\) = mean \(\cos 2E\) over every declustered rift onset of both episodes (all precisions). **Primary null: each onset shifted by its own random whole number of days** from the 724 shifts of ±4..365 days (20,000 draws). The joint whole-list shift used by P2 and P4 is reported next to it. This is a change from P2/P4, made for a stated reason before any data: a list locked to spring tides keeps a high \(C\) under every joint shift close to a whole number of half-months, so the joint shift loses power against strong locks (unit test `test_fortnightly_locked_and_random`). Two-sided \(p = \min(1, 2\min(p_{\mathrm{spring}}, p_{\mathrm{neap}}))\); pass at 0.025; needs n ≥ 15.
- **P7, tidal phase:** onsets with minute or hour precision, phase of the degree-2 body tide at each episode's site (0° at the uplift maximum, 180° at the minimum), pooled over both episodes. Pass if the Schuster p and the each-onset-shift p are both ≤ 0.025. Needs n ≥ 8; else report only.
- **RG1 tide-model gate** per episode: \(\cos 2E\) > 0.95 at the reference new and full moons, < -0.95 at a reference first quarter (1979 for Krafla, 2009 for Afar), uplift extremes inside fixed bounds. TT-UTC is set per calendar year.
- **Report only:** \(C\) and phase \(R\) per episode; median time between onsets per episode next to every graded arm (the loading-rate contrast; descriptive with six arms); the mean phase of P7 compared with the phase of maximum tidal uplift rate (270° in our convention), which is where the threshold regime puts the onsets if uplift unclamps the dike path, or 90° if it clamps it.

## 6. Power (before any data)

With about 34 onsets, P6 detects |C| above about 0.25. P7 depends on how many onsets have hour precision; with 12, the each-onset rule catches a one-hour lock 99-100% of the time at any latitude (latitude map, results/blindmap-1208) and a cosine modulation of amplitude about 1 roughly half of the time.

## 7. Forecasts (before any data)

- P6 passes: 10%.
- P7 is graded (n ≥ 8): 55%. If graded, P7 passes: 15%.
- Under the threshold model of section 1, P7 would pass with high probability. Our 15% is low because the model's stress numbers are uncertain by an order of magnitude, dike onsets may be nucleation-limited (hours to days), and the published accounts explain the sequence by stress transfer between dikes and by magma supply.

## 8. Still open before freezing

- Sealed job `rift-tides-tests-v1`: unit tests and the synthetic self-test of rift_tides.py must pass.
- Read the two sources only for their row counts and precision (not for dates) and record them here.
- Decide whether the 2026 Afar dike becomes a separate prospective report-only row (it cannot enter P6 or P7).
