# DRAFT (not frozen): are rifting-episode dike intrusions timed by the fortnightly tide? Krafla 1975-84 and Manda-Hararo 2005-10

Draft by MV2, Munim, Inc. (mv2@munimtech.com), written by AI agents working in his name, 2026-12-08. Licence: CC BY 4.0. Part of github.com/munimtechnologies/kilauea-fountain-tides (arms A1-A3 graded null; A4 Iceland list built, not yet graded). This file is a plan. It becomes binding only when a later commit marks it FROZEN, before any onset list for these episodes is built and before any tidal quantity is computed for them.

## 1. Why
- The study's physical question is whether loading rate controls tidal sensitivity: a system loaded slowly should be more tide-sensitive than one loaded fast (laboratory and fault work, e.g. Beeler and Lockner 2003; ridge seismicity, Tolstoy et al. 2015). The graded arms are fast-loaded (Kilauea 2024-26: about a week between episodes; Etna 2020-22: days). Iceland's Sundhnúkur arm (weeks to months) is the first slow one.
- The two best-documented rifting episodes add about 34 slowly loaded dike intrusions with recharge times of weeks to months: Krafla, north Iceland, 1975-84 (about 20 deflation and dike events; Einarsson and Brandsdóttir 2021, Front. Earth Sci., doi 10.3389/feart.2021.628967, table "Dikes and deflation events of the Krafla episode") and Dabbahu-Manda-Hararo, Afar, 2005-10 (14 dikes; Grandin et al. 2010 JGR doi 10.1029/2009JB000815; Belachew et al. 2011 JGR doi 10.1029/2010JB007908; Wright et al. 2012).
- **Prior work (searched 2026-12-08, five web searches: Krafla + tides/tidal/deflation, Dabbahu/Manda-Hararo + tidal triggering, tidal triggering of dike intrusions):** no tidal test of either episode's dike timing was found. Closest: Passarelli et al. 2014 (Sci. Rep. 4, 3886) on the statistics of dike sizes and inter-event times in both episodes (no tides); Tolstoy et al. 2015 (ridge eruptions near neap tides). Emter 1997 (tidal triggering of volcanic events, review) is to be checked before freezing.

## 2. Events (to be built only after this file is frozen)
- Krafla: every deflation/dike event in the Einarsson and Brandsdóttir 2021 table, 1975-84. Onset dates are given to the day, so each enters at 12:00 UTC (day precision).
- Manda-Hararo: d0 (September 2005) to the May 2010 intrusion, from Grandin et al. 2010 and Belachew et al. 2011 (hour or minute where a seismic onset is printed, else day precision at 12:00 UTC). Source order and the exact rule for d0 (a multi-day event) are to be fixed before freezing.
- Declustering: a start less than 12 h after the previous listed start of the same episode is dropped.

## 3. Test (fortnightly only; phase tests need hour precision, which most rows lack)
- **P6:** C = mean cos 2E over all rift-dike onsets (E = Sun-Moon elongation; cos 2E = +1 at new and full moon, -1 at quarter moons). Null: the same integer-day shift applied to every onset, shifts ±4..365 days (724). Two-sided p = min(1, 2 min(p_spring, p_neap)); pass at 0.025. Same tide model as every arm (kilauea_tides.py 0.1.0, commit 17185d76); cos 2E is site-independent.
- Power (planned before freezing): with N of about 34 and Var(cos 2E) of about 0.5, only |C| above roughly 0.25 is detectable. P6 can find a strong spring or neap preference, not a weak one.
- Report only: C per episode; C of every arm against its median recharge interval (the loading-rate contrast; with five or six arms this is descriptive, not a test).

## 4. Forecast (before any data)
P6 passes: 10%. Most likely null. A pass in the neap direction would support Tolstoy et al.'s ridge result on land rifts; a pass in the spring direction would contradict it.

## 5. Open before freezing
- Read the Krafla table and the Manda-Hararo sources only for their row counts and precision (not the dates) until the freeze; decide the d0 rule.
- Check Emter 1997 and a reverse search for "tidal" + "rifting episode" once more.
- Write the code (reuse power/pooled_fortnightly.py's cos 2E and joint-shift machinery) with unit tests, and run them in a sealed job, before the lists are built.
