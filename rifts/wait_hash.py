#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
# Written by AI agents working in MV2's name.
"""Stage-1 freeze helper for arm A5 (rifts/PREREG-RIFTS.md): wait until the public copy of
rifts/rift_onsets.csv on main equals the local file, then print its SHA-256 and the line to put
into rifts/ONSETS-FROZEN.md. Also checks the local list against the format rules of rift_tides.py
(header, ids, episodes, time format, day rows at 12:00Z, precisions, 12 h declustering) and prints
the P6/P7 counts. Computes no tide. Standard library only.

  python wait_hash.py --local rift_onsets.csv --tries 18 --wait 600
Exit: 0 match, 1 public differs at the last try, 2 public never fetched, 4 local list invalid.
"""
import argparse
import csv
import hashlib
import io
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

RAW = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/%s/rifts/rift_onsets.csv"
CSV_HEADER = ["event_id", "episode", "onset_utc", "precision", "source", "note"]
PRECISIONS = ("minute", "hour", "day")
PHASE_PRECISIONS = ("minute", "hour")
TIME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})Z$")
EPISODES = {
    "krafla": (datetime(1975, 12, 1, tzinfo=timezone.utc), datetime(1984, 12, 31, 23, 59, tzinfo=timezone.utc)),
    "manda_hararo": (datetime(2005, 9, 1, tzinfo=timezone.utc), datetime(2010, 12, 31, 23, 59, tzinfo=timezone.utc)),
}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def check_list(data):
    """Return (problems, rows) for the bytes of an onset list."""
    problems, rows = [], []
    text = data.decode("utf-8")
    if text.startswith("﻿"):
        problems.append("BOM at start")
    rd = csv.DictReader(io.StringIO(text, newline=""))
    if rd.fieldnames != CSV_HEADER:
        return ["header %r" % (rd.fieldnames,)], []
    seen = set()
    for i, d in enumerate(rd, start=2):
        if None in d or any(v is None for v in d.values()):
            problems.append("line %d: wrong number of fields" % i)
            continue
        eid = d["event_id"].strip()
        if not eid or eid in seen:
            problems.append("line %d: empty or repeated id %r" % (i, eid))
        seen.add(eid)
        ep = d["episode"].strip()
        if ep not in EPISODES:
            problems.append("line %d: episode %r" % (i, ep))
            continue
        m = TIME_RE.match(d["onset_utc"].strip())
        if not m:
            problems.append("line %d: time %r" % (i, d["onset_utc"]))
            continue
        y, mo, da, hh, mi = (int(x) for x in m.groups())
        utc = datetime(y, mo, da, hh, mi, tzinfo=timezone.utc)
        prec = d["precision"].strip()
        if prec not in PRECISIONS:
            problems.append("line %d: precision %r" % (i, prec))
        if prec == "day" and (hh, mi) != (12, 0):
            problems.append("line %d: day row not at 12:00Z" % i)
        if not d["source"].strip():
            problems.append("line %d: empty source" % i)
        lo, hi = EPISODES[ep]
        if not lo <= utc <= hi:
            problems.append("line %d: outside episode" % i)
        rows.append((eid, ep, utc, prec))
    by_ep = {}
    for r in rows:
        by_ep.setdefault(r[1], []).append(r)
    for ep, rs in by_ep.items():
        rs.sort(key=lambda r: r[2])
        for a, b in zip(rs, rs[1:]):
            if b[2] - a[2] < timedelta(hours=12):
                problems.append("%s starts less than 12 h after %s" % (b[0], a[0]))
    return problems, rows


def fetch(url, timeout=60):
    req = urllib.request.Request(url + "?t=%d" % time.time(),
                                 headers={"User-Agent": "mv2-compete", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--local", default="rift_onsets.csv")
    ap.add_argument("--ref", default="main")
    ap.add_argument("--tries", type=int, default=18)
    ap.add_argument("--wait", type=int, default=600, help="seconds between tries")
    a = ap.parse_args(argv)
    with open(a.local, "rb") as f:
        data = f.read()
    local = sha256_bytes(data)
    problems, rows = check_list(data)
    n_p6 = len(rows)
    n_p7 = sum(1 for r in rows if r[3] in PHASE_PRECISIONS)
    eps = {ep: sum(1 for r in rows if r[1] == ep) for ep in EPISODES}
    print("LOCAL bytes=%d lines=%d crlf=%s SHA-256 %s" % (len(data), data.count(b"\n"), b"\r\n" in data, local))
    print("LIST rows=%d krafla=%d manda_hararo=%d P6_n=%d P7_n=%d problems=%d" % (
        n_p6, eps["krafla"], eps["manda_hararo"], n_p6, n_p7, len(problems)))
    for p in problems:
        print("PROBLEM %s" % p)
    if problems:
        return 4
    last_public = None
    for t in range(1, a.tries + 1):
        try:
            pub = fetch(RAW % a.ref)
            last_public = sha256_bytes(pub)
            print("TRY %d PUBLIC %s bytes=%d SHA-256 %s" % (t, a.ref, len(pub), last_public), flush=True)
            if last_public == local:
                print("MATCH True")
                print("FROZEN-LINE SHA-256 %s" % local)
                return 0
        except Exception as e:  # noqa: BLE001
            print("TRY %d PUBLIC not fetched: %s" % (t, type(e).__name__), flush=True)
        if t < a.tries:
            time.sleep(a.wait)
    print("MATCH False (last public %s)" % last_public)
    return 1 if last_public else 2


if __name__ == "__main__":
    sys.exit(main())
