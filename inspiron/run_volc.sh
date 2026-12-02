#!/usr/bin/env bash
# run_volc.sh -- Apache-2.0 -- MV2, Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name; not checked by a human expert.
#
# Runs two queued jobs of github.com/munimtechnologies/kilauea-fountain-tides on the Inspiron,
# exactly as their compete job.json files specify (same code, same commands), because the shared
# compete queue has been blocked by memory since 2026-12-01:
#   kft-v1           : python -m unittest -v test_kilauea_tides ; python kilauea_tides.py --out-dir OUT --wait-minutes 60
#   etna-extract-v1  : python -m unittest -v test_etna_extract  ; python etna_extract.py --out-dir OUT
# Execution addendum: findings/2026-12-02-execution-addendum-inspiron.md in that repo.
# Writes only inside $B. Creates its own venv in $B/venv (numpy, pyerfa, pypdf, pdfplumber).
# Resumable: a job whose results/<name>/exit.txt exists is skipped.
set -u
B="$HOME/mv2-jobs/volc"
LOG="$B/run.log"
mkdir -p "$B/results"
cd "$B" || exit 1
log() { echo "$(date -u +%FT%TZ) $*" >> "$LOG"; }
exec 9>"$B/run.lock"
if ! flock -n 9; then log "another run_volc.sh holds the lock; exiting"; exit 0; fi
log "run_volc.sh start (pid $$)"

V="$B/venv"
if [ ! -x "$V/bin/python" ]; then
  for base in python3.12 python3 "$HOME/mv2-jobs/icr-2026-11-29/venv312/bin/python"; do
    if command -v "$base" >/dev/null 2>&1 || [ -x "$base" ]; then
      if "$base" -m venv "$V" >> "$LOG" 2>&1; then log "venv created with $base"; break; fi
      rm -rf "$V"
    fi
  done
fi
if [ ! -x "$V/bin/python" ]; then
  log "SETUP FAILED: could not create a venv"; date -u +%FT%TZ > "$B/SETUP-FAILED.txt"; exit 2
fi
PY="$V/bin/python"
if ! "$PY" -c "import numpy, erfa, pypdf, pdfplumber" 2>/dev/null; then
  "$PY" -m pip install --quiet --upgrade pip >> "$LOG" 2>&1
  if ! "$PY" -m pip install --quiet "numpy>=1.24" "pyerfa>=2.0.1" "pypdf>=4.0" "pdfplumber>=0.10" >> "$LOG" 2>&1; then
    log "SETUP FAILED: pip install"; date -u +%FT%TZ > "$B/SETUP-FAILED.txt"; exit 2
  fi
fi
"$PY" -V > "$B/python-version.txt" 2>&1
"$PY" -m pip freeze > "$B/pip-freeze.txt" 2>&1
uname -srm > "$B/host.txt"; nproc >> "$B/host.txt"; free -g >> "$B/host.txt"

run_job() {  # name srcdir testmodule main-command
  local name="$1" src="$2" tmod="$3" main="$4"
  local R="$B/results/$name" W="$B/work/$name"
  if [ -f "$R/exit.txt" ]; then log "skip $name (done, exit $(cat "$R/exit.txt"))"; return; fi
  rm -rf "$R" "$W"; mkdir -p "$R/out" "$W"
  cp -r "$B/jobs/$src/." "$W/"
  ( cd "$W" && find . -type f | sort | xargs -d '\n' sha256sum ) > "$R/inputs.sha256" 2>&1
  date -u +%FT%TZ > "$R/started.txt"
  log "start $name"
  local rc=0 i=0
  for cmd in "\"$PY\" -m unittest -v $tmod" "$main --out-dir \"$R/out\""; do
    i=$((i+1))
    echo "[$i] ${cmd//"$HOME"/"~"}" >> "$R/steps.txt"
    ( cd "$W" && timeout 150m nice -n 19 bash -c "$cmd" ) > "$R/step$i.stdout.txt" 2> "$R/step$i.stderr.txt"
    rc=$?; echo "$rc" > "$R/step$i.exit.txt"
    [ "$rc" -ne 0 ] && break
  done
  date -u +%FT%TZ > "$R/finished.txt"; echo "$rc" > "$R/exit.txt"
  log "end $name rc=$rc"
}

run_job "kft-v1" "kft" "test_kilauea_tides" "\"$PY\" kilauea_tides.py --wait-minutes 60"
run_job "etna-extract-v1" "etna" "test_etna_extract" "\"$PY\" etna_extract.py"

( cd "$B/results" && find . -type f -not -path "*/out/raw/*" | sort | xargs -d '\n' sha256sum ) > "$B/SHA256SUMS.txt" 2>&1
date -u +%FT%TZ > "$B/DONE.txt"
log "all done"
