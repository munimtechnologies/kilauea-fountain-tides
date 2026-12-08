# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Setup helper for the sealed job pooled-p4-code-v1 (kilauea-fountain-tides, test P4 of
iceland/PREREG-ICELAND.md section 5). Fetches next to this file the pinned tide model
kilauea_tides.py (commit 17185d76, the model every arm uses), the shared requirements, and the
three graded arm files. Prints the SHA-256 of each. Computes nothing tidal.
"""
import hashlib
import sys
import time
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/"
MAIN = BASE + "main/"
PIN = "17185d76d3f8f5e968eaf1f62982b648b6168a8a"

FILES = [
    (BASE + PIN + "/kilauea_tides.py", "kilauea_tides.py"),
    (MAIN + "requirements.txt", "requirements.txt"),
    (MAIN + "results/kft-v1/kft_onsets.csv", "kft_onsets.csv"),
    (MAIN + "results/etna-tides-v2/out/etna_onset_phases.csv", "etna_onset_phases.csv"),
    (MAIN + "results/hist-tides-v1/out/hist_onset_phases.csv", "hist_onset_phases.csv"),
]
EXPECTED = {
    "kilauea_tides.py": "fac6b6992b52c9cebf793d042609ccac9001b7aac00369192ec5196c83f1a6d5",
    "requirements.txt": "5a02d03868a4418635df8b2d999ee785d8606be8984ab0bcfdd90d289618493a",
}


def get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url + "?t=%d" % time.time(),
                                         headers={"User-Agent": "mv2-compete", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001  network trouble: retry
            last = e
            time.sleep(10 * (i + 1))
    raise RuntimeError("%s: %s" % (url, last))


def main():
    for url, dst in FILES:
        data = get(url)
        with open(dst, "wb") as f:
            f.write(data)
        h = hashlib.sha256(data).hexdigest()
        tag = ""
        if dst in EXPECTED:
            tag = " HASH_OK" if EXPECTED[dst] == h else " HASH_DIFFERS expected %s" % EXPECTED[dst]
        print("GOT %s %d bytes sha256 %s%s" % (dst, len(data), h, tag), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
