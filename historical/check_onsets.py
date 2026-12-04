#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
"""check_onsets.py -- stage-1 bookkeeping check of historical/hist_onsets.csv.

Prints the file's SHA-256 (for ONSETS-FROZEN.md) and checks the list's own arithmetic:
columns, sequences, precisions, start_utc == start_hst + 10 h, rows sorted in time within
each sequence, and how many rows the pre-registered 12-h declustering would drop.
It computes NO tidal or lunar quantity of any kind. Standard library only.

Usage: python -I check_onsets.py path/to/hist_onsets.csv
"""
import csv
import hashlib
import sys
from datetime import datetime, timedelta

NEED = ["sequence", "episode", "start_hst", "start_utc", "precision", "source",
        "source_row", "note", "max_height_m"]


def main(path):
    raw = open(path, "rb").read()
    print("SHA256 %s bytes=%d LF=%d CRLF=%d" % (hashlib.sha256(raw).hexdigest(), len(raw),
                                                raw.count(b"\n"), raw.count(b"\r\n")))
    rows = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
    problems = []
    hdr = list(rows[0].keys()) if rows else []
    if hdr != NEED:
        problems.append("header %r" % hdr)
    counts, prec, last, gaps, dropped = {}, {}, {}, {}, {}
    for i, r in enumerate(rows, start=2):
        s, p = r["sequence"], r["precision"]
        counts[s] = counts.get(s, 0) + 1
        prec[(s, p)] = prec.get((s, p), 0) + 1
        if None in r or any(v is None for v in r.values()):
            problems.append("line %d: wrong number of fields" % i)
            continue
        try:
            h = datetime.strptime(r["start_hst"], "%Y-%m-%d %H:%M")
            u = datetime.strptime(r["start_utc"], "%Y-%m-%d %H:%M")
        except ValueError as e:
            problems.append("line %d: %s" % (i, e))
            continue
        if u - h != timedelta(hours=10):
            problems.append("line %d: utc-hst = %s" % (i, u - h))
        if s in last:
            d = (h - last[s]).total_seconds() / 3600.0
            if d <= 0:
                problems.append("line %d: not after previous row of %s" % (i, s))
            gaps.setdefault(s, []).append(d)
            if d < 12.0:
                dropped.setdefault(s, []).append(r["episode"])
        last[s] = h
        if r["max_height_m"].strip():
            float(r["max_height_m"])
    print("ROWS %d %s" % (len(rows), sorted(counts.items())))
    print("PRECISION %s" % sorted(("%s/%s" % k, v) for k, v in prec.items()))
    print("MIN_GAP_H %s" % sorted((s, round(min(g), 2)) for s, g in gaps.items()))
    print("DECLUSTER_12H_DROPS %s" % sorted(dropped.items()))
    print("PROBLEMS %d %s" % (len(problems), "; ".join(problems[:10])))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
