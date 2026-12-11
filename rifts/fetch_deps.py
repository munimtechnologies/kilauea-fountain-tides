# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Setup helper for the sealed job rift-tides-tests (kilauea-fountain-tides, arm A5).

Fetches, next to this file, the three pinned modules rift_tides.py imports, from public commits of
github.com/munimtechnologies/kilauea-fountain-tides, and checks each against the SHA-256 the graded
runs used (printed by the sealed job iceland-stage2-v2 on 2026-12-09). Reads no onset list.
"""
import hashlib
import sys
import time
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/"
FREEZE = BASE + "dcabf81e9471ca7f0c97172143c3296299dbcc31/"
PIN = BASE + "17185d76d3f8f5e968eaf1f62982b648b6168a8a/"

FILES = [
    (PIN + "kilauea_tides.py", "kilauea_tides.py",
     "fac6b6992b52c9cebf793d042609ccac9001b7aac00369192ec5196c83f1a6d5"),
    (FREEZE + "historical/hist_tides.py", "hist_tides.py",
     "b8efa84ec5b4316d940b8bcfe57f22ae210912d51f65f651c12736b5c50f8a37"),
    (FREEZE + "power/power_null.py", "power_null.py",
     "56f681fcd362e36dd3871f6c642609149ac3ba509f122d00da9ce093f2a3ad6d"),
]


def get(url, tries=5):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "mv2-compete"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001  network trouble: retry
            last = e
            time.sleep(10 * (i + 1))
    raise RuntimeError("%s: %s" % (url, last))


def main():
    bad = 0
    for url, dst, want in FILES:
        data = get(url)
        with open(dst, "wb") as f:
            f.write(data)
        h = hashlib.sha256(data).hexdigest()
        ok = h == want
        bad += 0 if ok else 1
        print("GOT %s -> %s %d bytes sha256 %s %s" % (url.split("kilauea-fountain-tides/")[1], dst,
                                                     len(data), h, "HASH_OK" if ok else "HASH_DIFFERS"),
              flush=True)
    if bad:
        print("FETCH failed: %d pinned file(s) differ" % bad, flush=True)
        return 3
    print("FETCH done files=%d" % len(FILES), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
