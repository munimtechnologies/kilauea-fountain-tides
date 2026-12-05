# Execution addendum 2 (2026-12-04): the stage-2 tide jobs may also run on MV2's own Linux machine

MV2, Munim, Inc. Written 2026-12-04 ~23:50 UTC by AI agents working in MV2's name, before either job has produced any output; no human expert has checked it. Text CC BY 4.0, code Apache-2.0.

## What this changes
Only where the code runs. The two stage-2 jobs of Line A are queued in the shared sealed-compute queue and have not started because the queue's machines have no free memory:

| job | queued (UTC) | code | inputs |
|---|---|---|---|
| etna-tides-v2 | 2026-12-04 02:37 | etna/etna_tides.py (frozen 2026-12-02), kilauea_tides.py @ 17185d76 | etna/etna_onsets.csv (ONSETS-FROZEN.md, ebb37513...), results/kft-v1/kft_summary.json |
| hist-tides-v1 | 2026-12-04 19:58 | historical/hist_tides.py (frozen 2026-12-02), kilauea_tides.py @ 17185d76 | historical/hist_onsets.csv (ONSETS-FROZEN.md, 5dfc0ace...), results/kft-v1/kft_summary.json |

The same jobs will additionally be run on MV2's Ubuntu machine with `inspiron/run_tides.sh`, which clones this repository at its current head, builds its own Python environment from the top-level requirements.txt (numpy, pyerfa; versions logged in pip-freeze.txt), copies the frozen files unchanged, records a SHA-256 of every input, and runs exactly the queued jobs' commands:

```
python -m unittest -v test_etna_tides
python etna_tides.py --out-dir out --kft-summary kft_summary.json
python -m unittest -v test_hist_tides
python hist_tides.py --out-dir out --kft-summary kft_summary.json --onsets hist_onsets.csv
```

Nothing in the pre-registrations (etna/PREREG-ETNA.md, historical/PREREG-HISTORICAL.md), the code, the frozen onset lists, the gates, the nulls or the thresholds changes. Both scripts refuse to compute anything unless the frozen hash in the public ONSETS-FROZEN.md matches the list they are given.

## Which run counts
As in the 2026-12-02 addendum: the first run of each job that finishes with exit code 0 is the one graded against its pre-registration. If the other run also finishes, it is a reproduction, and its summary is compared field by field (gates, R, mean cos 2E, the shift-null p-values, Schuster p); any difference is published, not hidden. The results of whichever run is graded are committed under results/etna-tides-v2/ and results/hist-tides-v1/ with their stdout, stderr, unit-test output and input hashes.
