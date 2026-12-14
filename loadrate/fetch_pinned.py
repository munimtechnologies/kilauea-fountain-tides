#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
"""Fetch pinned files of munimtechnologies/kilauea-fountain-tides and check
each file's SHA-256 against the jsDelivr listing of the same commit.

Prints one PIN line per file, then FETCH-OK <n> if every hash matches,
else FETCH-FAILED and exit code 1.
"""
import argparse
import base64
import hashlib
import json
import os
import sys
import time
import urllib.request

REPO = "munimtechnologies/kilauea-fountain-tides"
COMMIT = "ddae432c"  # graded A5 commit (2026-12-14); resolved to the full SHA below
FILES = [
    "power/upper_limit.py",
    "results/kft-v1/kft_onsets.csv",
    "results/kft-v1/kft_phase_table_2026-12.csv",
    "results/etna-tides-v2/out/etna_onset_phases.csv",
    "results/hist-tides-v1/out/hist_onset_phases.csv",
    "results/iceland-stage2-sealed/out/ice/iceland_onset_phases.csv",
    "results/rift-stage2/rift_onset_phases.csv",
    "results/rift-stage2/rift_summary.json",
    "results/power-null-inspiron-1208/pw/out/upper_limit_summary.json",
]


def get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "kft-loadrate/0.1"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # network hiccup: retry
            last = e
            time.sleep(5 * (i + 1))
    raise RuntimeError("fetch failed %s: %s" % (url, last))


def sha256_b64(data):
    return base64.b64encode(hashlib.sha256(data).digest()).decode("ascii")


def listing_hashes(listing):
    out = {}
    for f in listing.get("files", []):
        out[str(f.get("name", "")).lstrip("/")] = f.get("hash")
    return out


def resolve_commit(short):
    try:
        data = json.loads(get("https://api.github.com/repos/%s/commits/%s" % (REPO, short)))
        sha = data.get("sha", "")
        if sha.startswith(short):
            return sha
    except Exception as e:
        print("RESOLVE-WARN %s" % e)
    return short


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", required=True)
    ap.add_argument("--commit", default=COMMIT)
    a = ap.parse_args(argv)
    os.makedirs(a.dest, exist_ok=True)
    sha = resolve_commit(a.commit)
    print("COMMIT %s" % sha)
    listing = json.loads(get("https://data.jsdelivr.com/v1/packages/gh/%s@%s?structure=flat" % (REPO, sha)))
    want = listing_hashes(listing)
    ok = 0
    for path in FILES:
        data = get("https://raw.githubusercontent.com/%s/%s/%s" % (REPO, sha, path))
        got = sha256_b64(data)
        match = (want.get(path) == got)
        print("PIN %s sha256=%s bytes=%d MATCH %s" % (path, hashlib.sha256(data).hexdigest(), len(data), match))
        if not match:
            continue
        with open(os.path.join(a.dest, os.path.basename(path)), "wb") as fh:
            fh.write(data)
        ok += 1
    if ok == len(FILES):
        print("FETCH-OK %d" % ok)
        return 0
    print("FETCH-FAILED %d of %d matched" % (ok, len(FILES)))
    return 1


if __name__ == "__main__":
    sys.exit(main())
