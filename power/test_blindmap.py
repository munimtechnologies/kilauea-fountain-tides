# Copyright 2026 MV2, Munim, Inc. (mv2@munimtech.com)
# SPDX-License-Identifier: Apache-2.0
"""Tests for blindmap.py (tiny runs; the real map runs with the defaults)."""
import json
import os
import tempfile
import unittest

import blindmap as bm


class TestBlindmap(unittest.TestCase):
    def test_site_for(self):
        self.assertEqual(bm.site_for(30), (30.0, 0.0, 0.0))

    def test_default_lats(self):
        self.assertEqual(bm.LATS[0], 0.0)
        self.assertEqual(bm.LATS[-1], 70.0)
        self.assertEqual(len(bm.LATS), 8)

    def test_tiny_run_writes_json_and_lines(self):
        with tempfile.TemporaryDirectory(prefix="mv2-blindmap-test-") as d:
            rc = bm.main(["--out-dir", d, "--lats", "60", "--reps", "2", "--lists", "2", "--draws", "20"])
            self.assertEqual(rc, 0)
            with open(os.path.join(d, "blindmap.json"), encoding="utf-8") as f:
                res = json.load(f)
        self.assertTrue(res["report_only"])
        self.assertEqual(len(res["sites"]), 1)
        m = res["sites"][0]
        self.assertEqual(m["lat"], 60.0)
        self.assertEqual([r["jitter_h"] for r in m["power_n12"]["rows"]], [1.0, 2.0])
        self.assertEqual(m["power_n12"]["n"], 12)
        self.assertEqual(m["size_n57_uniform"]["n"], 57)
        self.assertFalse(m["size_n57_uniform"]["daytime_only"])
        self.assertTrue(m["size_n57_daytime"]["daytime_only"])
        for r in m["power_n12"]["rows"]:
            for k in ("share_whole_list_shift", "share_independent_shift", "share_frozen_rule"):
                self.assertGreaterEqual(r[k], 0.0)
                self.assertLessEqual(r[k], 1.0)
        lines = bm.lines_for(m)
        self.assertEqual(len(lines), 4)
        self.assertTrue(lines[0].startswith("MAP lat=60 n=12 jitter=1h"))
        self.assertTrue(lines[3].startswith("MAPSIZE lat=60 n=57 daytime=True"))


if __name__ == "__main__":
    unittest.main()
