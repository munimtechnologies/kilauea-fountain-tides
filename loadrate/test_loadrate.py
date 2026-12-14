# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
import math
import os
import tempfile
import unittest

import fetch_pinned
import loadrate


class TestLoadrate(unittest.TestCase):
    def test_resultant(self):
        self.assertAlmostEqual(loadrate.resultant([10.0, 10.0, 10.0]), 1.0, places=12)
        self.assertAlmostEqual(loadrate.resultant([0.0, 180.0]), 0.0, places=12)
        self.assertAlmostEqual(loadrate.resultant([0.0, 90.0]), math.sqrt(2) / 2, places=12)

    def test_parse_utc(self):
        a = loadrate.parse_utc("2026-12-14T08:25Z")
        b = loadrate.parse_utc("2026-12-14T08:20")
        self.assertEqual((a - b).total_seconds(), 300.0)

    def test_gaps_grouped(self):
        with tempfile.TemporaryDirectory(prefix="mv2-loadrate-test-") as td:
            p = os.path.join(td, "x.csv")
            with open(p, "w", newline="") as fh:
                fh.write("event_id,episode,onset_utc,phase_deg\n")
                fh.write("a,k,2000-01-01T00:00Z,10\n")
                fh.write("b,k,2000-01-11T00:00Z,\n")
                fh.write("c,m,2010-01-01T00:00Z,20\n")
                fh.write("d,m,2010-01-04T00:00Z,30\n")
            rows = loadrate.read_rows(p, None)
            self.assertEqual(sorted(loadrate.gaps_days(rows, "episode")), [3.0, 10.0])
            self.assertEqual(loadrate.phases_of(rows), [10.0, 20.0, 30.0])
            self.assertEqual(len(loadrate.read_rows(p, ("episode", "m"))), 2)

    def test_k_min(self):
        # T_gap equal to one tidal period and a95 = 1 gives 2 pi.
        k = loadrate.k_min(loadrate.T_TIDE_H / 24.0, 1.0)
        self.assertAlmostEqual(k, 2 * math.pi, places=9)
        self.assertIsNone(loadrate.k_min(10.0, None))
        self.assertIsNone(loadrate.k_min(10.0, 0.0))

    def test_interp_phase_wraps(self):
        with tempfile.TemporaryDirectory(prefix="mv2-loadrate-test-") as td:
            p = os.path.join(td, "t.csv")
            with open(p, "w", newline="") as fh:
                fh.write("utc,phase_deg,cos2E,W_m2s2\n")
                fh.write("2026-12-14T08:20,356.0,-0.4,0\n")
                fh.write("2026-12-14T08:30,4.0,-0.6,0\n")
            ep = loadrate.interp_phase(p, "2026-12-14T08:25Z")
            self.assertAlmostEqual(ep["phase_deg"], 0.0, places=6)
            self.assertAlmostEqual(ep["cos2E"], -0.5, places=6)

    def test_walk_values(self):
        obj = {"arms": {"x": {"a95_upper_limit": 0.5}, "y": {"a95_upper_limit": "none(>1)"}}}
        self.assertEqual(loadrate.walk_values(obj, "a95_upper_limit"),
                         [("/arms/x/a95_upper_limit", 0.5), ("/arms/y/a95_upper_limit", "none(>1)")])

    def test_sha_b64(self):
        self.assertEqual(fetch_pinned.sha256_b64(b""), "47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU=")
        self.assertEqual(fetch_pinned.listing_hashes({"files": [{"name": "/a/b.py", "hash": "h"}]}), {"a/b.py": "h"})


if __name__ == "__main__":
    unittest.main()
