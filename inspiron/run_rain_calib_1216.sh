#!/bin/bash
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
# Written by AI agents working in MV2's name.
# Runs two small CPU jobs on MV2's Inspiron (Ubuntu) at lowest CPU priority, because the same
# sealed jobs (kilauea-rain-v1, eruption-seasonality-calib-v1) wait for memory on the other machines:
#  1. Line R, kilauea-fountain-tides/rain (pre-registered in rain/PREREG-RAIN.md; standard library only)
#  2. eruption-seasonality analysis/calib.py (POST-HOC, report only; needs numpy)
# Creates only $HOME/mv2-jobs/rain-calib-1216. Reuses read-only the venv of
# $HOME/mv2-jobs/volc-power-1208 if it has numpy, else makes its own venv inside $J.
set -u
J=$HOME/mv2-jobs/rain-calib-1216
SRC=$HOME/mv2-jobs/volc-power-1208
mkdir -p "$J/out" && cd "$J" || exit 1
date -u > out/STARTED.txt
ok=0
for i in 1 2 3 4 5 6 7 8; do
  rm -rf "$J/kft" "$J/es"
  git clone -q https://github.com/munimtechnologies/kilauea-fountain-tides "$J/kft"
  git clone -q https://github.com/munimtechnologies/eruption-seasonality "$J/es"
  if [ -f "$J/kft/rain/PREREG-RAIN.md" ] && [ -f "$J/es/analysis/calib.py" ]; then ok=1; break; fi
  echo "try $i $(date -u +%H:%M): files not public yet" >> out/wait.txt
  sleep 900
done
if [ "$ok" -ne 1 ]; then echo FILES-MISSING > out/DONE.txt; exit 2; fi
echo "kft $(git -C "$J/kft" rev-parse HEAD) es $(git -C "$J/es" rev-parse HEAD)" > out/repo-heads.txt
# 1. rain (python3 standard library)
mkdir -p "$J/rain" && cp "$J/kft/rain/rain_test.py" "$J/kft/rain/test_rain_test.py" "$J/kft/rain/PREREG-RAIN.md" "$J/kft/episodes_transcribed.csv" "$J/rain/"
cd "$J/rain" || exit 1
python3 --version > "$J/out/python.txt" 2>&1
run_r() { n=$1; shift; "$@" > "$J/out/$n.txt" 2>&1; echo $? > "$J/out/${n}_exit.txt"; }
run_r rain_tests python3 -m unittest -v test_rain_test
if [ "$(cat "$J/out/rain_tests_exit.txt")" = 0 ]; then
  run_r rain python3 rain_test.py --episodes episodes_transcribed.csv --out-dir "$J/out/rain" --prereg PREREG-RAIN.md
else
  echo "RAIN-NOT-RUN: unit tests failed" > "$J/out/rain.txt"
fi
# 2. calib (numpy)
mkdir -p "$J/calib" && cp "$J/es/seasonality.py" "$J/es/analysis/calib.py" "$J/es/analysis/test_calib.py" "$J/calib/"
cd "$J/calib" || exit 1
if [ -x "$SRC/.venv/bin/python" ] && "$SRC/.venv/bin/python" -c "import numpy" 2>/dev/null; then
  PY="$SRC/.venv/bin/python"; echo "venv reuse $SRC/.venv" > "$J/out/venv.txt"
else
  python3 -m venv "$J/.venv" && "$J/.venv/bin/pip" install -q numpy > "$J/out/pip.txt" 2>&1
  PY="$J/.venv/bin/python"; echo "venv new $J/.venv" > "$J/out/venv.txt"
fi
run_r calib_tests "$PY" -m unittest -v test_calib
if [ "$(cat "$J/out/calib_tests_exit.txt")" = 0 ]; then
  run_r calib "$PY" calib.py --out-dir "$J/out/calib"
else
  echo "CALIB-NOT-RUN: unit tests failed" > "$J/out/calib.txt"
fi
cd "$J" && sha256sum rain/*.py rain/*.md rain/*.csv calib/*.py > out/inputs-sha256.txt 2>&1
date -u > out/DONE.txt
