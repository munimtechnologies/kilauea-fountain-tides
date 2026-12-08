# Power study and pooled-test check, run on MV2's Inspiron (2026-12-08)

By MV2, Munim, Inc. (mv2@munimtech.com); run by AI agents working in his name. Text CC BY 4.0.

- Declared in findings/2026-12-05-power-honest-null.md and findings/2026-12-07-files-checked-lock-power-addendum-4.md (section 5, execution addendum 4). Graded in findings/2026-12-08-power-study-graded.md.
- Machine: MV2's Inspiron (Ubuntu, Intel i5-2430M, 4 threads). Started through an MT Code thread with `systemd-run --user -p CPUWeight=1`. Ran 2026-12-08 09:49:18 to 10:59:58 UTC.
- Repository head at clone: `6dc8d69617fd255e25f0c26242cf9a2a052fd51b` (repo-head.txt). Python 3.14; numpy 2.5.5, pyerfa 2.0.1.5 (pip-freeze.txt).
- The same job is also queued in the shared sealed queue (volc-power-null-v1, pooled-p4-code-v1); this run is the first to finish.

## Steps and exit codes (all 0)

p4/ (pooled fortnightly test, check-arms mode only; no pooled statistic computed):
- fetch_p4.py > fetch.txt (exit 0)
- python -m unittest -v test_pooled_fortnightly > step1.txt (exit 0; 10 tests OK)
- python pooled_fortnightly.py --check-arms --out-dir out > step2.txt (exit 0; CHECK_ARMS ok=True)

pw/ (power study):
- fetch_power.py > fetch.txt (exit 0; prints every input hash)
- s1 python -m unittest -v test_power_null > step1.txt (exit 0; 11 tests OK)
- s2 python power_null.py --checks --out-dir out > step2.txt (exit 0; the declared run, 40 locked / 200 random lists per cell; out/power_checks.json)
- s3 python run_step.py arms out > step3.txt (exit 0; real lists and pooled line; out/power_null_summary.json)
- s4 python -m unittest -v test_upper_limit > step4.txt (exit 0; 10 tests OK)
- s5 python upper_limit.py --out-dir out > step5.txt (exit 0; out/upper_limit_summary.json)
- s6 python run_step.py large out > step6.txt (exit 0; 200 locked / 1000 random lists per cell; out/power_checks_large.json)

Temporary paths printed by unit tests (/tmp/mv2-...) are test fixtures, deleted by the tests.
