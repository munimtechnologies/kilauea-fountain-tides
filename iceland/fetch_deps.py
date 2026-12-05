# Copyright 2026 MV2, Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
"""Setup helper for the iceland-tides jobs: fetch the frozen tide model (kilauea_tides.py at the pinned
commit 17185d76) and the frozen Etna-arm machinery (etna/etna_tides.py) next to iceland_tides.py,
and print their SHA-256. Reads no onset list and computes nothing tidal."""
import hashlib
import sys
import time
import urllib.request

MAIN = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/main/"
KT_PINNED = ("https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/"
             "17185d76d3f8f5e968eaf1f62982b648b6168a8a/kilauea_tides.py")
FILES = {MAIN + "etna/etna_tides.py": "etna_tides.py", KT_PINNED: "kilauea_tides.py",
         MAIN + "requirements.txt": "requirements.txt"}


def get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url + "?t=%d" % time.time(),
                                         headers={"User-Agent": "mv2-compete", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep(10 * (i + 1))
    raise RuntimeError("%s: %s" % (url, last))


def main():
    for url, dst in FILES.items():
        b = get(url)
        with open(dst, "wb") as f:
            f.write(b)
        print("GOT %s -> %s %d bytes sha256 %s" % (url.split("kilauea-fountain-tides/")[1], dst, len(b),
                                                  hashlib.sha256(b).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
