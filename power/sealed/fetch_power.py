# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Setup helper for the sealed job volc-power-null-v1 (execution addendum 4,
findings/2026-12-07-files-checked-lock-power-addendum-4.md).

Fetches, next to this file:
  * power/power_null.py and its unit tests from the public repository (main),
  * the frozen arm code (etna_tides.py, hist_tides.py, iceland_tides.py) and the tide model
    kilauea_tides.py at the commit every arm pins (17185d76),
  * the graded Kilauea phase file (results/kft-v1/kft_onsets.csv),
  * the graded Etna and historical phase files (results/etna-tides-v2/out/etna_onset_phases.csv,
    results/hist-tides-v1/out/hist_onset_phases.csv). These two are committed in the same release
    as this job, so the helper waits for them to become public (up to WAIT_MIN minutes). If they
    never appear, the job still runs the synthetic checks and the Kilauea list and says so.
Prints the SHA-256 of every file. Computes nothing tidal.
"""
import hashlib
import sys
import time
import urllib.error
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kilauea-fountain-tides/"
MAIN = BASE + "main/"
PIN = "17185d76d3f8f5e968eaf1f62982b648b6168a8a"
WAIT_MIN = 90.0

REQUIRED = [
    (MAIN + "power/power_null.py", "power_null.py"),
    (MAIN + "power/test_power_null.py", "test_power_null.py"),
    (MAIN + "etna/etna_tides.py", "etna_tides.py"),
    (MAIN + "historical/hist_tides.py", "hist_tides.py"),
    (MAIN + "iceland/iceland_tides.py", "iceland_tides.py"),
    (BASE + PIN + "/kilauea_tides.py", "kilauea_tides.py"),
    (MAIN + "requirements.txt", "requirements.txt"),
    (MAIN + "results/kft-v1/kft_onsets.csv", "kft_onsets.csv"),
]
ARM_FILES = [
    (MAIN + "results/etna-tides-v2/out/etna_onset_phases.csv", "etna_onset_phases.csv"),
    (MAIN + "results/hist-tides-v1/out/hist_onset_phases.csv", "hist_onset_phases.csv"),
]
# Hashes printed by the frozen runs of 2026-12-05/06 (their inputs-sha256.txt). A difference is
# printed as HASH_DIFFERS and reported; it does not stop the job (power_null.py re-checks every
# recomputed phase against the graded files anyway).
EXPECTED = {
    "etna_tides.py": "c18a245f5e691a84c41f86fa7e06101f79ea36640ca962cc22907736b158f0b4",
    "hist_tides.py": "b8efa84ec5b4316d940b8bcfe57f22ae210912d51f65f651c12736b5c50f8a37",
    "kilauea_tides.py": "fac6b6992b52c9cebf793d042609ccac9001b7aac00369192ec5196c83f1a6d5",
    "requirements.txt": "5a02d03868a4418635df8b2d999ee785d8606be8984ab0bcfdd90d289618493a",
}


def get_once(url):
    req = urllib.request.Request(url + "?t=%d" % time.time(),
                                 headers={"User-Agent": "mv2-compete", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            return get_once(url)
        except Exception as e:  # noqa: BLE001  network trouble: retry
            last = e
            time.sleep(10 * (i + 1))
    raise RuntimeError("%s: %s" % (url, last))


def save(url, dst, data):
    with open(dst, "wb") as f:
        f.write(data)
    h = hashlib.sha256(data).hexdigest()
    tag = ""
    if dst in EXPECTED:
        tag = " HASH_OK" if EXPECTED[dst] == h else " HASH_DIFFERS expected %s" % EXPECTED[dst]
    print("GOT %s -> %s %d bytes sha256 %s%s" % (url.split("kilauea-fountain-tides/")[1], dst,
                                                 len(data), h, tag), flush=True)


def main():
    for url, dst in REQUIRED:
        save(url, dst, get(url))
    t0 = time.time()
    todo = list(ARM_FILES)
    while todo:
        left = []
        for url, dst in todo:
            try:
                save(url, dst, get_once(url))
            except Exception as e:  # noqa: BLE001  not public yet, or network trouble
                left.append((url, dst))
                print("WAITING %s (%s)" % (dst, type(e).__name__), flush=True)
        todo = left
        if not todo:
            break
        if time.time() - t0 > WAIT_MIN * 60.0:
            for _url, dst in todo:
                print("ARM_FILE_NOT_PUBLIC %s after %.0f min; the job runs without it" % (dst, WAIT_MIN),
                      flush=True)
            break
        time.sleep(60)
    print("FETCH done after %.1f min" % ((time.time() - t0) / 60.0), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
