# Run information: Iceland stage 2, pooled test P4, report-only companions

By MV2, Munim, Inc. (mv2@munimtech.com). Prepared by AI agents working in his name. Licence: CC BY 4.0.

- Machine: MV2's Inspiron (Ubuntu, i5-2430M), lowest CPU weight (`systemd-run --user -p CPUWeight=1`, unit `mv2-iceland-stage2`).
- Repository state: fresh clone at commit `dcabf81e9471ca7f0c97172143c3296299dbcc31` (`repo-head.txt`), the commit that froze the onset list (2026-12-09 00:29:00 UTC).
- Started 2026-12-09 00:35:25 UTC (`STARTED.txt`), finished 01:31:17 UTC (`DONE.txt`).
- Python environment and pinned code: the virtual environment and flat copies used for the 2026-12-08 power study (`results/power-null-inspiron-1208/`: numpy, pyerfa; `kilauea_tides.py` 0.1.0 at commit 17185d76, `etna_tides.py`, `hist_tides.py`, `power_null.py` 0.1.0), plus `iceland/iceland_tides.py`, `iceland/parks_first.py`, `iceland/iceland_onsets.csv`, `iceland/ONSETS-FROZEN.md` and `power/pooled_fortnightly.py` from the clone.

Steps, in order (every exit code 0, in `s*_exit.txt`):

| Step | Command | Output |
|---|---|---|
| s1 | `python -m unittest -v test_iceland_tides test_parks_first` | `s1.txt` (17 tests OK) |
| s2 (graded) | `python iceland_tides.py --onsets iceland_onsets.csv --out-dir out/ice` | `s2.txt`, `ice/iceland_summary.json`, `ice/iceland_onset_phases.csv` |
| s3 (graded) | `python pooled_fortnightly.py --out-dir out/p4` | `s3.txt`, `p4/pooled_fortnightly_summary.json` |
| s4 (report only) | `python power_null.py --kilauea kft_onsets.csv --etna etna_onset_phases.csv --historical hist_onset_phases.csv --iceland out/ice/iceland_onset_phases.csv --out-dir out/pn` | `s4.txt`, `pn/power_null_summary.json` |
| s5 (report only) | `python parks_first.py --onsets iceland_onsets.csv --out-dir out/pf` | `s5.txt`, `pf/parks_first_summary.json` |

The files here are the run's output folder copied unchanged. Grading: `findings/2026-12-09-iceland-graded.md`.

The latitude map in `results/blindmap-1208/` ran on the same machine on 2026-12-08, 16:01:26 to 17:13:36 UTC, at commit `90f02efbe37ad383cf06842565a73df5fdee8953`: `python -m unittest -v test_blindmap` (`step1.txt`) and `python blindmap.py --out-dir out` (`step2.txt`, `blindmap.json`), both exit 0.
