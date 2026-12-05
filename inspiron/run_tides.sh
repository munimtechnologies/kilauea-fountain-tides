#!/usr/bin/env bash
# Apache-2.0. MV2, Munim, Inc.
# Mirror run of the two queued stage-2 tide jobs (etna-tides-v2, hist-tides-v1) on MV2's
# own Linux machine, per findings/2026-12-04-execution-addendum-inspiron-2.md.
# Same frozen code, same inputs, same commands as the sealed-queue jobs; only the machine
# differs. It computes nothing new: etna_tides.py and hist_tides.py re-check the frozen
# hashes themselves before any tidal quantity is computed.
# Usage: bash run_tides.sh [base-dir]      (default: ~/mv2-jobs/volc-tides)
set -u
B="${1:-$HOME/mv2-jobs/volc-tides}"
REPO=https://github.com/munimtechnologies/kilauea-fountain-tides
PIN=17185d76d3f8f5e968eaf1f62982b648b6168a8a   # kilauea_tides.py 0.1.0, the commit both queued jobs pin
mkdir -p "$B" && cd "$B" || exit 2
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

stage () {  # name  srcdir  onsets.csv  test-module  main-script  [extra args for the main script]
  local name=$1 src=$2 csv=$3 test=$4 main=$5; shift 5
  local W="$B/$name"
  rm -rf "$W" && mkdir -p "$W/out" && cd "$W" || return 1
  cp "$B/repo/$src/$main" "$B/repo/$src/$test.py" "$B/repo/$src/$csv" "$B/repo/$src/ONSETS-FROZEN.md" .
  cp "$B/repo/results/kft-v1/kft_summary.json" kft_summary.json
  cp "$B/kilauea_tides_pinned.py" kilauea_tides.py
  cp "$B/repo/requirements.txt" requirements.txt
  sha256sum "$main" "$test.py" "$csv" ONSETS-FROZEN.md kft_summary.json kilauea_tides.py > inputs-sha256.txt
  date -u +%FT%TZ > STARTED.txt
  python -m unittest -v "$test" > unittest.txt 2>&1; echo $? > unittest_exit.txt
  python "$main" --out-dir out --kft-summary kft_summary.json "$@" > stdout.txt 2> stderr.txt; echo $? > exit.txt
  date -u +%FT%TZ > DONE.txt
  cd "$B" || return 1
}

# Exactly the queued jobs' run steps (compete/etna-tides/job.json, compete/hist-tides/job.json):
stage etna-tides-v2 etna etna_onsets.csv test_etna_tides etna_tides.py
stage hist-tides-v1 historical hist_onsets.csv test_hist_tides hist_tides.py --onsets hist_onsets.csv
date -u +%FT%TZ > DONE.txt
echo "etna-tides-v2: unittest exit $(cat etna-tides-v2/unittest_exit.txt), main exit $(cat etna-tides-v2/exit.txt)"
echo "hist-tides-v1: unittest exit $(cat hist-tides-v1/unittest_exit.txt), main exit $(cat hist-tides-v1/exit.txt)"
