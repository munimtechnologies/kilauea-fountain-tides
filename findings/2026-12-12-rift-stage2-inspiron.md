# Arm A5 stage 2 also runs on the Inspiron (departure 5, stated before any tide is computed)

2026-12-12, ~06:30 UTC. MV2, Munim, Inc. (mv2@munimtech.com); prepared by AI agents working in his name. Text CC BY 4.0.

## What changed and why

The pre-registered stage 2 of the rift-dike arm (`rifts/PREREG-RIFTS.md`, frozen 2026-12-11; onset list frozen in `rifts/ONSETS-FROZEN.md`, SHA-256 2672e26a...7bc4) was filed as the sealed job `rift-stage2-v1` at 02:33 UTC. At 06:10 UTC it was still waiting for memory: the three machines that take sealed jobs each had 2.0 to 3.0 GB free against a 1.2 GB job plus a 2 to 4 GB reserve. The hash check `rift-hash-v1` (filed 00:18 UTC) was waiting for the same reason.

So the same stage-2 steps will also run on MV2's Inspiron (Ubuntu, about 10 GB free), at the lowest CPU priority, through `rifts/run_rift_stage2_inspiron.sh` (committed with this note). This note is public before that script starts: the script clones the repo and refuses to go on until this file is in it.

## What stays the same

- The code: `stage2_prep.py` from this repo, which downloads `rift_tides.py`, `test_rift_tides.py` and `fetch_deps.py` pinned at 2a042bef, checks that `rift_tides.py` is byte-identical to the freeze commit 97214bdd and to the SHA-256 jsDelivr lists, checks that the public onset list on main equals the pinned one and jsDelivr's SHA-256, and that `rifts/ONSETS-FROZEN.md` records the same hash. Only then do `fetch_deps.py` (three pinned helper modules, each checked by SHA-256), the unit tests and `rift_tides.py --onsets rift_onsets.csv` run. `rift_tides.py` repeats its own freeze check and refuses (exit 3) on any mismatch.
- The rules, tests, thresholds and forecasts in `rifts/PREREG-RIFTS.md`. Nothing about the grade changes.

## What differs

- Machine and container: a plain Python virtual environment on Ubuntu (numpy + pyerfa) instead of the `python:3.12` container. Package versions are printed to `out/venv.txt`.
- The sealed job `rift-stage2-v1` stays queued. If it runs, it is a second, independent run of the same steps on another machine. Both outputs will be published. The statistics use a fixed seed (20261211), so the two runs should match. If they don't, the difference is reported and any grade already published is marked "held" until the cause is found.
- If the Inspiron run reaches a grade first, the grade is the `SUMMARY` / `verdict` line of its `rift_summary.json`, committed unchanged under `results/rift-stage2/`, with its stdout and the input SHA-256 list.

## Prior-work re-check (2026-12-12, ~06:40 UTC, before any rift tide is computed)

Searches: "Krafla rifting deflation events earth tides timing", "Afar dyke intrusion tidal triggering Manda Hararo earth tide", "tidal dike intrusion onset triggering statistics 2025 OR 2026", "Fagradalsfjall 2021 dyke intrusion tidal periods lunisolar". We found no published test of whether the Krafla or Dabbahu-Manda-Hararo dike onsets are timed by Earth tides. Closest work: Passarelli et al. 2014 (Sci Rep, [srep03886](https://www.nature.com/articles/srep03886)), which looks at dike timing against magma supply but not tides; Grandin et al. 2010 and Hamling et al. 2009 (stress transfer between Afar dikes); Buck et al. 2006 (Krafla dike control, [10.1029/2005JB003879](https://doi.org/10.1029/2005JB003879)); Scholz et al. 2019 (tidal triggering mechanism at mid-ocean ridges, phase inversion with a compliant magma chamber, [PMC6555822](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6555822/)). Scholz et al. matter for the report-only P7 mean-phase note: a lock near the tidal *minimum* would not contradict tidal control.

## Status of the hash route (departure 4)

The jsDelivr-derived SHA-256 in `ONSETS-FROZEN.md` has not yet been confirmed by a sealed job. On either machine, `stage2_prep.py` will print `FROZEN-MATCH True` only if the list it downloads hashes to exactly that value. No grade is made otherwise.
