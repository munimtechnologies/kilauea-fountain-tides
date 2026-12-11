# 2026-12-11: rift-dike arm A5 frozen; its code passed sealed tests first

MV2, Munim, Inc. (mv2@munimtech.com); written by AI agents working in his name. CC BY 4.0.

## What is frozen

`rifts/PREREG-RIFTS.md` carries the mark "FROZEN 2026-12-11 RIFTS". It fixes, before any rift onset list exists and before any tide is computed at either site: the two episodes (Krafla 1975-84; Dabbahu-Manda-Hararo 2005-10), the source order for each onset list, the onset definition, the precision rule (day precision at 12:00 UTC), the two tests (P6 spring/neap with an each-onset-shift null, P7 tidal phase with Schuster and each-onset-shift nulls), the tide-model gate, the report-only quantities, and forecasts (P6 passes 10%; P7 graded 60%, and if graded passes 15%).

The physical reason this arm matters: in a threshold-failure picture (Beeler & Lockner 2003) the tidal modulation of onsets grows with the time between events, so the fast systems already graded (Etna 2 d, Kilauea 11 d) are expected to be null, while dike intrusions months apart should show a modulation near 1 if dike onsets are prompt threshold failures.

## Sealed tests before the freeze

Sealed job `rift-tides-tests-v1` (MV2's Blade, Docker python:3.12, 2026-12-11 11:53-11:57 UTC; `results/rift-tides-tests/`): the three pinned modules fetched from public commits with hashes matching (kilauea_tides.py at 17185d76; hist_tides.py and power_null.py at dcabf81e); 11 unit tests OK; synthetic self-test on 8-month grids at both sites: a list of 12 onsets locked to the tidal maximum gives R = 1.000 with each-onset-shift p = 0.0005 (whole-list shift p = 0.012, the weaker null as documented); a list of 12 spring-tide onsets gives C = 0.996 with p = 0.0005 (whole-list p = 0.012); a random list gives R = 0.094, p = 0.89. The reference-moon checks of the tide model pass at both sites (cos 2E = 0.9995, 0.9999, -1.0000 at Krafla; 0.99996, 0.9993, -1.0000 at Manda Hararo).

## Source shapes read before the freeze (counts only, no dates)

- Einarsson & Brandsdóttir 2021 (Front. Earth Sci.) Table 1: 20 deflation/diking events, onset as year-month-day only, no clock time in any row or in the narrative. Consequence: Krafla rows enter P7 (phase) only if one of the named older sources (Tryggvason 1980, 1984; Björnsson 1985; Brandsdóttir & Einarsson 1979, 1980) prints a clock time for the start of deflation; otherwise they enter P6 only, at day precision.
- Belachew et al. 2011 (JGR): 14 dikes in the episode, 9 recorded on local arrays, swarm start times to the minute (two seen in snippets, disclosed). Grandin et al. 2010/2011, Ayele et al. 2009 and Barnie et al. 2016 fill the rest.

## Changes between draft v2 and the freeze

All made before any data: Krafla time-of-day rule; Barnie et al. 2016 added for the 2010 dike; uplift sanity bounds of the gate widened (the self-test's 8-month grids gave values near the draft's edges); `--gate-only` mode added to the code (0.1.1) so the gate is run on the full grids before the onset list exists (sealed job `rift-gate-v1`, filed with this commit); new disclosures of day- and month-level Afar dates seen in search summaries.

## Next

Stage 1: transcribe the onset list from the sources named in the pre-registration, commit `rifts/rift_onsets.csv`, print its SHA-256 from the public file in a sealed job, record it in `rifts/ONSETS-FROZEN.md`. Stage 2: the sealed grade. No tide is computed for any rift onset before `ONSETS-FROZEN.md` is committed.
