# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Setup helper for the sealed job iceland-stage2-v2 (kilauea-fountain-tides).

An independent rerun, on a second machine, of the Iceland stage 2, the pooled fortnightly test P4
and the report-only companions that were graded in findings/2026-12-09-iceland-graded.md.
Fetches, next to this file, exactly the files the graded run used: the repository at the freeze
commit dcabf81e (2026-12-09 00:29:00 UTC) and the pinned tide model kilauea_tides.py (17185d76).
Prints the SHA-256 of every file. Computes nothing tidal. Exit 0 when everything is fetched.
"""
import hashlib
import sys
import time
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/"
FREEZE = BASE + "dcabf81e9471ca7f0c97172143c3296299dbcc31/"
PIN = BASE + "17185d76d3f8f5e968eaf1f62982b648b6168a8a/"

FILES = [
    (FREEZE + "iceland/ONSETS-FROZEN.md", "ONSETS-FROZEN.md"),
    (FREEZE + "iceland/iceland_onsets.csv", "iceland_onsets.csv"),
    (FREEZE + "iceland/iceland_tides.py", "iceland_tides.py"),
    (FREEZE + "iceland/parks_first.py", "parks_first.py"),
    (FREEZE + "iceland/test_iceland_tides.py", "test_iceland_tides.py"),
    (FREEZE + "iceland/test_parks_first.py", "test_parks_first.py"),
    (FREEZE + "etna/etna_tides.py", "etna_tides.py"),
    (FREEZE + "historical/hist_tides.py", "hist_tides.py"),
    (FREEZE + "power/power_null.py", "power_null.py"),
    (FREEZE + "power/pooled_fortnightly.py", "pooled_fortnightly.py"),
    (PIN + "kilauea_tides.py", "kilauea_tides.py"),
    (FREEZE + "results/kft-v1/kft_onsets.csv", "kft_onsets.csv"),
    (FREEZE + "results/etna-tides-v2/out/etna_onset_phases.csv", "etna_onset_phases.csv"),
    (FREEZE + "results/hist-tides-v1/out/hist_onset_phases.csv", "hist_onset_phases.csv"),
]
EXPECTED = {
    "etna_tides.py": "c18a245f5e691a84c41f86fa7e06101f79ea36640ca962cc22907736b158f0b4",
    "kilauea_tides.py": "fac6b6992b52c9cebf793d042609ccac9001b7aac00369192ec5196c83f1a6d5",
    "iceland_onsets.csv": "8bf5d540c5d2d152517e9f18f128f66364a47c8b06b32f676d623bc8741f2814",
}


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
    for url, dst in FILES:
        data = get(url)
        with open(dst, "wb") as f:
            f.write(data)
        h = hashlib.sha256(data).hexdigest()
        tag = ""
        if dst in EXPECTED:
            if EXPECTED[dst] == h:
                tag = " HASH_OK"
            else:
                tag = " HASH_DIFFERS expected %s" % EXPECTED[dst]
                bad += 1
        print("GOT %s -> %s %d bytes sha256 %s%s" % (url.split("kilauea-fountain-tides/")[1], dst,
                                                     len(data), h, tag), flush=True)
    if bad:
        print("FETCH failed: %d pinned file(s) differ" % bad, flush=True)
        return 3
    print("FETCH done files=%d" % len(FILES), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
