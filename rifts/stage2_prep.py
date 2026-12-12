#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
# Written by AI agents working in MV2's name.
"""Stage-2 preparation for arm A5 (rifts/PREREG-RIFTS.md), run inside a sealed job.

1. Downloads the arm's code from the pinned public commit PIN (rift_tides.py, test_rift_tides.py,
   fetch_deps.py) and checks rift_tides.py against the SHA-256 that jsDelivr lists for it.
2. Downloads rifts/rift_onsets.csv from main and from PIN; they must be byte-identical. Prints its
   SHA-256 (hex and base64) and checks the base64 against jsDelivr's index for PIN.
3. Waits until rifts/ONSETS-FROZEN.md is public on main and its hash (first 64-hex token after the
   first 'SHA-256', the rule rift_tides.py uses) equals the hash computed here.
Computes no tide. Exit 0 only if every check passes; the tide code runs only after exit 0.

  python stage2_prep.py --tries 12 --wait 600
"""
import argparse
import base64
import hashlib
import re
import sys
import time
import urllib.request

REPO = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/"
PIN = "2a042bef4d141a052b86080e0dbda797bad4e156"   # stage 1 complete (final list)
FREEZE_COMMIT = "97214bdd5d0e84302e3ec220a4029538943806c6"  # FROZEN 2026-12-11 RIFTS
CODE = ["rifts/rift_tides.py", "rifts/test_rift_tides.py", "rifts/fetch_deps.py"]
# SHA-256 (base64) listed by data.jsdelivr.com for commit PIN, read 2026-12-12.
JSD_B64 = {
    "rifts/rift_onsets.csv": "JnLiavoSDjT4HQ+8g6Nl4ypilIjb46A2Iyn0Nh7Te8Q=",
    "rifts/rift_tides.py": "HnKQo9LZd9gGAEjCd5xdZONki2HiMMcJhk9t4lfhRIU=",
}


def digests(data):
    d = hashlib.sha256(data).digest()
    return d.hex(), base64.b64encode(d).decode("ascii")


def frozen_hash(md_text):
    """First 64-hex token after the first 'SHA-256' (same rule as rift_tides.py)."""
    i = (md_text or "").find("SHA-256")
    if i < 0:
        return None
    m = re.search(r"\b([0-9a-f]{64})\b", md_text[i:])
    return m.group(1) if m else None


def fetch(url, tries=5, bust=False):
    last = None
    for i in range(tries):
        try:
            u = url + ("?t=%d" % time.time() if bust else "")
            req = urllib.request.Request(u, headers={"User-Agent": "mv2-compete", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001  network trouble: retry
            last = e
            time.sleep(10 * (i + 1))
    raise RuntimeError("%s: %s" % (url, last))


def main(argv=None, fetcher=fetch, sleep=time.sleep):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tries", type=int, default=12)
    ap.add_argument("--wait", type=int, default=600)
    a = ap.parse_args(argv)
    bad = 0
    for path in CODE:
        data = fetcher(REPO + PIN + "/" + path)
        with open(path.split("/")[-1], "wb") as f:
            f.write(data)
        hx, b64 = digests(data)
        want = JSD_B64.get(path)
        ok = (want is None) or (b64 == want)
        bad += 0 if ok else 1
        print("CODE %s bytes=%d sha256 %s b64 %s %s" % (path, len(data), hx, b64,
              "JSD_OK" if want and ok else ("JSD_DIFFERS" if want else "no-jsd-entry")), flush=True)
    frz = fetcher(REPO + FREEZE_COMMIT + "/rifts/rift_tides.py")
    same = frz == open("rift_tides.py", "rb").read()
    bad += 0 if same else 1
    print("CODE rift_tides.py identical to freeze commit %s: %s" % (FREEZE_COMMIT[:8], same), flush=True)
    pub_main = fetcher(REPO + "main/rifts/rift_onsets.csv", bust=True)
    pub_pin = fetcher(REPO + PIN + "/rifts/rift_onsets.csv")
    with open("rift_onsets.csv", "wb") as f:
        f.write(pub_main)
    hx, b64 = digests(pub_main)
    print("LIST main bytes=%d crlf=%s sha256 %s b64 %s" % (len(pub_main), b"\r\n" in pub_main, hx, b64), flush=True)
    print("LIST main==pin %s" % (pub_main == pub_pin), flush=True)
    print("LIST jsdelivr_b64_match %s" % (b64 == JSD_B64["rifts/rift_onsets.csv"]), flush=True)
    if pub_main != pub_pin or b64 != JSD_B64["rifts/rift_onsets.csv"]:
        bad += 1
    if bad:
        print("PREP failed: %d check(s); no tide computed" % bad, flush=True)
        return 2
    for t in range(1, a.tries + 1):
        try:
            md = fetcher(REPO + "main/rifts/ONSETS-FROZEN.md", tries=2, bust=True).decode("utf-8", "replace")
            fh = frozen_hash(md)
            print("TRY %d ONSETS-FROZEN.md hash %s" % (t, fh), flush=True)
            if fh == hx:
                print("FROZEN-MATCH True SHA-256 %s" % hx, flush=True)
                return 0
            if fh is not None:
                print("FROZEN-MATCH False: recorded %s, public list %s; no tide computed" % (fh, hx), flush=True)
                return 3
        except Exception as e:  # noqa: BLE001
            print("TRY %d ONSETS-FROZEN.md not public yet (%s)" % (t, type(e).__name__), flush=True)
        if t < a.tries:
            sleep(a.wait)
    print("FROZEN-MATCH missing after %d tries; no tide computed" % a.tries, flush=True)
    return 4


if __name__ == "__main__":
    sys.exit(main())
