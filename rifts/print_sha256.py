# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Stage-1 freeze helper for arm A5: print the SHA-256 of the local rift_onsets.csv and of the public
copy at a given commit (or main), and whether they match. Writes nothing. Standard library only.

  python print_sha256.py --local rift_onsets.csv --ref <commit-or-main>
"""
import argparse
import hashlib
import sys
import time
import urllib.request

RAW = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/%s/rifts/rift_onsets.csv"


def fetch(url, tries=5):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url + "?t=%d" % time.time(),
                                         headers={"User-Agent": "mv2-compete", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(10 * (i + 1))
    raise RuntimeError("%s: %s" % (url, last))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--local", default="rift_onsets.csv")
    ap.add_argument("--ref", default="main")
    a = ap.parse_args(argv)
    with open(a.local, "rb") as f:
        data = f.read()
    local = hashlib.sha256(data).hexdigest()
    print("LOCAL rifts/rift_onsets.csv bytes=%d lines=%d SHA-256 %s" % (len(data), data.count(b"\n"), local))
    try:
        pub = fetch(RAW % a.ref)
    except Exception as e:  # noqa: BLE001
        print("PUBLIC not fetched: %s" % e)
        return 2
    public = hashlib.sha256(pub).hexdigest()
    print("PUBLIC %s bytes=%d SHA-256 %s" % (a.ref, len(pub), public))
    print("MATCH %s" % (local == public))
    return 0 if local == public else 1


if __name__ == "__main__":
    sys.exit(main())
