#!/bin/bash
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
# Written by AI agents working in MV2's name.
# kilauea-fountain-tides, arm A5 (rift dikes), stage 2 on MV2's Inspiron (Ubuntu), lowest CPU priority.
# Declared before it runs in findings/2026-12-12-rift-stage2-inspiron.md (departure 5): the sealed
# job rift-stage2-v1 waited 3.5 h+ for memory on the other machines, so the same steps run here.
# Creates only $HOME/mv2-jobs/rift-stage2-1212. Reuses read-only the venv of
# $HOME/mv2-jobs/volc-power-1208 if it has numpy + pyerfa, else makes its own venv inside $J.
# Steps (same as the sealed job): offline tests of stage2_prep.py; stage2_prep.py (downloads the
# code pinned at 2a042bef, checks rift_tides.py == freeze commit 97214bdd and == jsDelivr's SHA-256,
# downloads the public onset list, checks main == pin == jsDelivr, waits for ONSETS-FROZEN.md to
# carry the same SHA-256); only then fetch_deps.py, the rift_tides unit tests and the graded run.
set -u
J=$HOME/mv2-jobs/rift-stage2-1212
SRC=$HOME/mv2-jobs/volc-power-1208
NOTE=findings/2026-12-12-rift-stage2-inspiron.md
mkdir -p "$J/w/out" && cd "$J/w" || exit 1
date -u > out/STARTED.txt
ok=0
for i in 1 2 3 4 5 6 7 8; do
  rm -rf "$J/repo"
  git clone -q https://github.com/munimtechnologies/kilauea-fountain-tides "$J/repo"
  if [ -f "$J/repo/$NOTE" ] && [ -f "$J/repo/rifts/ONSETS-FROZEN.md" ]; then ok=1; break; fi
  echo "try $i $(date -u +%H:%M): departure note not public yet" >> out/wait.txt
  sleep 900
done
if [ "$ok" -ne 1 ]; then echo NOTE-MISSING > out/DONE.txt; exit 2; fi
git -C "$J/repo" rev-parse HEAD > out/repo-head.txt
cp "$J/repo/rifts/stage2_prep.py" "$J/repo/rifts/test_stage2_prep.py" . || { echo PREP-FILES-MISSING > out/DONE.txt; exit 2; }
if [ -x "$SRC/.venv/bin/python" ] && "$SRC/.venv/bin/python" -c "import numpy, erfa" 2>/dev/null; then
  PY="$SRC/.venv/bin/python"; echo "venv reuse $SRC/.venv" > out/venv.txt
else
  python3 -m venv "$J/.venv" && "$J/.venv/bin/pip" install -q numpy pyerfa > out/pip.txt 2>&1
  PY="$J/.venv/bin/python"; echo "venv new $J/.venv" > out/venv.txt
fi
"$PY" -c "import sys, numpy, erfa; print(sys.version.split()[0], 'numpy', numpy.__version__, 'pyerfa', erfa.__version__)" >> out/venv.txt 2>&1
run() { n=$1; shift; "$@" > "out/$n.txt" 2>&1; echo $? > "out/${n}_exit.txt"; }
run s0 "$PY" -m unittest -v test_stage2_prep
run prep "$PY" stage2_prep.py --tries 3 --wait 300
if grep -q '^FROZEN-MATCH True' out/prep.txt; then
  run deps "$PY" fetch_deps.py
  run s1 "$PY" -m unittest -v test_rift_tides
  if [ "$(cat out/deps_exit.txt)" = 0 ] && [ "$(cat out/s1_exit.txt)" = 0 ]; then
    run rift "$PY" rift_tides.py --onsets rift_onsets.csv --out-dir out/rift
  else
    echo "STAGE2-NOT-RUN: fetch_deps or unit tests failed" > out/rift.txt
  fi
else
  echo "STAGE2-NOT-RUN: prep did not give FROZEN-MATCH True" > out/rift.txt
fi
sha256sum ./*.py ./*.csv > out/inputs-sha256.txt 2>&1
date -u > out/DONE.txt
