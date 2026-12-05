#!/usr/bin/env bash
# Apache-2.0. MV2, Munim, Inc.
# Execution addendum 3 (findings/2026-12-05-power-honest-null.md, section 5).
# Stage A: mirror run of the queued sealed job iceland-tides-code-v1 (same commands).
# Stage B: report-only power/power_null.py: unit tests, synthetic power/size checks, and the
#          real-list report on the Kilauea file in this repo plus the Etna and historical output
#          files that inspiron/run_tides.sh left on this machine (read only; never modified).
# Usage: bash run_power.sh [base-dir] [run_tides-dir]
#        defaults: ~/mv2-jobs/volc-power   ~/mv2-jobs/volc-tides
set -u
B="${1:-$HOME/mv2-jobs/volc-power}"
T="${2:-$HOME/mv2-jobs/volc-tides}"
REPO=https://github.com/munimtechnologies/kilauea-fountain-tides
PIN=17185d76d3f8f5e968eaf1f62982b648b6168a8a   # kilauea_tides.py 0.1.0, pinned by every arm
mkdir -p "$B" && cd "$B" || exit 2
rm -f DONE.txt
date -u +%FT%TZ > STARTED.txt
{ uname -a; nproc; free -g; python3 --version; } > RUN-INFO.txt 2>&1
if [ ! -d repo/.git ]; then git clone -q "$REPO" repo || { echo CLONE_FAILED > DONE.txt; exit 3; }; fi
( cd repo && git fetch -q origin main && git checkout -q main && git reset -q --hard origin/main && git rev-parse HEAD ) > repo-head.txt
echo "repo HEAD $(cat repo-head.txt)" >> RUN-INFO.txt
if [ ! -x venv/bin/python ]; then python3 -m venv venv || { echo VENV_FAILED > DONE.txt; exit 4; }; fi
# shellcheck disable=SC1091
. venv/bin/activate
pip install -q --upgrade pip > /dev/null 2>&1
pip install -q -r repo/requirements.txt || { echo PIP_FAILED > DONE.txt; exit 5; }
pip freeze > pip-freeze.txt
( cd repo && git show "$PIN:kilauea_tides.py" ) > kilauea_tides_pinned.py || { echo PIN_FAILED > DONE.txt; exit 6; }

# ---- Stage A: exactly the queued job iceland-tides-code-v1 (compete/iceland-tides/job.json)
A="$B/iceland-tides-code-v1"
rm -rf "$A" && mkdir -p "$A/out" && cd "$A" || exit 7
cp "$B/repo/iceland/iceland_tides.py" "$B/repo/iceland/test_iceland_tides.py" "$B/repo/iceland/fetch_deps.py" .
date -u +%FT%TZ > STARTED.txt
python fetch_deps.py > fetch_deps.txt 2>&1; echo $? > fetch_exit.txt
sha256sum iceland_tides.py test_iceland_tides.py fetch_deps.py etna_tides.py kilauea_tides.py requirements.txt > inputs-sha256.txt 2>&1
python -m unittest -v test_iceland_tides > unittest.txt 2>&1; echo $? > unittest_exit.txt
python iceland_tides.py --selftest --out-dir out > selftest.txt 2>&1; echo $? > selftest_exit.txt
python iceland_tides.py --lock-power --out-dir out > lockpower.txt 2>&1; echo $? > lockpower_exit.txt
python iceland_tides.py --phase-table 2026-12-06 2027-07-01 --out-dir out > phasetable.txt 2>&1; echo $? > phasetable_exit.txt
date -u +%FT%TZ > DONE.txt
cd "$B" || exit 8

# ---- Stage B: power_null (report only)
W="$B/power-null-v1"
rm -rf "$W" && mkdir -p "$W/out" && cd "$W" || exit 9
cp "$B/repo/power/power_null.py" "$B/repo/power/test_power_null.py" "$B/repo/etna/etna_tides.py" \
   "$B/repo/historical/hist_tides.py" "$B/repo/iceland/iceland_tides.py" .
cp "$B/kilauea_tides_pinned.py" kilauea_tides.py
cp "$B/repo/results/kft-v1/kft_onsets.csv" kft_onsets.csv
ARGS=(--kilauea kft_onsets.csv)
if [ -f "$T/etna-tides-v2/out/etna_onset_phases.csv" ]; then
  cp "$T/etna-tides-v2/out/etna_onset_phases.csv" . && ARGS+=(--etna etna_onset_phases.csv)
fi
if [ -f "$T/hist-tides-v1/out/hist_onset_phases.csv" ]; then
  cp "$T/hist-tides-v1/out/hist_onset_phases.csv" . && ARGS+=(--historical hist_onset_phases.csv)
fi
sha256sum ./*.py ./*.csv > inputs-sha256.txt
date -u +%FT%TZ > STARTED.txt
python -m unittest -v test_power_null > unittest.txt 2>&1; echo $? > unittest_exit.txt
python power_null.py --checks --out-dir out > checks_stdout.txt 2> checks_stderr.txt; echo $? > checks_exit.txt
python power_null.py --out-dir out "${ARGS[@]}" > stdout.txt 2> stderr.txt; echo $? > exit.txt
date -u +%FT%TZ > DONE.txt
cd "$B" || exit 10
date -u +%FT%TZ > DONE.txt
echo "iceland-tides-code-v1: fetch $(cat iceland-tides-code-v1/fetch_exit.txt) unittest $(cat iceland-tides-code-v1/unittest_exit.txt) selftest $(cat iceland-tides-code-v1/selftest_exit.txt) lockpower $(cat iceland-tides-code-v1/lockpower_exit.txt) phasetable $(cat iceland-tides-code-v1/phasetable_exit.txt)"
echo "power-null-v1: unittest $(cat power-null-v1/unittest_exit.txt) checks $(cat power-null-v1/checks_exit.txt) arms $(cat power-null-v1/exit.txt)"
