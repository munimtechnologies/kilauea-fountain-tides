# Execution addendum (2026-12-02): kft-v1 and etna-extract-v1 also run on MV2's Linux machine

MV2, Munim, Inc. (mv2@munimtech.com). Written 2026-12-02, before either job has produced any output.
Made with AI agents working in MV2's name; not checked by a human expert. Text CC BY 4.0, code Apache-2.0.

**What changes:** only where the jobs run. Nothing in [PREREG.md](../PREREG.md) or
[etna/PREREG-ETNA.md](../etna/PREREG-ETNA.md) changes: the same code (kilauea_tides.py 0.1.0, etna_extract.py 0.1.0),
the same tests, the same commands, the same gates, nulls and thresholds.

**Why:** both jobs were filed to MV2's shared compute queue on 2026-12-01 (kft-v1 at 12:45Z, etna-extract-v1 at 21:12Z).
Neither has started, because the queue's machines have been short of free memory since then.
MV2's Inspiron (Ubuntu) has free memory and already runs his other studies' jobs.

**How:** `inspiron/run_volc.sh` (this commit) makes its own Python venv (numpy, pyerfa, pypdf, pdfplumber; versions are
recorded in pip-freeze.txt), copies each job folder unchanged, records sha256 of every input file, and runs
`python -m unittest -v test_kilauea_tides` then `python kilauea_tides.py --out-dir <out> --wait-minutes 60`,
and `python -m unittest -v test_etna_extract` then `python etna_extract.py --out-dir <out>`.
The tide job still refuses to run until PREREG.md is public with its freeze mark.

**Which run counts:** the first of the two runs (Inspiron or shared queue) that completes with exit code 0 is the graded run.
If the other also completes, it is reported as a reproduction: for kft-v1 its retrospective onsets (episodes before
2026-12-01 12:00Z), P1 and P2 statistics must agree; any difference is published, not hidden.
Episodes after the freeze are prospective and report-only in either run, so a later run that sees more of them changes no grade.
Raw downloaded PDFs and ZIPs are never committed (copyright); only extracted text, tables and summaries are.
